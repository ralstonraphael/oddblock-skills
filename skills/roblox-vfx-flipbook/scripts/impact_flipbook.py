#!/usr/bin/env python3
"""Draw an anime hit-impact burst flipbook in PhotoCraft as four WHITE layers, plus a spark streak sprite.

The burst is directional: its spikes are longest on the +X side (screen right), so the game rotates the
particle to point along the on-screen hit direction. Timing follows the anime rule from the source videos:
the light is FULL on frame 1, then it cuts and breaks apart; it never fades in.

  frames 0-1   full flash: a fat spiky star with long spikes
  frames 2-5   the centre hollows into a shock ring, spikes shoot outward and thin
  frames 6-11  spikes detach from the centre and fly out as streaks, the ring breaks into arcs
  frames 12-15 a few thin slivers far out, then nothing

Usage:
  python3 impact_flipbook.py --out out/impact_v1 --seed 3 [--name impact]
Writes <out>/layers/<name>_000N_{Core,Mid,Rim,Glow}.png (1024x1024, 4x4), <out>/<name>.pcraft,
<out>/<name>_preview.png, and <out>/streak/<name>_streak_*.png (a 256x256 vertical spark streak, one layer
per file, for VelocityParallel spark particles). Then run flipbook_preview.py on <out>/layers.
"""
import argparse
import shutil
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from slash_flipbook import CELL, GRID, FRAMES, EDGE_MARGIN, PhotoCraft, check_bounds  # noqa: E402

C = CELL / 2.0
R_MAX = 100.0          # longest spike tip, px from the cell centre
GLOW_PAD = 3.0
GLOW_BLUR = 5.0


def lerp(a, b, t):
    return a + (b - a) * t


def ease_out(t):
    return 1 - (1 - t) ** 3


def polar(cx, cy, ang, r):
    return [round(cx + r * math.cos(ang), 2), round(cy - r * math.sin(ang), 2)]


def make_spikes(rng, n=9):
    """Fixed spike layout for the whole animation (so frames read as one burst)."""
    spikes = []
    for i in range(n):
        ang = 2 * math.pi * i / n + rng.uniform(-0.18, 0.18)
        # directional bias: spikes facing +X are longer and wider
        facing = 0.5 + 0.5 * math.cos(ang)
        length = lerp(0.45, 1.0, facing ** 1.4) * rng.uniform(0.85, 1.0)
        width = lerp(0.10, 0.20, facing) * rng.uniform(0.85, 1.15)    # half-angle at the base, radians
        spikes.append({"ang": ang, "len": length, "w": width, "drift": rng.uniform(0.9, 1.15)})
    return spikes


def frame_state(f):
    """Per-frame scalars: core star radius, ring inner radius, spike base and tip radii, thickness."""
    if f <= 1:
        return {"core": [46, 40][f], "hole": 0, "base": 0, "tip": [0.86, 1.0][f], "thick": 1.0, "ring": False}
    if f <= 5:
        t = (f - 2) / 3
        return {"core": lerp(38, 30, t), "hole": lerp(14, 26, ease_out(t)), "base": 0,
                "tip": 1.0, "thick": lerp(0.9, 0.6, t), "ring": True}
    if f <= 11:
        t = (f - 6) / 5
        return {"core": lerp(36, 52, t), "hole": lerp(30, 48, t), "base": lerp(0.42, 0.78, ease_out(t)),
                "tip": lerp(1.0, 1.0, t), "thick": lerp(0.5, 0.22, t), "ring": True, "ring_break": t}
    t = (f - 12) / 3
    return {"core": 0, "hole": 0, "base": lerp(0.82, 0.93, t), "tip": 1.0, "thick": lerp(0.18, 0.06, t),
            "ring": False, "slivers": True}


