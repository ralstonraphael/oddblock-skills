#!/usr/bin/env python3
"""Put images in a labelled grid, for picking variants or showing video frames.

Usage:
  python3 -I contact_sheet.py OUT.jpg [--cols 2] [--width 640] [--caption badge|below] IMG[=LABEL] ...

Each image is scaled to --width; rows take the height of their tallest image.
A label defaults to the file name without its extension. "badge" draws the label
in a black box at the top left (good for timestamps and a/b/c/d); "below" adds a
caption strip under each image (good for numbered names).
"""
import argparse
import os
import sys

from PIL import Image, ImageDraw, ImageFont

FONT_PATHS = [
    "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
    "/Library/Fonts/Arial Bold.ttf",
    "C:/Windows/Fonts/arialbd.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
]


def load_font(size):
    for path in FONT_PATHS:
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("out")
    ap.add_argument("images", nargs="+", help="IMG or IMG=LABEL")
    ap.add_argument("--cols", type=int, default=2)
    ap.add_argument("--width", type=int, default=640)
    ap.add_argument("--caption", choices=["badge", "below"], default="badge")
    ap.add_argument("--gap", type=int, default=8)
    a = ap.parse_args()

    items = []
    for spec in a.images:
        path, _, label = spec.partition("=")
        if not os.path.exists(path):
            sys.exit(f"missing image: {path}")
        im = Image.open(path).convert("RGB")
        h = round(im.height * a.width / im.width)
        items.append((im.resize((a.width, h), Image.LANCZOS), label or os.path.splitext(os.path.basename(path))[0]))

    font = load_font(max(18, a.width // 26))
    cap_h = font.size + 20 if a.caption == "below" else 0
    rows = [items[i:i + a.cols] for i in range(0, len(items), a.cols)]
    row_h = [max(im.height for im, _ in r) + cap_h for r in rows]
    W = a.cols * a.width + (a.cols + 1) * a.gap
    H = sum(row_h) + (len(rows) + 1) * a.gap
    sheet = Image.new("RGB", (W, H), (20, 20, 20))
    d = ImageDraw.Draw(sheet)

    y = a.gap
    for r, rh in zip(rows, row_h):
        x = a.gap
        for im, label in r:
            sheet.paste(im, (x, y))
            if a.caption == "badge":
                tw = d.textlength(label, font=font)
                d.rectangle([x, y, x + tw + 16, y + font.size + 12], fill=(0, 0, 0))
                d.text((x + 8, y + 5), label, font=font, fill=(255, 220, 0))
            else:
                d.rectangle([x, y + im.height, x + a.width, y + im.height + cap_h], fill=(250, 244, 228))
                d.text((x + 10, y + im.height + 9), label, font=font, fill=(20, 16, 10))
            x += a.width + a.gap
        y += rh + a.gap

    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    sheet.save(a.out, quality=88)
    print(a.out, sheet.size)


if __name__ == "__main__":
    main()
