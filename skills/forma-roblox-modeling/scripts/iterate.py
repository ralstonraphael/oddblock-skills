#!/usr/bin/env python3
"""Fast iteration loop: every run is a new numbered version you can look at in about a second.

    python3 iterate.py gen_model.py --out runs/ [--ref sheet.png] [--match side_ref.png] [--watch]
    python3 iterate.py model.forma  --out runs/ ...

Each run writes runs/vNN.forma, vNN.glb and vNN_quad.png (Forma's own 4-view render, ~0.2 s),
plus vNN_cmp.jpg: the reference sheet on the left, the 4 views on the right. With --match it
also scores the side silhouette (IoU) against a side-view reference. Nothing is overwritten,
so any earlier version can be reopened, compared or handed over.

--watch rebuilds every time the generator (or .forma) is saved, so the loop is: edit a number,
save, look at the new vNN_cmp.jpg. Keep Blender for the end (studs, lit renders, FBX); it is
~100x slower per view than Forma, so it does not belong inside the loop.
"""
import argparse
import os
import re
import shutil
import subprocess
import sys
import time

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
FORMA = os.environ.get("FORMA") or shutil.which("forma") or os.path.expanduser("~/bin/forma")


def next_version(out):
    nums = [int(m.group(1)) for f in os.listdir(out) if (m := re.match(r"v(\d+)\.forma$", f))]
    return max(nums, default=0) + 1


def build(a):
    t0 = time.time()
    v = next_version(a.out)
    base = os.path.join(a.out, f"v{v:02d}")
    if a.model.endswith(".py"):
        src = subprocess.run([sys.executable, a.model], capture_output=True, text=True)
        if src.returncode:
            print(f"Generator failed with exit code {src.returncode}. Run it separately to diagnose.", file=sys.stderr)
            return False
        open(base + ".forma", "w").write(src.stdout)
    else:
        shutil.copy(a.model, base + ".forma")
    r = subprocess.run([FORMA, "eval", "--strict", "--scene", "--out", base + ".glb", "--render", base + "_quad.png",
                        "--view", "quad", "--size", str(a.size), base + ".forma"], capture_output=True, text=True)
    t_build = time.time() - t0
    log = r.stdout + r.stderr
    errs = [l for l in log.splitlines() if l.startswith(("ERR", "error", "Error")) or "WARN" in l]
    parts = len(re.findall(r"^- \w+:", log, re.M))
    if r.returncode or not all(os.path.isfile(base + suffix) for suffix in (".glb", "_quad.png")):
        print(f"v{v:02d} FAILED ({t_build:.2f}s)\n" + "\n".join(errs or log.splitlines()[-15:]), file=sys.stderr)
        return False
    msg = f"v{v:02d}: {parts} parts, built + 4 views in {t_build:.2f}s"
    matched = True
    if a.match:
        m = subprocess.run([sys.executable, os.path.join(HERE, "forma_match.py"), a.match, base + ".forma",
                            "--out", base + "_match.png"], capture_output=True, text=True)
        iou = re.search(r"IoU[^0-9]*([0-9.]+)", m.stdout)
        matched = m.returncode == 0 and iou is not None
        msg += f", side IoU {iou.group(1)}" if matched else ", match failed"
    quad = Image.open(base + "_quad.png").convert("RGB")
    if a.ref:
        ref = Image.open(a.ref).convert("RGB")
        ref = ref.resize((int(ref.width * quad.height / ref.height), quad.height))
        sheet = Image.new("RGB", (ref.width + quad.width, quad.height), "white")
        sheet.paste(ref, (0, 0)); sheet.paste(quad, (ref.width, 0))
    else:
        sheet = quad
    sheet.save(base + "_cmp.jpg", quality=88)
    print(msg + ("" if not errs else "\n  " + "\n  ".join(errs[:5])) + f"\n  -> {base}_cmp.jpg")
    return matched


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("model", help="generator .py (prints Forma code) or a .forma file")
    ap.add_argument("--out", default="runs")
    ap.add_argument("--ref", help="reference sheet to show beside the 4 views")
    ap.add_argument("--match", help="side-view reference for the silhouette IoU")
    ap.add_argument("--size", type=int, default=1200)
    ap.add_argument("--watch", action="store_true", help="rebuild on every save")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    success = build(a)
    if not a.watch:
        return 0 if success else 1
    last = os.path.getmtime(a.model)
    print("watching", a.model, "(Ctrl-C to stop)")
    while True:
        time.sleep(0.3)
        m = os.path.getmtime(a.model)
        if m != last:
            last = m
            build(a)


if __name__ == "__main__":
    sys.exit(main())