def spike_polygon(cx, cy, sp, st, layer, pad=0.0):
    tip_r = R_MAX * sp["len"] * st["tip"] * (sp["drift"] if st["base"] > 0 else 1.0)
    base_r = max(st["base"] * tip_r, 0.0)
    if tip_r - base_r < 3:
        return None
    hw = sp["w"] * st["thick"]
    if layer == "Mid":
        hw *= 0.6
    elif layer == "Core":
        hw *= 0.28
        tip_r = base_r + (tip_r - base_r) * 0.8
    if base_r > 0:                      # a detached streak: pointed at both ends
        mid_r = base_r + (tip_r - base_r) * 0.35
        half = math.atan2(hw * mid_r * 0.55 + pad, mid_r)
        pts = [polar(cx, cy, sp["ang"], max(base_r - pad, 0)),
               polar(cx, cy, sp["ang"] + half, mid_r),
               polar(cx, cy, sp["ang"], tip_r + pad),
               polar(cx, cy, sp["ang"] - half, mid_r)]
        return pts
    # attached spike: concave sides from a wide base to a sharp tip
    # once the centre hollows into a ring, spikes grow from the ring, never through the hole
    root_r = max(8.0, st["hole"] * 0.95)
    if tip_r - root_r < 4:
        return None
    pts = []
    for j in range(9):
        u = j / 8
        r = lerp(root_r, tip_r + pad, u)
        a = sp["ang"] + hw * (1 - u) ** 1.6 + (pad / max(r, 1)) * (1 - u)
        pts.append(polar(cx, cy, a, r))
    for j in range(8, -1, -1):
        u = j / 8
        r = lerp(root_r, tip_r + pad, u)
        a = sp["ang"] - hw * (1 - u) ** 1.6 - (pad / max(r, 1)) * (1 - u)
        pts.append(polar(cx, cy, a, r))
    return pts


def star_polygon(cx, cy, radius, rng_phase, points=12, depth=0.22, pad=0.0):
    pts = []
    for j in range(points * 2):
        a = math.pi * j / points + rng_phase
        r = radius * (1.0 if j % 2 == 0 else 1 - depth) + pad
        pts.append(polar(cx, cy, a, r))
    return pts


def circle(cx, cy, r, n=48):
    return [polar(cx, cy, 2 * math.pi * j / n, r) for j in range(n)]


def ring_arcs(cx, cy, r_out, r_in, breaks, phase, pad=0.0):
    """The ring as separate arcs once it breaks (breaks = 0 means whole)."""
    if breaks <= 0.01:
        return None
    arcs, n = [], 5
    for k in range(n):
        a0 = phase + 2 * math.pi * k / n
        span = (2 * math.pi / n) * (1 - 0.45 * breaks)   # keep arcs long so they read as dashes
        outer, inner = [], []
        for j in range(13):
            u = j / 12
            a = a0 + span * u
            taper = math.sin(math.pi * u) ** 0.6
            mid = (r_out + r_in) / 2
            hw = (r_out - r_in) / 2 * taper + pad
            outer.append(polar(cx, cy, a, mid + hw))
            inner.append(polar(cx, cy, a, mid - hw))
        arcs.append(outer + inner[::-1])
    return arcs


