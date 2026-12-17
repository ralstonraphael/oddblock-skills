#!/usr/bin/env python3
"""
Reference-driven GUI comparison. The point of this tool is to remove the option of eyeballing a
side-by-side and calling it close enough: `check`/`diff` always emit a per-region NUMBER, and
anything over threshold is flagged in the output whether or not anyone reads the picture.

Commands
  gui_compare.py save   <image> <name> [--dir DIR]      store a reference under a name
  gui_compare.py list   [--dir DIR]                     show saved references
  gui_compare.py check  <name> [--dir DIR] [capture opts] [--grid COLSxROWS] [--thresh N]
  gui_compare.py diff   <imageA> <imageB> [--grid COLSxROWS] [--thresh N] [--out DIR]

`check` captures a live window via shot.py (same process, same flags) and diffs it against a
saved reference in one call -- that one-call cost is what makes re-checking after every edit
cheap enough to actually happen.

Reference store: <dir>/.gui-refs/<name>.png, alongside a .gui-refs/<name>-compare/ folder that
`check` overwrites on every run (latest.png, heatmap.png, report.txt).
"""
import argparse
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
SHOT = HERE / "shot.py"


def refs_dir(base: Path) -> Path:
    d = base / ".gui-refs"
    d.mkdir(parents=True, exist_ok=True)
    return d


def cmd_save(args):
    base = Path(args.dir).resolve()
    dest = refs_dir(base) / f"{args.name}.png"
    if dest.exists():
        sys.exit("Choose a new name to preserve your previous reference.")
    shutil.copy(args.image, dest)
    print(dest)
    return 0


def cmd_list(args):
    base = Path(args.dir).resolve()
    d = refs_dir(base)
    found = sorted(p.stem for p in d.glob("*.png"))
    if not found:
        print(f"no references in {d}")
        return 0
    for name in found:
        im = Image.open(d / f"{name}.png")
        print(f"  {name:<24} {im.size[0]}x{im.size[1]}")
    return 0


def capture_live(args, out_path: Path) -> bool:
    cmd = [sys.executable, str(SHOT), "--out", str(out_path), "--max", str(args.max)]
    if args.app:
        cmd += ["--app", args.app]
    if args.crop:
        cmd += ["--crop", args.crop]
    if args.viewport:
        cmd += ["--viewport"]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        sys.stderr.write(r.stderr)
        return False
    return True


def _font(size):
    for name in ("Menlo.ttc", "Courier New.ttf", "DejaVuSansMono.ttf"):
        try:
            return ImageFont.truetype(name, size)
        except Exception:
            continue
    return ImageFont.load_default()


def parse_grid(spec: str):
    cols, rows = spec.lower().split("x")
    return int(cols), int(rows)


