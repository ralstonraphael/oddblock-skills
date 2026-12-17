#!/usr/bin/env python3
"""Token-lean YouTube (and any yt-dlp site) reader.

  yt.py transcript URL [--lang en] [--every 30] [--whisper] [--model small]
  yt.py frames URL --at 1:23 4:56 [--width 512]
  yt.py frames URL --range 2:00-4:00 [--max 6] [--threshold 0.3] [--width 512]

transcript: captions first (manual > auto), Whisper only when there are none.
frames: seeks the remote stream with ffmpeg, so only the needed bytes are fetched.
Cache by platform and video ID. The main script uses the standard library.
"""
import argparse
import html
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

CACHE = Path(os.environ.get("YT_SKILL_CACHE", "~/.cache/yt-skill")).expanduser()
HERE = Path(__file__).resolve().parent


def die(msg):
    print(f"error: {msg}", file=sys.stderr)
    sys.exit(1)


def run(cmd, **kw):
    if cmd[0] == "yt-dlp":
        cmd = [cmd[0], "--ignore-config", *cmd[1:]]
    r = subprocess.run(cmd, capture_output=True, text=True, **kw)
    if r.returncode != 0:
        die(f"{cmd[0]} failed. Check the source, available formats and local tools.")
    return r


def need(tool):
    if not shutil.which(tool):
        die(f"{tool} not on PATH")


def ts(sec):
    sec = int(sec)
    h, m, s = sec // 3600, sec % 3600 // 60, sec % 60
    return f"{h}:{m:02d}:{s:02d}" if h else f"{m}:{s:02d}"


def parse_ts(s):
    sec = 0.0
    for part in s.split(":"):
        sec = sec * 60 + float(part)
    return sec


def get_info(url):
    if not re.match(r"^https://[^/\s]+", url, re.I):
        die("supply an HTTPS video URL")
    need("yt-dlp")
    r = run(["yt-dlp", "-J", "--no-playlist", "--no-warnings", "--", url])
    info = json.loads(r.stdout)
    source, video_id = info.get("extractor_key", ""), info.get("id", "")
    if not all(re.fullmatch(r"[a-zA-Z0-9_-][a-zA-Z0-9_.-]*", key) for key in (source, video_id)):
        die("invalid source or video identifier")
    d = CACHE / source / video_id
    d.mkdir(parents=True, exist_ok=True)
    (d / "info.json").write_text(json.dumps(info))
    return info, d


# ---------- captions ----------

def pick_track(info, lang):
    """Return (kind, lang_key) or None. Manual subs beat auto captions."""
    manual = {k: v for k, v in (info.get("subtitles") or {}).items() if k != "live_chat"}
    auto = info.get("automatic_captions") or {}
    orig = info.get("language")

    def match(keys, want):
        if not want:
            return None
        for k in keys:
            if k == want or k == f"{want}-orig":
                return k
        for k in keys:
            if k.split("-")[0] == want.split("-")[0]:
                return k
        return None

    if lang:
        k = match(manual, lang)
        if k:
            return "manual", k
        k = next((k for k in auto if k == f"{lang}-orig"), None) or match(auto, lang)
        return ("auto", k) if k else None
    k = match(manual, orig) or match(manual, "en") or next(iter(manual), None)
    if k:
        return "manual", k
    # YouTube can list translated tracks as "<xx>-orig" (e.g. ar-orig) ahead of the real one,
    # so prefer the video's own language, then English, before any other -orig key.
    k = (next((k for k in auto if orig and k == f"{orig}-orig"), None)
         or ("en-orig" if "en-orig" in auto else None)
         or match(auto, orig) or match(auto, "en")
         or next((k for k in auto if k.endswith("-orig")), None))
    return ("auto", k) if k else None


def fetch_captions(url, d, kind, key):
    flag = "--write-subs" if kind == "manual" else "--write-auto-subs"
    for f in d.glob("subs.*"):
        f.unlink()
    run(["yt-dlp", "--skip-download", "--no-playlist", "--no-warnings", flag,
         "--sub-langs", re.escape(key), "--sub-format", "json3/vtt/best",
         "--load-info-json", str(d / "info.json"), "-o", str(d / "subs.%(ext)s")])
    files = [f for f in d.glob("subs.*") if f.suffix in (".json3", ".vtt")]
    if not files:
        return None
    f = files[0]
    return parse_json3(f) if f.suffix == ".json3" else parse_vtt(f)


def parse_json3(path):
    out = []
    for ev in json.loads(path.read_text()).get("events", []):
        text = "".join(s.get("utf8", "") for s in ev.get("segs") or []).replace("\n", " ").strip()
        if text:
            out.append((ev.get("tStartMs", 0) / 1000, text))
    return out


