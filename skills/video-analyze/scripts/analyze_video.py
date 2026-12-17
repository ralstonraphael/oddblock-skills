#!/usr/bin/env python3
"""Analyze a video (or image) and OCR any text in it, tuned for poor footage of paper.

Pipeline: probe -> temporally denoised frame sampling -> sharpness scoring -> shot
segmentation -> best frames + aligned multi-frame stack per shot -> enhancement
variants (contrast, shadow-flattened "paper") -> macOS Vision OCR on every variant ->
per-shot consensus transcript with confidence and alternate readings -> crops of the
text block and of every shaky line for a visual second read.

Usage:
  analyze_video.py VIDEO [--out DIR] [--fps 2] [--max-frames 150] [--per-shot 2]
                   [--langs en-US] [--no-lang-correct] [--raw]
Needs ffmpeg/ffprobe, numpy, Pillow, and swiftc (macOS) for Vision OCR.
"""
import argparse
import difflib
import hashlib
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageOps

HERE = Path(__file__).resolve().parent
CACHE = Path.home() / ".cache" / "video-analyze"
LOW_CONF = 0.5


def sh(cmd):
    return subprocess.run(cmd, check=True, capture_output=True, text=True)


# ---------- probe / extract ----------

def probe(video):
    out = json.loads(sh(["ffprobe", "-v", "error", "-print_format", "json",
                         "-show_format", "-show_streams", str(video)]).stdout)
    v = next((s for s in out["streams"] if s["codec_type"] == "video"), None)
    if v is None:
        sys.exit("no video stream")
    a = next((s for s in out["streams"] if s["codec_type"] == "audio"), None)
    num, _, den = (v.get("avg_frame_rate") or "0/1").partition("/")
    fps = float(num) / float(den or 1) if float(den or 1) else 0.0
    dur = float(out["format"].get("duration") or v.get("duration") or 0)
    return {"duration": round(dur, 2), "width": v["width"], "height": v["height"],
            "fps": round(fps, 2), "codec": v.get("codec_name"),
            "frames": int(v.get("nb_frames") or 0), "has_audio": a is not None}


def extract_frames(video, meta, out, fps, max_frames, raw):
    out.mkdir(parents=True, exist_ok=True)
    still = meta["duration"] <= 0.1 or meta["frames"] == 1
    # Short clips get denser sampling (up to 8/s) so every shot has frames to vote and stack.
    dur = max(meta["duration"], 0.1)
    rate = 1.0 if still else min(meta["fps"] or 30, fps, max_frames / dur)
    # hqdn3d at full rate averages noise across neighbouring frames before sampling;
    # spatial strength stays low so letter strokes are not smeared.
    vf = ([] if raw else ["hqdn3d=1:1:5:5"]) + ([] if still else [f"fps={rate:.4f}"])
    cmd = ["ffmpeg", "-v", "error", "-y", "-i", str(video)]
    if vf:
        cmd += ["-vf", ",".join(vf)]
    cmd += ["-frames:v", str(1 if still else max_frames), "-q:v", "2", str(out / "f_%05d.jpg")]
    sh(cmd)
    files = sorted(out.glob("f_*.jpg"))
    return [(f, 0.0 if still else round(i / rate, 2)) for i, f in enumerate(files)]


# ---------- image helpers ----------

def gray(img):
    return np.asarray(img.convert("L"), dtype=np.float32)


def sharpness(g):
    lap = 4 * g[1:-1, 1:-1] - g[:-2, 1:-1] - g[2:, 1:-1] - g[1:-1, :-2] - g[1:-1, 2:]
    return float(lap.var())


def score_frames(frames):
    rows = []
    for f, t in frames:
        im = Image.open(f)
        im.thumbnail((1280, 1280))
        g = gray(im)
        thumb = np.asarray(im.convert("L").resize((32, 32)), dtype=np.float32)
        rows.append({"file": f, "t": t, "sharp": sharpness(g),
                     "bright": float(g.mean()), "thumb": thumb})
    return rows


