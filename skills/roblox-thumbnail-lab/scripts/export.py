"""Export a Roblox image and a full-size/phone-size review sheet with Pillow."""
import argparse
from io import BytesIO
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageOps


FORMATS = {"thumbnail": (1920, 1080), "icon": (512, 512)}
JPEG_LIMIT = 3_000_000
LANCZOS = Image.Resampling.LANCZOS


def open_image(path):
    with Image.open(path) as source:
        return ImageOps.exif_transpose(source).convert("RGBA")


def export_image(image, path):
    for quality in range(95, 39, -5):
        buffer = BytesIO()
        image.save(buffer, format="JPEG", quality=quality, optimize=True, subsampling=0)
        if buffer.tell() < JPEG_LIMIT:
            path.write_bytes(buffer.getvalue())
            return
    raise ValueError("Could not export a JPEG under 3 MB")


def draw_headline(size, text, font_path, fill, title_size):
    width, height = size
    layer = Image.new("RGBA", size)
    draw = ImageDraw.Draw(layer)
    margin = round(width * 0.055)
    remaining = width - margin * 2
    for points in range(title_size, 15, -2):
        font = ImageFont.truetype(str(font_path), points)
        stroke = max(2, points // 17)
        box = draw.textbbox((0, 0), text, font=font, stroke_width=stroke)
        if box[2] - box[0] <= remaining and box[3] - box[1] < height * 0.32:
            draw.text((margin - box[0], margin - box[1]), text, fill=fill, font=font,
                      stroke_width=stroke, stroke_fill="#151926")
            return layer
    raise ValueError("Use a shorter headline or a narrower font")


def review_sheet(art, comparison, path):
    padding, label_height = 18, 32
    width = 500
    previews = [("Finished", art)]
    if comparison is not None:
        previews.insert(0, ("Uncomposited", comparison))
    large = [ImageOps.contain(image, (width, 290), LANCZOS) for _, image in previews]
    phone_widths = (180, 120) if art.width != art.height else (96, 64)
    row_height = max(image.height for image in large)
    phone_height = max(
        round(min(tile_width, tile_width * image.height / image.width))
        for _, image in previews for tile_width in phone_widths
    )
    phone_y = label_height + row_height + 34
    sheet = Image.new("RGB", (len(previews) * (width + padding) + padding,
                              phone_y + phone_height + padding), "#181b21")
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default(size=16)
    for index, ((name, image), large_image) in enumerate(zip(previews, large)):
        x = padding + index * (width + padding)
        draw.text((x, 9), name, fill="white", font=font)
        sheet.paste(large_image, (x, label_height))
        thumb_x = x
        for tile_width in phone_widths:
            phone = ImageOps.contain(image, (tile_width, tile_width), LANCZOS)
            draw.text((thumb_x, phone_y - 23), f"{tile_width} px", fill="#c3c9d2", font=font)
            sheet.paste(phone, (thumb_x, phone_y))
            thumb_x += tile_width + padding
    sheet.save(path)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("image", type=Path)
    parser.add_argument("output", type=Path, help="Directory for upload JPEG and review")
    parser.add_argument("--kind", choices=FORMATS, default="thumbnail")
    parser.add_argument("--compare", type=Path)
    parser.add_argument("--crop", action="store_true", help="Allow a centered crop to the target ratio")
    parser.add_argument("--text", help="Optional one-line headline at the upper left")
    parser.add_argument("--font", type=Path)
    parser.add_argument("--text-color", default="#ffd16f")
    parser.add_argument("--text-size", type=int, default=150)
    args = parser.parse_args()
    if args.text and not args.font:
        parser.error("--font is required with --text")
    if args.text and ("\n" in args.text or args.text_size < 16):
        parser.error("--text must be a single line and --text-size must be at least 16")

    size = FORMATS[args.kind]
    image = open_image(args.image)
    if not args.crop and abs(image.width / image.height / (size[0] / size[1]) - 1) > 0.01:
        parser.error("Aspect ratio differs. Reframe the source or explicitly pass --crop.")
    final = ImageOps.fit(image, size, LANCZOS)
    comparison = open_image(args.compare).convert("RGB") if args.compare else None
    args.output.mkdir(parents=True, exist_ok=True)
    if args.text:
        text_layer = draw_headline(size, args.text, args.font, args.text_color, args.text_size)
        text_layer.save(args.output / "headline.png")
        final = Image.alpha_composite(final, text_layer)
    matte = Image.new("RGBA", size, "#161a24")
    final = Image.alpha_composite(matte, final).convert("RGB")
    upload = args.output / f"{args.kind}.jpg"
    export_image(final, upload)
    # Inspect the exact compressed asset that would be uploaded.
    review_sheet(open_image(upload).convert("RGB"), comparison, args.output / "review.png")
    print(f"{upload} • {size[0]}×{size[1]} • {upload.stat().st_size:,} bytes")


if __name__ == "__main__":
    main()