def parse_vtt(path):
    out, recent = [], []
    for block in re.split(r"\n\s*\n", path.read_text()):
        m = re.search(r"(\d+:)?(\d+):(\d+\.\d+)\s+-->", block)
        if not m:
            continue
        t = parse_ts(m.group(0).split()[0])
        for line in block.split("\n")[1:]:
            if "-->" in line:
                continue
            line = html.unescape(re.sub(r"<[^>]+>", "", line)).strip()
            if line and line not in recent:  # auto-caption VTT repeats rolling lines
                out.append((t, line))
                recent = (recent + [line])[-3:]
    return out


def whisper(url, d, model, lang):
    if not shutil.which("uv"):
        die("uv not on PATH (needed for the Whisper fallback)")
    audio = next(d.glob("audio.*"), None)
    if not audio:
        print("downloading audio for Whisper...", file=sys.stderr)
        run(["yt-dlp", "-f", "ba[ext=m4a]/ba/b", "--no-playlist", "--no-warnings",
             "--load-info-json", str(d / "info.json"), "-o", str(d / "audio.%(ext)s")])
        audio = next(d.glob("audio.*"))
    seg = d / f"whisper-{model}-{lang or 'default'}.json"
    if not seg.exists():
        print(f"transcribing with faster-whisper ({model})...", file=sys.stderr)
        cmd = ["uv", "run", "--quiet", "--script", str(HERE / "whisper_segments.py"),
               str(audio), str(seg), "--model", model]
        if lang:
            cmd += ["--lang", lang]
        if subprocess.run(cmd).returncode != 0:
            die("whisper failed")
    return [(s["t"], s["text"]) for s in json.loads(seg.read_text())["segments"]]


def render(info, source, lines, every):
    chapters = [(c["start_time"], c["title"]) for c in info.get("chapters") or []]
    head = [
        f"# {info.get('title')}",
        f"{info.get('channel') or info.get('uploader')} · {ts(info.get('duration') or 0)} · "
        f"{info.get('upload_date', '')} · source: {source}",
        info.get("webpage_url", ""),
    ]
    if chapters:
        head.append("Chapters: " + " | ".join(f"{ts(t)} {name}" for t, name in chapters))
    body, para, start, ci = [], [], None, 0
    for t, text in lines:
        new_ch = ci < len(chapters) and t >= chapters[ci][0]
        if para and (new_ch or t - start >= every):
            body.append(f"[{ts(start)}] " + re.sub(r"\s+", " ", " ".join(para)))
            para = []
        if new_ch:
            while ci < len(chapters) and t >= chapters[ci][0]:
                ci += 1
            body.append(f"\n## {chapters[ci - 1][1]}")
        if not para:
            start = t
        para.append(text)
    if para:
        body.append(f"[{ts(start)}] " + re.sub(r"\s+", " ", " ".join(para)))
    return "\n".join(head) + "\n\n" + "\n".join(body) + "\n"


def cmd_transcript(a):
    info, d = get_info(a.url)
    mode = "whisper" if a.whisper else "captions-first"
    out = d / f"transcript-{a.lang or 'default'}-{mode}-{a.model}-{a.every}.md"
    if not out.exists():
        lines, source = None, None
        track = None if a.whisper else pick_track(info, a.lang)
        if track:
            lines = fetch_captions(a.url, d, *track)
            source = f"{track[0]} captions ({track[1]})"
        if not lines:
            lines = whisper(a.url, d, a.model, a.lang)
            source = f"whisper {a.model}"
        out.write_text(render(info, source, lines, a.every))
    text = out.read_text()
    words = len(text.split())
    print(f"{out}\n{info.get('title')} | {ts(info.get('duration') or 0)} | "
          f"{text.splitlines()[1].split('source: ')[-1]} | {words} words ≈ {len(text) // 4} tokens")


# ---------- frames ----------

def clips(d, starts_ends, width):
    """Let yt-dlp fetch only these sections (it handles YouTube's headers/throttling); return local paths."""
    cap = 360 if width <= 640 else 720 if width <= 1280 else 1080
    cdir = d / "clips"
    shutil.rmtree(cdir, ignore_errors=True)
    cmd = ["yt-dlp", "--no-playlist", "--no-warnings", "--load-info-json", str(d / "info.json"),
           "-f", f"bv*[height<=?{cap}][vcodec^=avc1]/bv*[height<=?{cap}]/b[height<=?{cap}]/b",
           "-o", str(cdir / "%(section_start)s.%(ext)s")]
    for s, e in starts_ends:
        cmd += ["--download-sections", f"*{s}-{e}"]
    run(cmd)
    found = {float(f.stem): f for f in cdir.iterdir() if re.fullmatch(r"\d+(?:\.\d+)?", f.stem)
             and f.suffix != ".part"}
    if not found:
        die("no usable video sections returned")
    return found


def duration(f):
    r = run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(f)])
    return float(r.stdout.strip() or 0)