def segment(rows, step_thresh=14.0, drift_thresh=24.0):
    shots, cur = [], [rows[0]]
    for prev, r in zip(rows, rows[1:]):
        step = float(np.abs(r["thumb"] - prev["thumb"]).mean())
        drift = float(np.abs(r["thumb"] - cur[0]["thumb"]).mean())
        if step > step_thresh or drift > drift_thresh:
            shots.append(cur)
            cur = []
        cur.append(r)
    shots.append(cur)
    return shots


def phase_shift(ref, img):
    """Integer (dy, dx) that best aligns img onto ref (translation only)."""
    F = np.fft.fft2(ref) * np.conj(np.fft.fft2(img))
    corr = np.fft.ifft2(F / (np.abs(F) + 1e-6)).real
    dy, dx = np.unravel_index(np.argmax(corr), corr.shape)
    h, w = ref.shape
    return (dy - h if dy > h // 2 else dy), (dx - w if dx > w // 2 else dx)


def stack(files):
    """Align the sharpest frames of a shot and average them: noise drops, strokes stay."""
    ref = gray(Image.open(files[0]))
    acc, n = ref.copy(), 1
    for f in files[1:]:
        g = gray(Image.open(f))
        if g.shape != ref.shape:
            continue
        dy, dx = phase_shift(ref, g)
        if abs(dy) > ref.shape[0] * 0.15 or abs(dx) > ref.shape[1] * 0.15:
            continue  # too far off to be the same view
        acc += np.roll(g, (dy, dx), axis=(0, 1))
        n += 1
    return Image.fromarray(np.clip(acc / n, 0, 255).astype(np.uint8)), n


def upscale(img, target_short=1600, cap=2.5):
    s = min(img.size)
    k = min(cap, target_short / s) if s < target_short else 1.0
    return img.resize((round(img.width * k), round(img.height * k)), Image.LANCZOS) if k > 1 else img


def variants(img):
    g = upscale(img.convert("L"))
    out = {"orig": img.convert("RGB")}
    out["enh"] = ImageOps.autocontrast(g, cutoff=1).filter(
        ImageFilter.UnsharpMask(radius=2, percent=160, threshold=2))
    # Divide by a heavy blur to flatten shadows and uneven light across the page.
    a = np.asarray(g, dtype=np.float32)
    bg = np.asarray(g.filter(ImageFilter.GaussianBlur(max(12, min(g.size) // 30))), dtype=np.float32)
    flat = Image.fromarray(np.clip(a / (bg + 1) * 235, 0, 255).astype(np.uint8))
    out["paper"] = ImageOps.autocontrast(flat, cutoff=0.5).filter(
        ImageFilter.UnsharpMask(radius=1.5, percent=120, threshold=1))
    return out


# ---------- OCR ----------

def ocr_binary():
    src = HERE / "vision_ocr.swift"
    tag = hashlib.sha1(src.read_bytes()).hexdigest()[:8]
    exe = CACHE / f"vision_ocr-{tag}"
    if not exe.exists():
        CACHE.mkdir(parents=True, exist_ok=True)
        sh(["swiftc", "-O", str(src), "-o", str(exe)])
    return exe


def ocr(paths, args):
    if not paths:
        return {}
    cmd = [str(ocr_binary()), "--langs", args.langs]
    if args.no_lang_correct:
        cmd.append("--no-lang-correct")
    res = {}
    for i in range(0, len(paths), 40):
        for r in json.loads(sh(cmd + [str(p) for p in paths[i:i + 40]]).stdout):
            res[r["image"]] = r
    return res


def doc_score(r):
    return sum(l["conf"] * len(l["text"].strip()) for l in r["lines"])


def norm(s):
    return re.sub(r"\s+", " ", s.strip().lower())


def consensus(primary, others):
    """Line-by-line vote between the best reading and every other reading of the shot."""
    pool = [l for r in others for l in r["lines"]]
    used, lines = set(), []
    for pl in sorted(primary["lines"], key=lambda l: (round(l["box"][1], 2), l["box"][0])):
        matches = [pl]
        for j, l in enumerate(pool):
            if j not in used and difflib.SequenceMatcher(None, norm(pl["text"]), norm(l["text"])).ratio() >= 0.6:
                matches.append(l)
                used.add(j)
        votes = {}
        for m in matches:
            v = votes.setdefault(m["text"].strip(), [0, 0.0])
            v[0] += 1
            v[1] = max(v[1], m["conf"])
        # Vision reports confidence ~1.0 even when wrong, so pick the medoid: the reading
        # closest to all the others. Per-character errors differ between frames and cancel out.
        best = max(votes, key=lambda k: sum(
            difflib.SequenceMatcher(None, k, m["text"].strip()).ratio() * (0.5 + m["conf"]) for m in matches))
        alts = [k for k in votes if k != best] + [a for a in pl["alts"] if a.strip() not in votes]
        lines.append({"text": best, "conf": round(votes[best][1], 2), "support": votes[best][0],
                      "seen": len(matches), "alts": alts[:4], "box": pl["box"]})
    # Lines the best reading missed but several other readings agree on.
    extra = {}
    for j, l in enumerate(pool):
        if j not in used and l["conf"] >= LOW_CONF and len(l["text"].strip()) > 1:
            e = extra.setdefault(norm(l["text"]), {"text": l["text"].strip(), "conf": 0, "support": 0,
                                                    "seen": 0, "alts": [], "box": l["box"], "extra": True})
            e["support"] += 1
            e["seen"] += 1
            e["conf"] = round(max(e["conf"], l["conf"]), 2)
    lines += [e for e in extra.values() if e["support"] >= 2]
    return lines


# ---------- crops / sheets ----------

def crop_box(img, box, pad=0.25, min_h=140):
    W, H = img.size
    x, y, w, h = box
    px, py = w * pad * 0.3 + 0.01, h * pad + 0.005
    l, t = max(0, (x - px) * W), max(0, (y - py) * H)
    r, b = min(W, (x + w + px) * W), min(H, (y + h + py) * H)
    c = img.crop((int(l), int(t), int(r), int(b)))
    if c.height and c.height < min_h:
        k = min(4.0, min_h / c.height)
        c = c.resize((round(c.width * k), round(c.height * k)), Image.LANCZOS)
    return c


def union_box(lines):
    xs = [l["box"][0] for l in lines] + [l["box"][0] + l["box"][2] for l in lines]
    ys = [l["box"][1] for l in lines] + [l["box"][1] + l["box"][3] for l in lines]
    return [min(xs), min(ys), max(xs) - min(xs), max(ys) - min(ys)]


def contact_sheet(rows, path, n=16, w=360):
    n = min(n, len(rows))
    pick = [rows[round(i * (len(rows) - 1) / max(1, n - 1))] for i in range(n)]
    tiles = []
    for r in pick:
        im = Image.open(r["file"]).convert("RGB")
        im.thumbnail((w, w))
        d = ImageDraw.Draw(im)
        d.rectangle((0, 0, 70, 16), fill=(0, 0, 0))
        d.text((4, 2), f"{r['t']:.1f}s", fill=(255, 255, 0))
        tiles.append(im)
    cols = 4
    th = max(t.height for t in tiles)
    sheet = Image.new("RGB", (cols * w, -(-len(tiles) // cols) * th), (20, 20, 20))
    for i, t in enumerate(tiles):
        sheet.paste(t, ((i % cols) * w, (i // cols) * th))
    sheet.save(path, quality=88)


def audio_info(video, out, meta):
    if not meta["has_audio"]:
        return "no audio track"
    wav = out / "audio.wav"
    sh(["ffmpeg", "-v", "error", "-y", "-i", str(video), "-vn", "-ac", "1", "-ar", "16000", str(wav)])
    vol = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(wav), "-af", "volumedetect", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    mean = re.search(r"mean_volume: ([-\d.]+) dB", vol)
    asr = next((t for t in ("mlx_whisper", "whisper", "whisper-cli") if shutil.which(t)), None)
    level = f"mean {mean.group(1)} dB" if mean else "level unknown"
    return f"audio.wav extracted ({level}); " + (f"transcribe with `{asr}`" if asr else
                                                  "no speech-to-text installed, so speech is not transcribed")


# ---------- main ----------

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("video")
    ap.add_argument("--out")
    ap.add_argument("--fps", type=float, default=8.0, help="maximum sampling rate (default 8/s)")
    ap.add_argument("--max-frames", type=int, default=150)
    ap.add_argument("--per-shot", type=int, default=2, help="sharpest single frames OCR'd per shot")
    ap.add_argument("--langs", default="en-US", help="Vision languages, comma separated")
    ap.add_argument("--no-lang-correct", action="store_true",
                    help="turn off dictionary correction (codes, serials, names, numbers)")
    ap.add_argument("--raw", action="store_true", help="skip temporal denoise")
    args = ap.parse_args()

    video = Path(args.video).expanduser().resolve()
    out = Path(args.out or video.with_name(video.stem + "_analysis")).expanduser().resolve()
    if not video.is_file():
        ap.error("choose a local video or image file")
    if not (0 < args.fps < float("inf")) or min(args.max_frames, args.per_shot) < 1:
        ap.error("use positive values for --fps, --max-frames and --per-shot")
    if out.exists():
        ap.error("choose a new --out directory to preserve previous files")

    meta = probe(video)
    out.mkdir(parents=True)
    print(f"[1/5] {meta['width']}x{meta['height']} {meta['duration']}s {meta['fps']}fps", file=sys.stderr)
    rows = score_frames(extract_frames(video, meta, out / "frames", args.fps, args.max_frames, args.raw))
    if not rows:
        sys.exit("no frames sampled, try increasing --fps or checking the input")
    contact_sheet(rows, out / "contact_sheet.jpg")
    shots = segment(rows)
    med = float(np.median([r["sharp"] for r in rows]))
    print(f"[2/5] {len(rows)} frames, {len(shots)} shots", file=sys.stderr)

    best_dir = out / "best"
    best_dir.mkdir()
    jobs = []  # (shot_idx, candidate_name, variant, path)
    shot_info = []
    for si, shot in enumerate(shots, 1):
        ranked = sorted(shot, key=lambda r: -r["sharp"])
        info = {"shot": si, "t0": shot[0]["t"], "t1": shot[-1]["t"], "frames": len(shot),
                "best_sharp": round(ranked[0]["sharp"], 1),
                "blurry": ranked[0]["sharp"] < 0.35 * med and len(rows) > 3}
        shot_info.append(info)
        if info["blurry"]:
            continue  # motion blur between pages
        cands = {f"f{r['t']:.1f}s": Image.open(r["file"]) for r in ranked[:args.per_shot]}
        if len(shot) >= 3:
            img, n = stack([r["file"] for r in ranked[:6]])
            if n >= 2:
                cands[f"stack{n}"] = img
        for cname, img in cands.items():
            for vname, vimg in variants(img).items():
                p = best_dir / f"s{si:02d}_{cname}_{vname}.png"
                vimg.save(p)
                jobs.append((si, cname, vname, p))

    print(f"[3/5] OCR on {len(jobs)} images", file=sys.stderr)
    res = ocr([j[3] for j in jobs], args)

    # Rotated or upside-down pages: retry the best image of text-poor shots at 90/180/270.
    by_shot = {}
    for si, cname, vname, p in jobs:
        r = res.get(str(p))
        if r:
            r["lines"] = [l for l in r["lines"] if any(c.isalnum() for c in l["text"])]
            r.update(cand=cname, var=vname)
            by_shot.setdefault(si, []).append(r)
    retry = []
    for si, rs in by_shot.items():
        top = max(rs, key=doc_score)
        if doc_score(top) < 40:
            for deg in (90, 180, 270):
                p = best_dir / f"s{si:02d}_{top['cand']}_{top['var']}_rot{deg}.png"
                Image.open(top["image"]).rotate(deg, expand=True).save(p)
                retry.append((si, top["cand"], f"{top['var']}_rot{deg}", p))
    if retry:
        print(f"[4/5] rotation retry on {len(retry)} images", file=sys.stderr)
        rres = ocr([j[3] for j in retry], args)
        for si, cname, vname, p in retry:
            r = rres.get(str(p))
            if r and doc_score(r) > 1.5 * max(doc_score(x) for x in by_shot[si]):
                r.update(cand=cname, var=vname)
                by_shot[si] = [r]  # rotation wins; other readings are the wrong way up

    crops = out / "crops"
    crops.mkdir()
    report = {"video": str(video), "meta": meta, "audio": audio_info(video, out, meta),
              "contact_sheet": str(out / "contact_sheet.jpg"), "shots": []}
    for info in shot_info:
        rs = by_shot.get(info["shot"], [])
        entry = dict(info)
        if rs and any(r["lines"] for r in rs):
            top = max(rs, key=doc_score)
            lines = consensus(top, [r for r in rs if r is not top])
            img = Image.open(top["image"])
            region = crops / f"s{info['shot']:02d}_text.png"
            if lines:
                c = crop_box(img, union_box(lines), pad=0.05, min_h=0)
                k = min(4.0, 1800 / max(1, c.width))  # big enough to read by eye
                if k > 1:
                    c = c.resize((round(c.width * k), round(c.height * k)), Image.LANCZOS)
                c.thumbnail((2400, 2400))
                c.save(region)
            for k, l in enumerate(lines, 1):
                if l["conf"] < LOW_CONF or l["support"] < max(2, l["seen"] // 2):
                    p = crops / f"s{info['shot']:02d}_line{k:02d}.png"
                    crop_box(img, l["box"]).save(p)
                    l["crop"] = str(p)
            entry.update(best_image=top["image"], best_reading=f"{top['cand']}/{top['var']}",
                         readings=len(rs), lines=lines,
                         mean_conf=round(float(np.mean([l["conf"] for l in lines])), 2) if lines else 0,
                         text_crop=str(region) if lines else None)
        else:
            entry.update(lines=[], readings=len(rs))
        report["shots"].append(entry)

    (out / "report.json").write_text(json.dumps(report, indent=1, default=str))
    (out / "report.md").write_text(render_md(report))
    print(f"[5/5] {out / 'report.md'}", file=sys.stderr)
    print(out / "report.md")


def render_md(rep):
    m = rep["meta"]
    md = [f"# Video analysis: {Path(rep['video']).name}", "",
          f"- {m['width']}x{m['height']}, {m['duration']} s, {m['fps']} fps, {m['codec']}",
          f"- Audio: {rep['audio']}",
          f"- Contact sheet: {rep['contact_sheet']}", "",
          "Legend: `⟨?text⟩` = low confidence or readings disagree; alternates follow in brackets. "
          "`support/seen` = how many of the OCR readings of that shot agreed.", ""]
    for s in rep["shots"]:
        head = f"## Shot {s['shot']} ({s['t0']}-{s['t1']} s, {s['frames']} frames, sharpness {s['best_sharp']})"
        md.append(head + (" — motion blur, skipped" if s["blurry"] and not s["lines"] else ""))
        if not s["lines"]:
            md += ["_No text found._", ""]
            continue
        md += [f"Best reading `{s['best_reading']}` of {s['readings']}, mean confidence {s['mean_conf']}. "
               f"Text crop: {s['text_crop']}", "", "```"]
        for l in s["lines"]:
            shaky = l["conf"] < LOW_CONF or l["support"] < max(2, l["seen"] // 2)
            t = f"⟨?{l['text']}⟩" if shaky else l["text"]
            extra = f"   [{l['conf']} {l['support']}/{l['seen']}" + \
                    (f"; alt: {' | '.join(l['alts'])}" if shaky and l["alts"] else "") + \
                    ("; only in other readings" if l.get("extra") else "") + "]"
            md.append(t + extra)
        md.append("```")
        flagged = [l for l in s["lines"] if l.get("crop")]
        if flagged:
            md += ["", "Crops of uncertain lines:"] + [f"- {l['crop']}" for l in flagged]
        md.append("")
    return "\n".join(md)


if __name__ == "__main__":
    main()
