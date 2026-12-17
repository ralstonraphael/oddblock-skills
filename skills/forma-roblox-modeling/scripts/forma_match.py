#!/usr/bin/env python3
"""Silhouette match: compare a Forma model's side view against a reference image.

Builds the model with Forma, renders one orthographic view, cuts both images down
to their silhouettes, scales them to the same box and writes a sheet:
reference | render | overlay, with the IoU (1.0 = identical outline).

    python3 forma_match.py ref.png model.forma [--view front] [--out sheet.png]
        [--ref-bg auto|white|black] [--flip]

Overlay colours: grey = both match, red = only in the reference (model is missing it),
blue = only in the model (model has too much).
"""
import argparse, os, shutil, subprocess, sys, tempfile
import numpy as np
from PIL import Image, ImageDraw

FORMA = os.environ.get("FORMA") or shutil.which("forma") or "forma"
SIDE = 512


def mask_from(img, bg):
    a = np.asarray(img.convert("RGBA")).astype(np.int16)
    rgb, alpha = a[..., :3], a[..., 3]
    if (alpha < 250).any() and (alpha < 10).mean() > 0.05:
        return alpha > 128  # transparent PNG: alpha is the silhouette
    if bg == "auto":
        corners = np.concatenate([rgb[:8, :8].reshape(-1, 3), rgb[:8, -8:].reshape(-1, 3),
                                  rgb[-8:, :8].reshape(-1, 3), rgb[-8:, -8:].reshape(-1, 3)])
        ref = np.median(corners, axis=0)
    else:
        ref = np.array([255, 255, 255] if bg == "white" else [0, 0, 0])
    return np.abs(rgb - ref).sum(axis=2) > 60


def drop_specks(mask, keep_frac=0.02):
    """Remove small separate blobs (labels, watermarks, dust) so they do not stretch the crop.
    Blobs smaller than keep_frac of the biggest blob are dropped. Pure numpy + a BFS on a
    downscaled copy, so it needs no scipy."""
    h, w = mask.shape
    step = max(1, max(h, w) // 300)
    small = mask[::step, ::step]
    sh, sw = small.shape
    lab = np.zeros(small.shape, np.int32)
    sizes = [0]
    for y0, x0 in zip(*np.nonzero(small)):
        if lab[y0, x0]:
            continue
        n = len(sizes); sizes.append(0); stack = [(y0, x0)]; lab[y0, x0] = n
        while stack:
            y, x = stack.pop(); sizes[n] += 1
            for yy in range(max(0, y - 1), min(sh, y + 2)):
                for xx in range(max(0, x - 1), min(sw, x + 2)):
                    if small[yy, xx] and not lab[yy, xx]:
                        lab[yy, xx] = n; stack.append((yy, xx))
    if len(sizes) <= 2:
        return mask
    big = max(sizes)
    keep_ids = np.array([s >= keep_frac * big for s in sizes]); keep_ids[0] = False
    keep_small = keep_ids[lab]
    # grow by one cell so edges lost to downscaling come back, then map to full size
    grown = keep_small.copy()
    grown[1:] |= keep_small[:-1]; grown[:-1] |= keep_small[1:]; grown[:, 1:] |= keep_small[:, :-1]; grown[:, :-1] |= keep_small[:, 1:]
    full = np.repeat(np.repeat(grown, step, 0), step, 1)[:h, :w]
    return mask & full


def fit(mask):
    """Crop to the silhouette, pad to a square, scale to SIDE x SIDE."""
    mask = drop_specks(mask)
    ys, xs = np.nonzero(mask)
    if not len(xs):
        sys.exit("No silhouette found. Try --ref-bg white or black.")
    crop = mask[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    h, w = crop.shape
    s = max(h, w)
    sq = np.zeros((s, s), bool)
    sq[(s - h) // 2:(s - h) // 2 + h, (s - w) // 2:(s - w) // 2 + w] = crop
    return np.asarray(Image.fromarray(sq.astype(np.uint8) * 255).resize((SIDE, SIDE), Image.NEAREST)) > 127


def main():
    p = argparse.ArgumentParser()
    p.add_argument("reference")
    p.add_argument("model")
    p.add_argument("--view", default="front", help="front|back|left|right|top (front = side profile when the gun points +X)")
    p.add_argument("--out", default=None)
    p.add_argument("--ref-bg", default="auto", choices=["auto", "white", "black"])
    p.add_argument("--flip", action="store_true", help="mirror the reference left-right")
    p.add_argument("--flipv", action="store_true", help="mirror the reference top-bottom")
    a = p.parse_args()

    with tempfile.TemporaryDirectory() as tmp:
        render = os.path.join(tmp, "view.png")
        r = subprocess.run([FORMA, "eval", "--scene", "--render", render, "--view", a.view, "--size", "1024", a.model],
                           capture_output=True, text=True)
        if r.returncode != 0:
            sys.exit(r.stdout + r.stderr)
        rend_img = Image.open(render).convert("RGB")
        m = mask_from(rend_img, "auto")
        m[: int(m.shape[0] * 0.05), : int(m.shape[1] * 0.12)] = False  # Forma's view label ("FRONT")
        m_rend = fit(m)

    ref_img = Image.open(a.reference)
    if a.flip:
        ref_img = ref_img.transpose(Image.FLIP_LEFT_RIGHT)
    if a.flipv:
        ref_img = ref_img.transpose(Image.FLIP_TOP_BOTTOM)
    m_ref = fit(mask_from(ref_img, a.ref_bg))

    inter = (m_ref & m_rend).sum()
    union = (m_ref | m_rend).sum()
    iou = inter / union if union else 0.0

    over = np.full((SIDE, SIDE, 3), 255, np.uint8)
    over[m_ref & m_rend] = (150, 150, 150)
    over[m_ref & ~m_rend] = (220, 50, 50)
    over[~m_ref & m_rend] = (50, 90, 220)

    tiles = [Image.fromarray((~m_ref).astype(np.uint8) * 255).convert("RGB"),
             Image.fromarray((~m_rend).astype(np.uint8) * 255).convert("RGB"),
             Image.fromarray(over)]
    sheet = Image.new("RGB", (SIDE * 3 + 40, SIDE + 50), "white")
    d = ImageDraw.Draw(sheet)
    for i, (t, label) in enumerate(zip(tiles, ["reference", "forma render", "overlay"])):
        sheet.paste(t, (10 + i * (SIDE + 10), 40))
        d.text((10 + i * (SIDE + 10), 12), label, fill="black")
    d.text((SIDE * 2 + 30, 12), f"overlay   IoU {iou:.3f}   red = missing, blue = extra", fill="black")
    out = a.out or os.path.splitext(a.model)[0] + f"_match_{a.view}.png"
    sheet.save(out)
    print(f"IoU {iou:.3f}  missing {(m_ref & ~m_rend).sum() / max(m_ref.sum(), 1):.1%}  "
          f"extra {(~m_ref & m_rend).sum() / max(m_rend.sum(), 1):.1%}  sheet {out}")


if __name__ == "__main__":
    main()
