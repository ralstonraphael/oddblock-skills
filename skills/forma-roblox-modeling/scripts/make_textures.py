#!/usr/bin/env python3
"""Draw a starter set of seamless game textures (our own, free to use in anything, CC0).

    python3 make_textures.py [--out ../assets/textures] [--size 512]

Every texture tiles seamlessly and is mid-grey around 0.5 unless it is a colour map, so it works
the way the stud tile does: multiply/overlay it on a part's own colour (render_studded.py --tile,
or a Roblox SurfaceAppearance / MaterialVariant ColorMap). Writes:

  plastic_speckle.png    moulded toy plastic: faint speckle and soft mottling
  brushed_metal.png      fine horizontal brushing for steel/aluminium parts
  rubber_knurl.png       diamond grip knurling for handles and pads
  carbon_weave.png       2x2 twill carbon fibre
  panel_lines.png        sci-fi panel seams with a few rivets (tile 2x2 panels)
  hazard_stripes.png     yellow/black 45-degree stripes (colour map)
  voxel_noise.png        per-voxel brightness jitter, 16x16 voxels per tile (for voxel/blocky models)
  scratches.png          light edge wear and scratches, mostly white (multiply for a used look)
"""
import argparse
import os

import numpy as np
from PIL import Image


def smooth_noise(n, cells, rng):
    """Seamless value noise: random grid on a torus, bicubic upscale with wrap."""
    g = rng.random((cells, cells))
    g = np.tile(g, (3, 3))
    im = Image.fromarray((g * 255).astype(np.uint8)).resize((n * 3, n * 3), Image.BICUBIC)
    return np.asarray(im, dtype=np.float32)[n:2 * n, n:2 * n] / 255.0


def save(arr, path):
    arr = np.clip(arr, 0, 1)
    if arr.ndim == 2:
        arr = np.dstack([arr] * 3)
    Image.fromarray((arr * 255).astype(np.uint8)).save(path)
    print("wrote", path)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "textures"))
    ap.add_argument("--size", type=int, default=512)
    a = ap.parse_args()
    n, rng = a.size, np.random.default_rng(7)
    os.makedirs(a.out, exist_ok=True)
    y, x = np.mgrid[0:n, 0:n] / n

    # plastic: big soft mottling + fine speckle
    plastic = 0.5 + 0.05 * (smooth_noise(n, 6, rng) - 0.5) + 0.04 * (rng.random((n, n)) - 0.5)
    save(plastic, os.path.join(a.out, "plastic_speckle.png"))

    # brushed metal: noise stretched along x
    streak = np.repeat(rng.random((n, 1)), n, axis=1)
    streak = 0.6 * streak + 0.4 * np.roll(streak, 1, axis=0)
    fine = np.asarray(Image.fromarray((rng.random((n, n // 16)) * 255).astype(np.uint8)).resize((n, n), Image.BILINEAR)) / 255.0
    save(0.5 + 0.12 * (streak - 0.5) + 0.05 * (fine - 0.5), os.path.join(a.out, "brushed_metal.png"))

    # rubber knurl: two crossing diagonal ridges -> raised diamonds
    k = 16
    d1 = np.abs(((x + y) * k) % 1 - 0.5) * 2
    d2 = np.abs(((x - y) * k) % 1 - 0.5) * 2
    knurl = np.minimum(d1, d2)
    save(0.38 + 0.28 * knurl, os.path.join(a.out, "rubber_knurl.png"))

    # carbon twill: alternating 2x2 blocks of over/under strands
    t = 8
    cx, cy = (x * t * 2).astype(int), (y * t * 2).astype(int)
    over = ((cx + cy) // 2) % 2 == 0
    u, v = (x * t * 2) % 1, (y * t * 2) % 1
    weave = np.where(over, 0.5 + 0.35 * np.sin(np.pi * u), 0.5 + 0.35 * np.sin(np.pi * v))
    save(0.25 + 0.4 * (weave - 0.15), os.path.join(a.out, "carbon_weave.png"))

    # panel lines: 2x2 panels with dark seams, light bevel edge and corner rivets
    p = 2
    px, py = (x * p) % 1, (y * p) % 1
    edge = np.minimum(np.minimum(px, 1 - px), np.minimum(py, 1 - py))
    panel = 0.5 + 0.0 * edge
    panel = np.where(edge < 0.008, 0.15, panel)
    panel = np.where((edge >= 0.008) & (edge < 0.02), 0.62, panel)
    for rx in (0.06, 0.94):
        for ry in (0.06, 0.94):
            r = np.hypot(px - rx, py - ry)
            panel = np.where(r < 0.018, 0.68 - 6 * r, panel)
    save(panel, os.path.join(a.out, "panel_lines.png"))

    # hazard stripes (colour)
    s = ((x + y) * 6) % 1 < 0.5
    col = np.where(s[..., None], np.array([0.98, 0.78, 0.1]), np.array([0.08, 0.08, 0.09]))
    save(col, os.path.join(a.out, "hazard_stripes.png"))

    # voxel noise: 16x16 cells, each its own brightness, faint grid line
    vox = 16
    vals = rng.random((vox, vox))
    cell = vals[(y * vox).astype(int) % vox, (x * vox).astype(int) % vox]
    gx, gy = (x * vox) % 1, (y * vox) % 1
    grid = (np.minimum(gx, gy) < 0.04)
    save(np.where(grid, 0.42, 0.5 + 0.12 * (cell - 0.5)), os.path.join(a.out, "voxel_noise.png"))

    # scratches: mostly white, thin random dark lines
    sc = np.ones((n, n), np.float32)
    for _ in range(140):
        x0, y0 = rng.integers(0, n, 2)
        ang = rng.uniform(0, np.pi)
        ln = rng.integers(n // 40, n // 8)
        for t_ in range(ln):
            xi, yi = int(x0 + np.cos(ang) * t_) % n, int(y0 + np.sin(ang) * t_) % n
            sc[yi, xi] = min(sc[yi, xi], rng.uniform(0.6, 0.85))
    save(sc * (0.96 + 0.04 * smooth_noise(n, 8, rng)), os.path.join(a.out, "scratches.png"))

    # contact sheet
    files = ["plastic_speckle", "brushed_metal", "rubber_knurl", "carbon_weave", "panel_lines", "hazard_stripes", "voxel_noise", "scratches"]
    th = 256
    sheet = Image.new("RGB", (th * 4, th * 2), "white")
    for i, f in enumerate(files):
        sheet.paste(Image.open(os.path.join(a.out, f + ".png")).convert("RGB").resize((th, th)), ((i % 4) * th, (i // 4) * th))
    sheet.save(os.path.join(a.out, "_contact_sheet.png"))
    print("wrote", os.path.join(a.out, "_contact_sheet.png"))


if __name__ == "__main__":
    main()