def grab(clip, at, width, out):
    run(["ffmpeg", "-nostdin", "-loglevel", "error", "-ss", f"{max(at, 0):.3f}", "-i", str(clip),
         "-frames:v", "1", "-vf", f"scale={width}:-2", "-q:v", "3", "-y", str(out)])
    if not out.is_file() or not out.stat().st_size:
        die("no image at this timestamp")


def cmd_frames(a):
    need("ffmpeg")
    need("ffprobe")
    info, d = get_info(a.url)
    fdir = d / "frames"
    fdir.mkdir(exist_ok=True)
    out = lambda t: fdir / f"t{t:09.3f}_w{a.width}.jpg"
    made = []
    if a.at:
        want = sorted({parse_ts(x) for x in a.at})
        todo = [t for t in want if not out(t).exists()]
        if todo:
            got = clips(d, [(t, t + 1) for t in todo], a.width)
            for t in todo:
                clip = got.get(float(t)) or got[min(got, key=lambda k: abs(k - t))]
                # stream-copy cuts start at the keyframe before t, so t sits 1 s before the clip end
                grab(clip, duration(clip) - 1, a.width, out(t))
        made = [(t, out(t)) for t in want]
    elif a.range:
        s, e = (parse_ts(x) for x in a.range.split("-"))
        if e - s > 900:
            print("warning: range over 15 min downloads a lot of video; narrow it if you can",
                  file=sys.stderr)
        clip = next(iter(clips(d, [(s, e)], a.width).values()))
        off = max(0.0, duration(clip) - (e - s))  # lead-in before s from the keyframe cut
        r = subprocess.run(
            ["ffmpeg", "-nostdin", "-ss", f"{off:.3f}", "-i", str(clip), "-vf",
             f"select='gt(scene\\,{a.threshold})',showinfo", "-f", "null", "-"],
            capture_output=True, text=True)
        scenes = [s + float(x) for x in re.findall(r"pts_time:([\d.]+)", r.stderr)]
        # always include the start; pad with even spacing when the video has few hard cuts
        picks = [s] + scenes
        if len(picks) > a.max:
            picks = [picks[round(i * (len(picks) - 1) / max(a.max - 1, 1))] for i in range(a.max)]
        elif len(picks) < a.max:
            step = (e - s) / a.max
            fill = [s + step * (i + 0.5) for i in range(a.max)]
            picks += [t for t in fill if all(abs(t - p) > step / 2 for p in picks)][: a.max - len(picks)]
        picks = sorted(set(picks))
        for t in picks:
            grab(clip, off + t - s, a.width, out(t))
            made.append((t, out(t)))
        print(f"{len(scenes)} scene changes in {ts(s)}-{ts(e)}, returning {len(made)} frames",
              file=sys.stderr)
    else:
        die("give --at TIMES or --range START-END")
    for t, f in made:
        print(f"{ts(t)}\t{f}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    t = sub.add_parser("transcript")
    t.add_argument("url")
    t.add_argument("--lang", help="caption/Whisper language; default = the video's own")
    t.add_argument("--every", type=int, default=30, help="seconds per timestamped paragraph")
    t.add_argument("--whisper", action="store_true", help="skip captions, force Whisper")
    t.add_argument("--model", default="small", choices=("tiny", "base", "small", "medium"))
    t.set_defaults(fn=cmd_transcript)
    f = sub.add_parser("frames")
    f.add_argument("url")
    times = f.add_mutually_exclusive_group(required=True)
    times.add_argument("--at", nargs="+", help="timestamps like 83 or 1:23 or 1:02:03")
    times.add_argument("--range", help="START-END, grabs scene-change frames inside it")
    f.add_argument("--max", type=int, default=6)
    f.add_argument("--threshold", type=float, default=0.3, help="scene-change sensitivity, lower = more")
    f.add_argument("--width", type=int, default=512)
    f.set_defaults(fn=cmd_frames)
    a = ap.parse_args()
    if a.cmd == "transcript":
        if a.every < 1 or (a.lang is not None and not re.fullmatch(r"[a-zA-Z][a-zA-Z0-9-]*", a.lang)):
            ap.error("use a positive --every and a language code like en")
    else:
        if a.width < 1 or a.max < 1 or not 0 <= a.threshold <= 1:
            ap.error("use positive --width and --max, and --threshold between 0 and 1")
        try:
            seconds = [parse_ts(x) for x in (a.at or a.range.split("-"))]
            if any(not 0 <= s < float("inf") for s in seconds):
                raise ValueError
            if a.at is None and (len(seconds) != 2 or seconds[1] <= seconds[0]):
                raise ValueError
        except ValueError:
            ap.error("use nonnegative timestamps and a range with start before end")
    a.fn(a)


if __name__ == "__main__":
    main()
