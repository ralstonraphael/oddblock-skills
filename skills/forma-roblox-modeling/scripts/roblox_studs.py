#!/usr/bin/env python3
"""Copy Roblox Studio's stud texture atlas and cut it into tiles.

Usage:
  python3 -I roblox_studs.py OUTDIR [--studio PATH_TO_studs.dds]

Only reads from the Roblox Studio install; never writes inside it.
Default source on macOS:
  /Applications/RobloxStudio.app/Contents/Resources/PlatformContent/pc/textures/studs.dds
On Windows it is under %LOCALAPPDATA%\\Roblox\\Versions\\<version>\\PlatformContent\\pc\\textures\\studs.dds.

Writes to OUTDIR:
  roblox-studs.dds, roblox-studs.png   the atlas (128 x 2048, 16 square tiles stacked)
  atlas-tiles/tile-00.png ... 15       each tile
  roblox-stud-tile-128.png             tile 0: the classic 2 x 2 top stud, 64 px per stud
  roblox-studs-2x2-preview.png         tile 0 repeated 2 x 2
  overlay-test-green.png               a green gradient button before and after Overlay with tile 0
"""
import argparse
import os
import shutil
import sys

import numpy as np
from PIL import Image, ImageStat

MAC_DEFAULT = "/Applications/RobloxStudio.app/Contents/Resources/PlatformContent/pc/textures/studs.dds"


def find_windows():
    root = os.path.join(os.environ.get("LOCALAPPDATA", ""), "Roblox", "Versions")
    if not os.path.isdir(root):
        return None
    for v in sorted(os.listdir(root), reverse=True):
        p = os.path.join(root, v, "PlatformContent", "pc", "textures", "studs.dds")
        if os.path.exists(p):
            return p
    return None


def overlay(base, top):
    a = np.asarray(base).astype(float) / 255
    b = np.asarray(top).astype(float) / 255
    r = np.where(a < 0.5, 2 * a * b, 1 - 2 * (1 - a) * (1 - b))
    return Image.fromarray((r * 255).clip(0, 255).astype("uint8"))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("outdir")
    ap.add_argument("--studio", help="path to studs.dds")
    a = ap.parse_args()

    src = a.studio or (MAC_DEFAULT if os.path.exists(MAC_DEFAULT) else find_windows())
    if not src or not os.path.exists(src):
        sys.exit("studs.dds not found; pass --studio PATH")
    out = os.path.abspath(os.path.expanduser(a.outdir))
    install = os.path.dirname(os.path.abspath(src))
    if out.startswith(install) or "RobloxStudio.app" in out or os.path.join("Roblox", "Versions") in out:
        sys.exit("refusing to write inside the Roblox Studio install")
    os.makedirs(os.path.join(out, "atlas-tiles"), exist_ok=True)

    shutil.copy2(src, os.path.join(out, "roblox-studs.dds"))
    atlas = Image.open(os.path.join(out, "roblox-studs.dds"))
    atlas.load()
    atlas.save(os.path.join(out, "roblox-studs.png"))
    rgb = atlas.convert("RGB")
    w, h = rgb.size
    n = h // w
    print(f"atlas {w} x {h}, {n} tiles of {w} x {w}")
    for i in range(n):
        t = rgb.crop((0, i * w, w, (i + 1) * w))
        t.save(os.path.join(out, "atlas-tiles", f"tile-{i:02d}.png"))
        print(f"tile {i:02d} mean RGB", [round(v) for v in ImageStat.Stat(t).mean])

    t0 = rgb.crop((0, 0, w, w))
    t0.save(os.path.join(out, f"roblox-stud-tile-{w}.png"))
    prev = Image.new("RGB", (w * 2, w * 2))
    for x in range(2):
        for y in range(2):
            prev.paste(t0, (x * w, y * w))
    prev.save(os.path.join(out, "roblox-studs-2x2-preview.png"))

    W, H = 512, 256
    grad = np.zeros((H, W, 3), dtype=np.uint8)
    for y in range(H):
        f = y / H
        grad[y, :] = (int(90 - 50 * f), int(230 - 60 * f), int(80 - 40 * f))
    base = Image.fromarray(grad)
    tiled = Image.new("RGB", (W, H))
    for x in range(0, W, w):
        for y in range(0, H, w):
            tiled.paste(t0, (x, y))
    sheet = Image.new("RGB", (W * 2 + 30, H + 20), (30, 30, 30))
    sheet.paste(base, (10, 10))
    sheet.paste(overlay(base, tiled), (W + 20, 10))
    sheet.save(os.path.join(out, "overlay-test-green.png"))
    print("wrote", out)


if __name__ == "__main__":
    main()
