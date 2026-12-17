"""Label selected cut frames using the host Python's Pillow installation."""
import csv
from pathlib import Path
import sys

from PIL import Image, ImageDraw, ImageFont


def make_sheet(folder):
    with (folder / "review.csv").open(encoding="utf-8", newline="") as f:
        marks = list(csv.DictReader(f))
    cols = min(3, len(marks))
    rows = (len(marks) + cols - 1) // cols
    width, gap = 420, 12
    with Image.open(folder / "moment-0000.png") as first:
        height = max(1, round(width * first.height / first.width))
    step = height + 64
    page = Image.new("RGB", (cols * (width + gap) + gap, rows * step + gap), "#121720")
    draw = ImageDraw.Draw(page)
    small = ImageFont.load_default(size=14)
    title = ImageFont.load_default(size=18)
    for n, mark in enumerate(marks):
        x = gap + (n % cols) * (width + gap)
        y = gap + (n // cols) * step
        with Image.open(folder / f"moment-{n:04d}.png") as image:
            page.paste(image.resize((width, height), Image.Resampling.LANCZOS), (x, y))
        info = f"{mark['seconds']}s   /   Frame {mark['output_frame']}   /   Shot {mark['id']}"
        for line, font, dy, color in [(info, small, 7, "#85d9dc"), (mark["label"], title, 27, "white")]:
            line = " ".join(line.split())
            if draw.textlength(line, font=font) > width:
                line = line[:width]
                while draw.textlength(line + "...", font=font) > width:
                    line = line[:-1]
                line += "..."
            draw.text((x, y + height + dy), line, fill=color, font=font)
    page.save(folder / "review.png")


if __name__ == "__main__":
    make_sheet(Path(sys.argv[1]))
