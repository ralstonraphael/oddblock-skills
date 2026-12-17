#!/usr/bin/env python3
"""Recover an exact RGBA image from two renders: one over black, one over white.

Usage:
  python3 -I alpha_from_bw.py OVER_BLACK.png OVER_WHITE.png OUT.png [--trim]

For each pixel, alpha = 1 - (white - black) / 255 (averaged over RGB), and
color = black / alpha. This keeps anti-aliased outlines and semi-transparent
panels exact, which a plain transparent export can lose. --trim crops the
result to its visible pixels and prints the box, so you can note the offset.
"""
import argparse

import numpy as np
from PIL import Image


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("over_black")
    ap.add_argument("over_white")
    ap.add_argument("out")
    ap.add_argument("--trim", action="store_true")
    a = ap.parse_args()

    blk = np.asarray(Image.open(a.over_black).convert("RGB")).astype(float)
    wht = np.asarray(Image.open(a.over_white).convert("RGB")).astype(float)
    if blk.shape != wht.shape:
        raise SystemExit(f"size mismatch: {blk.shape} vs {wht.shape}")

    alpha = 1.0 - (wht - blk).mean(axis=2) / 255.0
    alpha = alpha.clip(0.0, 1.0)
    safe = np.where(alpha > 1e-4, alpha, 1.0)[..., None]
    rgb = (blk / safe).clip(0, 255)
    rgba = np.dstack([rgb, alpha * 255.0]).round().astype(np.uint8)
    rgba[alpha <= 1e-4] = 0

    img = Image.fromarray(rgba)
    if a.trim:
        box = img.getbbox()
        if box:
            img = img.crop(box)
            print("trim box (left, top, right, bottom):", box)
    img.save(a.out)
    print(a.out, img.size)


if __name__ == "__main__":
    main()
