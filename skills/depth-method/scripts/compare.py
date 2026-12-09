"""Compare a camera-matched Blender render to a reference without realignment."""

import argparse
import json
import sys
from pathlib import Path


def load(path):
    from PIL import Image, ImageOps

    with Image.open(path) as image:
        return ImageOps.exif_transpose(image).convert("RGBA")


def silhouette(image, mask_path):
    import numpy as np

    if mask_path is not None:
        mask = load(mask_path).convert("L")
        if mask.size != image.size:
            raise ValueError(f"Mask {mask_path} must match the image pixel dimensions.")
    else:
        mask = image.getchannel("A")
        if mask.getextrema()[0] >= 128:
            return None
    binary = np.asarray(mask) >= 128
    if not binary.any() or binary.all():
        raise ValueError("A silhouette mask needs both foreground and background pixels.")
    return binary


def compare(args):
    import numpy as np
    from PIL import Image

    reference, render = load(args.reference), load(args.render)
    if reference.size != render.size:
        raise ValueError(f"Reference {reference.size} and render {render.size} must match exactly.")

    target = silhouette(reference, args.reference_mask)
    actual = silhouette(render, args.render_mask)
    background = Image.new("RGBA", reference.size, (224, 224, 224, 255))
    ref_flat = Image.alpha_composite(background, reference).convert("RGB")
    render_flat = Image.alpha_composite(background, render).convert("RGB")
    overlay = Image.blend(ref_flat, render_flat, 0.5)
    panels = [ref_flat, render_flat, overlay]
    metrics = {"image_size_px": list(reference.size), "silhouette_iou": None}

    if target is not None and actual is not None:
        shared = target & actual
        missing = target & ~actual
        extra = actual & ~target
        metrics.update({
            "silhouette_iou": int(shared.sum()) / int((target | actual).sum()),
            "reference_only_pixels": int(missing.sum()),
            "render_only_pixels": int(extra.sum()),
            "silhouette_legend": {"red": "reference only", "blue": "render only", "grey": "overlap"},
        })
        diff = np.full((*target.shape, 3), 24, dtype=np.uint8)
        diff[shared] = (146, 146, 146)
        diff[missing] = (239, 79, 75)
        diff[extra] = (73, 141, 247)
        panels.append(Image.fromarray(diff))
    else:
        metrics["note"] = "IoU requires both silhouettes from transparent PNGs or explicit masks."

    width, height = reference.size
    sheet = Image.new("RGB", (width * len(panels), height))
    for index, panel in enumerate(panels):
        sheet.paste(panel, (width * index, 0))
    args.out.mkdir(parents=True)
    overlay.save(args.out / "overlay.png")
    if len(panels) == 4:
        panels[-1].save(args.out / "silhouette-diff.png")
    sheet.save(args.out / "comparison.png")
    (args.out / "metrics.json").write_text(json.dumps(metrics, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(metrics, indent=2))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("reference", type=Path)
    parser.add_argument("render", type=Path)
    parser.add_argument("--out", required=True, type=Path, help="new output directory")
    parser.add_argument("--reference-mask", type=Path, help="grayscale mask, white is foreground")
    parser.add_argument("--render-mask", type=Path, help="grayscale mask, white is foreground")
    args = parser.parse_args()
    try:
        if args.out.exists():
            raise ValueError(f"Output already exists: {args.out}. Choose a new directory.")
        compare(args)
    except (ImportError, OSError, ValueError) as exc:
        print(f"Depth Method: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