def analyze(ref_path: Path, live_path: Path, grid: str, thresh: float):
    ref = Image.open(ref_path).convert("RGB")
    live_native = Image.open(live_path).convert("RGB")

    ref_ar = ref.width / ref.height
    live_ar = live_native.width / live_native.height
    ar_delta_pct = abs(live_ar - ref_ar) / ref_ar * 100

    # Resized to the reference's exact frame so every cell compares the same region of the UI.
    # The native (un-resized) size is reported separately -- a proportions bug (panel too tall,
    # too narrow) shows up as an aspect-ratio mismatch BEFORE any pixel is compared, which is
    # exactly the class of thing a quick glance at a side-by-side misses.
    live = live_native.resize(ref.size, Image.LANCZOS)

    ref_arr = np.asarray(ref).astype(np.int16)
    live_arr = np.asarray(live).astype(np.int16)
    diff = np.abs(ref_arr - live_arr)
    mag = diff.sum(axis=2)  # 0..765 per pixel

    overall_mae = float(mag.mean())
    similarity = max(0.0, 100.0 * (1 - overall_mae / 765.0))

    cols, rows = parse_grid(grid)
    if not 1 <= cols <= ref.width or not 1 <= rows <= ref.height:
        raise ValueError("Grid must fit the reference image.")
    cw, ch = ref.width / cols, ref.height / rows
    cells = []
    for r in range(rows):
        for c in range(cols):
            x0, y0 = int(c * cw), int(r * ch)
            x1, y1 = int((c + 1) * cw), int((r + 1) * ch)
            ref_cell = ref_arr[y0:y1, x0:x1]
            live_cell = live_arr[y0:y1, x0:x1]
            ref_mean = ref_cell.reshape(-1, 3).mean(axis=0)
            live_mean = live_cell.reshape(-1, 3).mean(axis=0)
            color_delta = float(np.linalg.norm(ref_mean - live_mean))
            cell_mae = float(np.abs(ref_cell.astype(np.int16) - live_cell.astype(np.int16)).mean())
            label = f"{chr(65 + r)}{c + 1}"  # row letter, column number: A1, A2, B1, ...
            cells.append({
                "label": label, "box": (x0, y0, x1, y1),
                "ref_rgb": tuple(int(v) for v in ref_mean),
                "live_rgb": tuple(int(v) for v in live_mean),
                "color_delta": color_delta, "mae": cell_mae,
                "flag": cell_mae > thresh,
            })
    return {
        "ref": ref, "live_native": live_native, "live": live, "mag": mag,
        "ref_size": ref.size, "live_size": live_native.size,
        "ref_ar": ref_ar, "live_ar": live_ar, "ar_delta_pct": ar_delta_pct,
        "overall_mae": overall_mae, "similarity": similarity,
        "cols": cols, "rows": rows, "cells": cells,
    }


def render_report(result, thresh) -> str:
    lines = []
    lines.append(f"reference {result['ref_size'][0]}x{result['ref_size'][1]}   "
                  f"live {result['live_size'][0]}x{result['live_size'][1]} (native)")
    ar_flag = " *** PROPORTIONS MISMATCH ***" if result["ar_delta_pct"] > 8 else ""
    lines.append(f"aspect ratio: ref {result['ref_ar']:.3f}  live {result['live_ar']:.3f}  "
                 f"({result['ar_delta_pct']:.1f}% off){ar_flag}")
    lines.append(f"overall similarity: {result['similarity']:.1f}%  "
                 f"(mean abs error {result['overall_mae']:.1f} / 765)")
    lines.append("")
    lines.append(f"grid {result['cols']}x{result['rows']} — "
                 f"flagging cells with mean abs error > {thresh:g}:")
    flagged = [c for c in result["cells"] if c["flag"]]
    if not flagged:
        lines.append("  none — every cell is within threshold")
    else:
        for c in sorted(flagged, key=lambda c: -c["mae"]):
            lines.append(
                f"  {c['label']:<4} mae={c['mae']:6.1f}  colour ref=rgb{c['ref_rgb']} "
                f"live=rgb{c['live_rgb']}  Δ={c['color_delta']:.0f}"
            )
    lines.append("")
    lines.append(f"{len(flagged)}/{len(result['cells'])} cells flagged")
    return "\n".join(lines)