def frame_subpaths(layer, f, spikes, rng_phase):
    ox, oy = (f % GRID) * CELL, (f // GRID) * CELL
    cx, cy = ox + C, oy + C
    st = frame_state(f)
    pad = GLOW_PAD if layer == "Glow" else 0.0
    subs = []

    for sp in spikes:
        poly = spike_polygon(cx, cy, sp, st, layer, pad)
        if poly:
            subs.append({"closed": True, "op": "combine", "knots": poly})

    core = st["core"]
    if core > 0:
        scale = {"Glow": 1.0, "Rim": 1.0, "Mid": 0.78, "Core": 0.5}[layer]
        if layer == "Core" and st["ring"]:
            scale = 0.0                     # the hot centre only lives in the flash frames
        r = core * scale
        if st["ring"] and layer == "Mid":
            r = core * 0.97                 # Mid = the inner band of the ring, so the ring stays bright
        if r > 2:
            if not st["ring"]:
                subs.append({"closed": True, "op": "combine",
                             "knots": star_polygon(cx, cy, r, rng_phase, pad=pad)})
            else:
                hole = st["hole"] if layer != "Mid" else st["hole"] + (core - st["hole"]) * 0.3
                rb = st.get("ring_break", 0.0)
                arcs = ring_arcs(cx, cy, r + pad, max(hole - pad, 0), rb, rng_phase, 0)
                if arcs:
                    for arc in arcs:
                        subs.append({"closed": True, "op": "combine", "knots": arc})
                else:
                    subs.append({"closed": True, "op": "combine",
                                 "knots": star_polygon(cx, cy, r, rng_phase, pad=pad)})
                    if hole > 1:
                        subs.append({"closed": True, "op": "subtract", "knots": circle(cx, cy, hole)})
    return subs


def draw_streak(pc, layers_order):
    """A 256x256 vertical spark streak (pointed both ends, fat near the head), one white layer each."""
    cx = 128.0
    def streak(scale_w, pad):
        pts = []
        top, bot = 18.0, 238.0
        for j in range(21):
            u = j / 20
            y = lerp(top - pad, bot + pad, u)
            w = 14.0 * scale_w * math.sin(math.pi * u) ** 0.8 * (1.25 - 0.5 * u) + pad
            pts.append([round(cx + w, 2), round(y, 2)])
        for j in range(20, -1, -1):
            u = j / 20
            y = lerp(top - pad, bot + pad, u)
            w = 14.0 * scale_w * math.sin(math.pi * u) ** 0.8 * (1.25 - 0.5 * u) + pad
            pts.append([round(cx - w, 2), round(y, 2)])
        return [{"closed": True, "op": "combine", "knots": pts}]
    shapes = {"Glow": streak(1.0, 4.0), "Rim": streak(1.0, 0), "Mid": streak(0.6, 0), "Core": streak(0.28, 0)}
    for name in layers_order:
        pc.cmd("layer.new.layer", {"name": name})
        pc.cmd("path.set", {"name": "work", "path": {"subpaths": shapes[name], "fillRule": "nonzero"}})
        pc.cmd("path.fill", {"color": "#ffffff", "antiAlias": True})
        pc.cmd("path.delete", {"name": "work"})
        if name == "Glow":
            pc.cmd("filter.blur.gaussianBlur", {"radius": 4})


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--name", default="impact")
    ap.add_argument("--seed", type=int, default=3)
    ap.add_argument("--bg", default="#121820")
    ap.add_argument("--cli", default=shutil.which("photocraft-cli"))
    args = ap.parse_args()
    if not args.cli:
        ap.error("Add photocraft-cli to PATH or supply --cli with its absolute path.")

    out = os.path.abspath(os.path.expanduser(args.out))
    os.makedirs(os.path.join(out, "streak"), exist_ok=True)
    rng = random.Random(args.seed)
    spikes = make_spikes(rng)
    phase = rng.uniform(0, math.pi)

    layers = ["Glow", "Rim", "Mid", "Core"]
    paths = {name: [frame_subpaths(name, f, spikes, phase) for f in range(FRAMES)] for name in layers}
    for name, per_frame in paths.items():
        sps = [sp for fr in per_frame for sp in fr]
        need = EDGE_MARGIN + (3 * GLOW_BLUR if name == "Glow" else 2)
        ok, worst = check_bounds(sps, need)
        print(f"{name}: {len(sps)} subpaths, closest point to a cell edge {worst:.1f}px (need {need:.0f})")
        if not ok:
            sys.exit(f"{name} gets too close to a cell edge; lower R_MAX")

    pc = PhotoCraft(args.cli, out)
    pc.call("doc.new", {"width": CELL * GRID, "height": CELL * GRID, "background": args.bg, "name": args.name})
    bg_id = pc.call("doc.inspect")["activeLayer"]
    for name in layers:
        pc.cmd("layer.new.layer", {"name": name})
        for fr in paths[name]:
            if not fr:
                continue
            pc.cmd("path.set", {"name": "work", "path": {"subpaths": fr, "fillRule": "nonzero"}})
            pc.cmd("path.fill", {"color": "#ffffff", "antiAlias": True})
            pc.cmd("path.delete", {"name": "work"})
        if name == "Glow":
            pc.cmd("filter.blur.gaussianBlur", {"radius": GLOW_BLUR})
    pc.cmd("layer.setProps", {"layer": bg_id, "visible": False})
    res = pc.call("doc.exportLayers", {"dir": "layers", "format": "png", "prefix": args.name, "visible_only": True})
    pc.cmd("layer.setProps", {"layer": bg_id, "visible": True})
    pc.call("doc.save", {"path": args.name + ".pcraft"})
    pc.call("doc.save", {"path": args.name + "_preview.png"})
    pc.call("doc.close", {})

    pc.call("doc.new", {"width": 256, "height": 256, "background": "transparent", "name": args.name + "_streak"})
    first = pc.call("doc.inspect")["activeLayer"]
    draw_streak(pc, layers)
    pc.cmd("layer.delete", {"layer": first})
    res2 = pc.call("doc.exportLayers", {"dir": "streak", "format": "png", "prefix": args.name + "_streak",
                                        "visible_only": True})
    pc.close()
    print("\n".join(res["files"] + res2["files"]))


if __name__ == "__main__":
    main()
