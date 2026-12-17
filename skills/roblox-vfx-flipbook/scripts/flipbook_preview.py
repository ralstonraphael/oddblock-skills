#!/usr/bin/env python3
"""Tint and stack white flipbook layers the way the game will, and check the edge rule.

  python3 flipbook_preview.py <layers_dir> --out <dir> [--grid 4] [--fps 24]

<layers_dir> holds PNGs whose names end in _Glow, _Rim, _Mid, _Core (any subset).
Writes:
  palettes_sheet.png   the 4x4 sheet tinted in every palette, side by side
  palettes_anim.gif    the flipbook playing in every palette (what the swing will show)
and prints, per layer, the strongest alpha found within 4 px of any cell edge
(must be 0, or Roblox draws a visible box around the effect).
"""
import argparse
import glob
import os

import numpy as np
from PIL import Image

ORDER = ["Glow", "Rim", "Mid", "Core"]
PALETTES = {           # glow, rim, mid, core
    "storm":  ["#7a4dff", "#3fa9ff", "#c8f0ff", "#ffffff"],
    "fire":   ["#ff4a10", "#ff6a1a", "#ffc24a", "#fff8e0"],
    "poison": ["#38e04a", "#2fb83d", "#b8ff6a", "#f6ffe6"],
    "void":   ["#8a3cff", "#4b16b8", "#b77cff", "#f3e8ff"],
}
BG = np.array([13, 17, 23], dtype=np.float32) / 255.0


def hex_rgb(h):
    h = h.lstrip("#")
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], dtype=np.float32) / 255.0


def load_layers(d):
    layers = {}
    for name in ORDER:
        hits = sorted(glob.glob(os.path.join(d, f"*_{name}.png")))
        if hits:
            layers[name] = np.asarray(Image.open(hits[-1]).convert("RGBA"), dtype=np.float32) / 255.0
    return layers


def edge_report(layers, grid, margin=4):
    for name, img in layers.items():
        h, w = img.shape[:2]
        cw, ch = w // grid, h // grid
        worst = 0.0
        for gy in range(grid):
            for gx in range(grid):
                a = img[gy * ch:(gy + 1) * ch, gx * cw:(gx + 1) * cw, 3]
                border = np.concatenate([a[:margin].ravel(), a[-margin:].ravel(),
                                         a[:, :margin].ravel(), a[:, -margin:].ravel()])
                worst = max(worst, float(border.max()))
        status = "OK" if worst == 0 else "FAIL"
        print(f"{name}: max alpha within {margin}px of a cell edge = {worst * 255:.0f}/255  {status}")


def composite(layers, colors):
    first = next(iter(layers.values()))
    out = np.broadcast_to(BG, first.shape[:2] + (3,)).copy()
    for name, color in zip(ORDER, colors):
        if name not in layers:
            continue
        a = layers[name][..., 3:4] * layers[name][..., :3].mean(axis=2, keepdims=True)
        c = hex_rgb(color)
        if name == "Glow":
            out = out + c * a * 0.9            # LightEmission-like additive haze
        else:
            out = out * (1 - a) + c * a
    return np.clip(out, 0, 1)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("layers_dir")
    ap.add_argument("--out", required=True)
    ap.add_argument("--grid", type=int, default=4)
    ap.add_argument("--fps", type=int, default=24)
    ap.add_argument("--cell", type=int, default=256, help="preview size of one frame in the GIF")
    args = ap.parse_args()

    layers = load_layers(args.layers_dir)
    if not layers:
        raise SystemExit("no *_Glow/_Rim/_Mid/_Core PNGs found")
    edge_report(layers, args.grid)
    os.makedirs(args.out, exist_ok=True)

    sheets = {k: composite(layers, v) for k, v in PALETTES.items()}
    row = np.concatenate(list(sheets.values()), axis=1)
    Image.fromarray((row * 255).astype(np.uint8)).save(os.path.join(args.out, "palettes_sheet.png"))

    g = args.grid
    h, w = next(iter(sheets.values())).shape[:2]
    cw, ch = w // g, h // g
    frames = []
    for f in range(g * g):
        gx, gy = f % g, f // g
        tiles = [Image.fromarray((s[gy * ch:(gy + 1) * ch, gx * cw:(gx + 1) * cw] * 255).astype(np.uint8))
                 .resize((args.cell, args.cell), Image.LANCZOS) for s in sheets.values()]
        canvas = Image.new("RGB", (args.cell * len(tiles), args.cell))
        for i, t in enumerate(tiles):
            canvas.paste(t, (i * args.cell, 0))
        frames.append(canvas)
    blank = Image.new("RGB", frames[0].size, tuple(int(v * 255) for v in BG))
    seq = frames + [blank] * 6
    seq[0].save(os.path.join(args.out, "palettes_anim.gif"), save_all=True, append_images=seq[1:],
                duration=round(1000 / args.fps), loop=0)
    print("wrote", os.path.join(args.out, "palettes_sheet.png"), "and palettes_anim.gif")


if __name__ == "__main__":
    main()
