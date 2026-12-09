"""Estimate image-aligned relative depth and sample visible part interiors."""

import argparse
import json
import sys
from pathlib import Path


MODEL_ID = "depth-anything/Depth-Anything-V2-Small-hf"
MODEL_REVISION = "5426e4f0f36572d16453bbda7a8389317b1bef99"


def estimate(args):
    import numpy as np
    import torch
    from PIL import Image, ImageOps
    from transformers import AutoImageProcessor, AutoModelForDepthEstimation

    if args.out.exists():
        raise ValueError(f"Output already exists: {args.out}. Choose a new directory.")
    with Image.open(args.image) as source:
        if getattr(source, "n_frames", 1) != 1:
            raise ValueError("Supply one still reference image.")
        reference = ImageOps.exif_transpose(source).convert("RGBA")
    foreground = np.asarray(reference.getchannel("A")) >= 128
    if not foreground.any():
        raise ValueError("The reference needs visible subject pixels with alpha >= 128.")
    backdrop = Image.new("RGBA", reference.size, (200, 200, 200, 255))
    rgb = Image.alpha_composite(backdrop, reference).convert("RGB")

    options = {
        "revision": MODEL_REVISION,
        "local_files_only": args.offline,
        "token": False,
    }
    processor = AutoImageProcessor.from_pretrained(MODEL_ID, use_fast=False, **options)
    model = AutoModelForDepthEstimation.from_pretrained(
        MODEL_ID, use_safetensors=True, **options
    ).eval()
    with torch.inference_mode():
        prediction = model(**processor(images=rgb, return_tensors="pt")).predicted_depth
        aligned = torch.nn.functional.interpolate(
            prediction[:, None], size=(reference.height, reference.width),
            mode="bicubic", align_corners=False,
        )[0, 0]
    depth = aligned.numpy().astype(np.float32, copy=False)
    if not np.isfinite(depth).all():
        raise ValueError("The model produced non-finite depth values.")
    low, high = (float(value) for value in np.percentile(depth[foreground], [2, 98]))
    if high <= low:
        low = float(depth[foreground].min())
        high = float(depth[foreground].max())
    if high <= low:
        raise ValueError("The prediction is flat. Try a clearer view with visible depth cues.")
    display = np.clip((depth - low) / (high - low), 0, 1)

    args.out.mkdir(parents=True)
    reference.save(args.out / "reference.png")
    np.save(args.out / "depth.npy", depth, allow_pickle=False)
    Image.fromarray(np.rint(display * 65535).astype("<u2")).save(args.out / "depth-16.png")
    Image.fromarray(np.rint(display * 255).astype(np.uint8)).save(args.out / "depth.png")
    metadata = {
        "model": MODEL_ID,
        "revision": MODEL_REVISION,
        "size_px": list(reference.size),
        "convention": "larger raw values and lighter PNG shades indicate nearer predictions",
        "units": "relative, uncalibrated, specific to this view",
        "display_mapping": {"black_at_or_below": low, "white_at_or_above": high},
        "display_range_source": "pixels with alpha >= 128 (whole image if opaque)",
    }
    (args.out / "depth.json").write_text(json.dumps(metadata, indent=2) + "\n", encoding="utf-8")
    print(f"Saved aligned reference, relative depth arrays and previews to {args.out}")


def sample(args):
    import numpy as np
    from PIL import Image

    depth = np.load(args.run / "depth.npy", allow_pickle=False)
    with Image.open(args.run / "reference.png") as reference:
        rgba = np.asarray(reference.convert("RGBA"))
    height, width = rgba.shape[:2]
    if depth.shape != (height, width):
        raise ValueError("The reference and depth array sizes differ.")

    regions = []
    for label, *coordinates in args.region:
        left, top, right, bottom = map(int, coordinates)
        if not (0 <= left < right <= width and 0 <= top < bottom <= height):
            raise ValueError(f"{label}: expected a non-empty rectangle inside {width} × {height}.")
        pixels = rgba[top:bottom, left:right]
        valid = pixels[:, :, 3] >= 128
        if not valid.any():
            raise ValueError(f"{label}: sample an opaque surface inside the part.")
        values = depth[top:bottom, left:right][valid]
        p25, median, p75 = np.percentile(values, [25, 50, 75])
        regions.append({
            "part": label,
            "box_px": [left, top, right, bottom],
            "pixels": int(valid.sum()),
            "relative_depth_median": float(median),
            "relative_depth_middle_50_percent": [float(p25), float(p75)],
            "median_rgb": np.rint(np.median(pixels[valid, :3], axis=0)).astype(int).tolist(),
        })
    print(json.dumps({"convention": "larger values predict nearer surfaces", "regions": regions}, indent=2))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_subparsers(dest="mode", required=True)
    generate = modes.add_parser("estimate", help="run Depth Anything V2 Small on this machine")
    generate.add_argument("image", type=Path)
    generate.add_argument("--out", required=True, type=Path, help="new output directory")
    generate.add_argument("--offline", action="store_true", help="require cached model files")
    generate.set_defaults(action=estimate)
    measure = modes.add_parser("sample", help="read part interiors in a completed depth run")
    measure.add_argument("run", type=Path)
    measure.add_argument("--region", action="append", nargs=5, required=True,
                         metavar=("PART", "LEFT", "TOP", "RIGHT", "BOTTOM"))
    measure.set_defaults(action=sample)
    args = parser.parse_args()
    try:
        args.action(args)
    except (ImportError, OSError, ValueError, RuntimeError) as exc:
        print(f"Depth Method: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