def render_images(result, out_dir: Path, grid_lines=True):
    ref, live, mag = result["ref"], result["live"], result["mag"]
    W, H = ref.size

    # Heatmap: pure red intensity proportional to per-pixel difference, on black — deliberately
    # NOT overlaid on the screenshot, so a subtle colour-only mismatch (the kind a glance skips
    # past) is not itself dampened by blending with correctly-matching pixels around it.
    heat = np.zeros((H, W, 3), dtype=np.uint8)
    heat[..., 0] = np.clip(mag / 3, 0, 255).astype(np.uint8)
    heat_img = Image.fromarray(heat)

    def annotate(img, title):
        img = img.copy()
        d = ImageDraw.Draw(img)
        font = _font(max(12, W // 60))
        if grid_lines:
            cols, rows = result["cols"], result["rows"]
            cw, ch = W / cols, H / rows
            for c in result["cells"]:
                x0, y0, x1, y1 = c["box"]
                if c["flag"]:
                    d.rectangle([x0, y0, x1 - 1, y1 - 1], outline=(255, 40, 40), width=3)
                d.text((x0 + 3, y0 + 2), c["label"], fill=(255, 255, 0), font=font,
                       stroke_width=2, stroke_fill=(0, 0, 0))
        d.rectangle([0, 0, W, 28], fill=(0, 0, 0))
        d.text((6, 4), title, fill=(255, 255, 255), font=font)
        return img

    ref_a = annotate(ref, "REFERENCE")
    live_a = annotate(live, f"LIVE  ({result['similarity']:.0f}% similar)")
    heat_a = annotate(heat_img, "DIFF (brighter = more different)")

    gap = 6
    side = Image.new("RGB", (W * 3 + gap * 2, H), (20, 20, 20))
    side.paste(ref_a, (0, 0))
    side.paste(live_a, (W + gap, 0))
    side.paste(heat_a, (2 * (W + gap), 0))

    out_dir.mkdir(parents=True, exist_ok=True)
    side.save(out_dir / "compare.png")
    heat_img.save(out_dir / "heatmap.png")
    result["live_native"].save(out_dir / "latest.png")
    return out_dir / "compare.png"


def cmd_check(args):
    base = Path(args.dir).resolve()
    ref_path = refs_dir(base) / f"{args.name}.png"
    if not ref_path.exists():
        print(f"no saved reference named {args.name!r} in {refs_dir(base)}", file=sys.stderr)
        print("  save one first:  gui_compare.py save <image> " + args.name, file=sys.stderr)
        return 1

    out_dir = refs_dir(base) / f"{args.name}-compare"
    live_path = out_dir / "_capture.png"
    out_dir.mkdir(parents=True, exist_ok=True)
    if not capture_live(args, live_path):
        return 1

    result = analyze(ref_path, live_path, args.grid, args.thresh)
    report = render_report(result, args.thresh)
    compare_path = render_images(result, out_dir)
    (out_dir / "report.txt").write_text(report)
    live_path.unlink(missing_ok=True)

    print(report)
    print(f"\nimages: {compare_path}")
    return 0


def cmd_diff(args):
    out_dir = Path(args.out) if args.out else Path(args.image_a).resolve().parent / "gui-diff"
    result = analyze(Path(args.image_a), Path(args.image_b), args.grid, args.thresh)
    report = render_report(result, args.thresh)
    compare_path = render_images(result, out_dir)
    (out_dir / "report.txt").write_text(report)
    print(report)
    print(f"\nimages: {compare_path}")
    return 0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("save")
    s.add_argument("image")
    s.add_argument("name")
    s.add_argument("--dir", default=".")

    l = sub.add_parser("list")
    l.add_argument("--dir", default=".")

    c = sub.add_parser("check")
    c.add_argument("name")
    c.add_argument("--dir", default=".")
    c.add_argument("--app", default="Roblox Studio")
    c.add_argument("--crop")
    c.add_argument("--viewport", action="store_true")
    c.add_argument("--max", type=int, default=1600)
    c.add_argument("--grid", default="6x4")
    c.add_argument("--thresh", type=float, default=22.0)

    d = sub.add_parser("diff")
    d.add_argument("image_a")
    d.add_argument("image_b")
    d.add_argument("--grid", default="6x4")
    d.add_argument("--thresh", type=float, default=22.0)
    d.add_argument("--out")

    args = ap.parse_args()
    name = getattr(args, "name", None)
    if name is not None and (not name or name in {".", ".."} or "/" in name or "\\" in name):
        ap.error("Expected a simple reference name without path separators.")
    return {"save": cmd_save, "list": cmd_list, "check": cmd_check, "diff": cmd_diff}[args.cmd](args)


if __name__ == "__main__":
    sys.exit(main())
