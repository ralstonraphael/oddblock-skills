#!/usr/bin/env python3
"""Build a captioned storyboard: numbered panels in two columns, plus an optional loop card.

Usage:
  python3 -I storyboard.py SPEC.json OUT.jpg

SPEC.json:
  {
    "title": "THE FIRST FLIGHT",
    "subtitle": "A two-stage upgrade",          (optional)
    "image_dir": "...",                                     (optional; default: the spec's folder)
    "panels": [
      {"image": "ready.png", "title": "WINGS READY",
       "body": "Your glider is ready. The launch platform lights up.", "highlight": false}
    ],
    "loop": {"title": "THE LOOP", "lines": ["Steps 1 to 6 repeat ...", "", "You keep: ..."]}   (optional)
  }

Panels are resized to 800 x 450 (16:9). Bodies wrap to two lines at most.
An empty string in loop.lines adds a small gap.
"""
import json
import os
import sys

from PIL import Image, ImageDraw, ImageFont

BOLD = ["/System/Library/Fonts/Supplemental/Arial Bold.ttf", "C:/Windows/Fonts/arialbd.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"]
REG = ["/System/Library/Fonts/Supplemental/Arial.ttf", "C:/Windows/Fonts/arial.ttf",
       "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"]

YELLOW, CREAM, INK, BG, PINK = (255, 214, 10), (250, 244, 228), (20, 16, 10), (24, 20, 14), (230, 80, 160)
PW, PH, G, TOP = 800, 450, 28, 120


def font(paths, size):
    for p in paths:
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def wrap(draw, text, f, width):
    words, lines, cur = text.split(), [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if draw.textlength(trial, font=f) <= width or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    spec_path, out = sys.argv[1], sys.argv[2]
    with open(spec_path) as fh:
        spec = json.load(fh)
    base = os.path.expanduser(spec.get("image_dir") or os.path.dirname(os.path.abspath(spec_path)))
    panels, loop = spec["panels"], spec.get("loop")

    ft, fb, fnum = font(BOLD, 30), font(REG, 25), font(BOLD, 30)
    probe = ImageDraw.Draw(Image.new("RGB", (1, 1)))
    max_lines = max([len(wrap(probe, p.get("body", ""), fb, PW - 36)[:2]) for p in panels] + [1])
    CAP = 56 + 32 * max_lines

    slots = len(panels) + (1 if loop else 0)
    rows = (slots + 1) // 2
    W = 2 * PW + 3 * G
    H = TOP + rows * (PH + CAP) + (rows + 1) * G
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)

    def outlined(xy, s, f, fill=(255, 255, 255), stroke=4):
        d.text((xy[0] + 3, xy[1] + 4), s, font=f, fill=(0, 0, 0), stroke_width=stroke, stroke_fill=(0, 0, 0))
        d.text(xy, s, font=f, fill=fill, stroke_width=stroke, stroke_fill=(0, 0, 0))

    fh = font(BOLD, 56)
    outlined((G, 26), spec.get("title", ""), fh, YELLOW)
    if spec.get("subtitle"):
        x = G + d.textlength(spec.get("title", ""), font=fh) + 40
        d.text((x, 44), spec["subtitle"], font=font(REG, 34), fill=(235, 225, 200))

    def slot(i):
        c, r = i % 2, i // 2
        return G + c * (PW + G), TOP + G + r * (PH + CAP + G)

    for i, p in enumerate(panels):
        x, y = slot(i)
        path = os.path.join(base, p["image"])
        if not os.path.exists(path):
            sys.exit(f"missing panel image: {path}")
        img.paste(Image.open(path).convert("RGB").resize((PW, PH), Image.LANCZOS), (x, y))
        d.rectangle([x - 4, y - 4, x + PW + 3, y + PH + CAP + 3], outline=(0, 0, 0), width=5)
        d.rectangle([x, y + PH, x + PW - 1, y + PH + CAP - 1], fill=YELLOW if p.get("highlight") else CREAM)
        d.rectangle([x + 14, y + 14, x + 68, y + 68], fill=YELLOW, outline=(0, 0, 0), width=5)
        n = str(i + 1)
        d.text((x + 41 - d.textlength(n, font=fnum) / 2, y + 24), n, font=fnum, fill=(0, 0, 0))
        d.text((x + 18, y + PH + 10), p.get("title", ""), font=ft, fill=INK)
        for j, line in enumerate(wrap(d, p.get("body", ""), fb, PW - 36)[:2]):
            d.text((x + 18, y + PH + 50 + 32 * j), line, font=fb, fill=(40, 34, 24))

    if loop:
        x, y = slot(len(panels))
        d.rectangle([x - 4, y - 4, x + PW + 3, y + PH + CAP + 3], fill=PINK, outline=(0, 0, 0), width=5)
        outlined((x + 30, y + 28), loop.get("title", "THE LOOP"), font(BOLD, 44))
        fl, yy = font(BOLD, 30), y + 100
        for s in loop.get("lines", []):
            if s:
                outlined((x + 30, yy), s, fl, stroke=3)
            yy += 38 if s else 16

    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    img.save(out, quality=88)
    print(out, img.size)


if __name__ == "__main__":
    main()
