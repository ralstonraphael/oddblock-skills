#!/usr/bin/env python3
"""Put a tutorial frame crop next to your build at the same height, for the compare loop.

Usage:
  python3 -I side_by_side.py OUT.jpg --a FRAME.jpg [--a-crop X,Y,W,H] [--a-label "Tutorial 34:00"]
                                      --b BUILD.png [--b-crop X,Y,W,H] [--b-label "v2 build"]
                                      [--height 650]

Crops are in each image's own pixels. Both sides are scaled to --height so their
proportions can be compared directly.
"""
import argparse
import os

from PIL import Image, ImageDraw, ImageFont

FONTS = ["/System/Library/Fonts/Supplemental/Arial Bold.ttf", "C:/Windows/Fonts/arialbd.ttf",
         "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"]


def load(path, crop, height):
    im = Image.open(path).convert("RGB")
    if crop:
        x, y, w, h = (int(float(v)) for v in crop.split(","))
        im = im.crop((x, y, x + w, y + h))
    return im.resize((max(1, round(im.width * height / im.height)), height), Image.LANCZOS)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("out")
    ap.add_argument("--a", required=True)
    ap.add_argument("--a-crop")
    ap.add_argument("--a-label", default="Tutorial")
    ap.add_argument("--b", required=True)
    ap.add_argument("--b-crop")
    ap.add_argument("--b-label", default="Build")
    ap.add_argument("--height", type=int, default=650)
    x = ap.parse_args()

    a, b = load(x.a, x.a_crop, x.height), load(x.b, x.b_crop, x.height)
    font = next((ImageFont.truetype(f, 28) for f in FONTS if os.path.exists(f)), ImageFont.load_default())
    top, gap = 48, 12
    sheet = Image.new("RGB", (a.width + b.width + 3 * gap, x.height + top + gap), (24, 24, 24))
    d = ImageDraw.Draw(sheet)
    sheet.paste(a, (gap, top))
    sheet.paste(b, (2 * gap + a.width, top))
    d.text((gap, 10), x.a_label, font=font, fill=(255, 220, 0))
    d.text((2 * gap + a.width, 10), x.b_label, font=font, fill=(255, 220, 0))
    os.makedirs(os.path.dirname(os.path.abspath(x.out)), exist_ok=True)
    sheet.save(x.out, quality=90)
    print(x.out, sheet.size)


if __name__ == "__main__":
    main()
