#!/usr/bin/env python3
"""Draw three reward / chest-reveal flipbooks in PhotoCraft as four WHITE layers each (4x4, 16 frames, 1024x1024).
The game tints them by rarity, so one drawing serves every tier.

  reveal_burst  one-shot slam: full flash on frame 1, rays shoot out of a shock ring, then everything breaks into dashes
  rays_loop     slowly turning god rays, a seamless loop (frame 15 runs straight into frame 0) for the hold on the item
  star_pop      a 4-point sparkle that swells like a bubble, then pops into dashes (a particle texture, OneShot)

Usage:
  python3 reveal_flipbook.py --out out/reveal_v1 [--only reveal_burst,rays_loop,star_pop] [--seed 5]
Writes <out>/<effect>/layers/<effect>_000N_{Core,Mid,Rim,Glow}.png, <out>/<effect>/<effect>.pcraft and a preview PNG.
Check each with flipbook_preview.py <out>/<effect>/layers --out <out>/<effect>/preview.
"""
import argparse
import shutil
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from slash_flipbook import CELL, GRID, FRAMES, EDGE_MARGIN, PhotoCraft, check_bounds  # noqa: E402
from impact_flipbook import lerp, ease_out, polar, circle, ring_arcs  # noqa: E402

C = CELL / 2.0
GLOW_PAD = 3.0
GLOW_BLUR = 5.0
LAYERS = ["Glow", "Rim", "Mid", "Core"]


def sub(knots, op="combine"):
    return {"closed": True, "op": op, "knots": knots}


# ---------------------------------------------------------------- shared shapes
def wedge_ray(cx, cy, ang, r0, r1, half, pad=0.0, peak=0.78):
    """A god ray: a point at r0, widening to `half` radians at `peak` of its length, then tapering to a point at r1.
    Both ends taper (the drawing rule), and the sides bow outward a little so it isn't a flat triangle."""
    if r1 - r0 < 3:
        return None
    left, right = [], []
    n = 12
    for j in range(n + 1):
        u = j / n
        r = lerp(r0 - pad, r1 + pad, u)
        if u <= peak:
            w = half * (u / peak)
        else:
            w = half * ((1 - u) / (1 - peak)) ** 0.9
        w += pad / max(r, 6) * math.sin(math.pi * u)
        left.append(polar(cx, cy, ang + w, r))
        right.append(polar(cx, cy, ang - w, r))
    return left + right[::-1]


def spike(cx, cy, ang, r0, r1, half, pad=0.0):
    """A spike: wide at r0, concave sides, sharp tip at r1."""
    if r1 - r0 < 3:
        return None
    left, right = [], []
    for j in range(9):
        u = j / 8
        r = lerp(r0, r1 + pad, u)
        w = half * (1 - u) ** 1.6 + (pad / max(r, 1)) * (1 - u)
        left.append(polar(cx, cy, ang + w, r))
        right.append(polar(cx, cy, ang - w, r))
    return left + right[::-1]


def dash(cx, cy, ang, r0, r1, width, pad=0.0):
    """A radial dash pointed at both ends, thickness capped at a fifth of its length (no triangle teeth)."""
    length = r1 - r0
    if length < 3:
        return None
    width = min(width, 0.2 * length)
    mid = r0 + length * 0.45
    half = math.atan2(width / 2 + pad, mid)
    return [polar(cx, cy, ang, max(r0 - pad, 0)), polar(cx, cy, ang + half, mid),
            polar(cx, cy, ang, r1 + pad), polar(cx, cy, ang - half, mid)]


def astroid(cx, cy, R, rot=0.0, pad=0.0, squash=1.0, n=64):
    """4-point sparkle star (an astroid): sharp points on the axes, concave sides."""
    pts = []
    for j in range(n):
        t = 2 * math.pi * j / n
        x = (R + pad) * math.cos(t) ** 3
        y = (R + pad) * squash * math.sin(t) ** 3
        # fatten the middle a touch with the pad so the glow is not just lines
        if pad:
            x += pad * math.cos(t)
            y += pad * math.sin(t)
        xr = x * math.cos(rot) - y * math.sin(rot)
        yr = x * math.sin(rot) + y * math.cos(rot)
        pts.append([round(cx + xr, 2), round(cy - yr, 2)])
    return pts


# ---------------------------------------------------------------- reveal_burst
def burst_rays(rng, n=14):
    rays = []
    for i in range(n):
        ang = 2 * math.pi * i / n + rng.uniform(-0.06, 0.06)
        long = i % 2 == 0
        rays.append({"ang": ang, "len": (rng.uniform(0.94, 1.0) if long else rng.uniform(0.76, 0.84)),
                     "w": (0.17 if long else 0.12) * rng.uniform(0.9, 1.1), "long": long})
    return rays


def reveal_burst_state(f):
    # rays stay OUTSIDE the ring in every frame, so they never cross it like clock ticks
    if f <= 1:
        return {"disk": [44, 54][f], "ring": None, "tip": [0.86, 1.0][f], "dash": 0, "thick": [1.15, 1.1][f]}
    if f <= 5:
        t = ease_out((f - 2) / 3)
        return {"disk": 0, "ring": (lerp(58, 68, t), lerp(30, 60, t)), "tip": 1.0, "dash": 0,
                "thick": lerp(0.95, 0.65, t), "break": 0.0}
    if f <= 11:
        t = (f - 6) / 5
        return {"disk": 0, "ring": (lerp(70, 74, t), lerp(63, 72, t)), "tip": 1.0, "dash": lerp(0.8, 0.94, ease_out(t)),
                "thick": lerp(0.55, 0.2, t), "break": lerp(0.2, 0.9, t)}
    return {"disk": 0, "ring": None, "tip": 1.0, "dash": 0.95, "thick": 0.12, "sparkles": f - 12}


def reveal_burst_frame(layer, f, ctx):
    cx, cy = ctx["cx"], ctx["cy"]
    st = reveal_burst_state(f)
    pad = GLOW_PAD if layer == "Glow" else 0.0
    R_MAX = 104.0
    lw = {"Glow": 1.0, "Rim": 1.0, "Mid": 0.55, "Core": 0.22}[layer]
    subs = []
    ring = st.get("ring")
    for ray in ctx["rays"]:
        if st["dash"] > 0:
            if f >= 12 and not ray["long"]:
                continue
            tip = R_MAX * (0.97 if ray["long"] else 0.9)
            r0 = st["dash"] * tip
            if layer == "Core":
                r0 = r0 + (tip - r0) * 0.3
            poly = dash(cx, cy, ray["ang"], r0, tip, ray["w"] * st["thick"] * lw * tip * 0.8, pad)
        else:
            tip = R_MAX * ray["len"] * st["tip"]
            r0 = ring[0] * 0.92 if ring else 12.0
            if layer == "Core":
                tip = r0 + (tip - r0) * 0.7
            poly = spike(cx, cy, ray["ang"], r0, tip, ray["w"] * st["thick"] * lw, pad)
        if poly:
            subs.append(sub(poly))
    if st["disk"]:
        r = st["disk"] * {"Glow": 1.0, "Rim": 1.0, "Mid": 0.8, "Core": 0.55}[layer]
        subs.append(sub(circle(cx, cy, r + pad, 56)))
    if ring:
        r_out, r_in = ring
        if layer == "Mid":
            r_in = r_in + (r_out - r_in) * 0.35
        if layer == "Core":
            r_out = r_in + (r_out - r_in) * 0.45
        if st["break"] > 0.01:
            subs += [sub(a) for a in ring_arcs(cx, cy, r_out + pad, max(r_in - pad, 0), st["break"], ctx["phase"])]
        elif r_out - r_in > 1:
            subs.append(sub(circle(cx, cy, r_out + pad, 64)))
            subs.append(sub(circle(cx, cy, max(r_in - pad, 0.5), 64), "subtract"))
    if "sparkles" in st and layer != "Core":
        k = st["sparkles"]
        for sp in ctx["sparkles"]:
            R = sp["R"] * [0.7, 1.0, 0.75, 0.4][k]
            subs.append(sub(astroid(cx + sp["x"], cy + sp["y"], R, sp["rot"], pad)))
    return subs


# ---------------------------------------------------------------- rays_loop
def rays_loop_frame(layer, f, ctx):
    """God rays: Glow is a wide wedge of haze (blurred harder than usual, so its ends go soft); Rim, Mid and Core are
    thin pointed beams of light on top, each shorter and narrower, so the tinted light is hottest at the centre."""
    cx, cy = ctx["cx"], ctx["cy"]
    n = 10
    period = 2 * math.pi / (n / 2)          # the pattern repeats every 2 rays (long, short)
    spin = period * f / FRAMES               # one pattern period per 16 frames: seamless
    pulse = 1 + 0.05 * math.sin(2 * math.pi * f / FRAMES)
    subs = []
    for i in range(n):
        long = i % 2 == 0
        ang = 2 * math.pi * i / n + spin + ctx["jitter"][i]
        k = pulse if long else 2 - pulse
        if layer == "Glow":
            r1 = (84.0 if long else 66.0) * k
            poly = wedge_ray(cx, cy, ang, 8.0, r1, 0.21 if long else 0.15, 0.0, peak=0.96)
        else:
            reach = {"Rim": 1.0, "Mid": 0.74, "Core": 0.46}[layer]
            half = {"Rim": 0.075, "Mid": 0.045, "Core": 0.022}[layer] * (1.0 if long else 0.8)
            r1 = 8.0 + ((102.0 if long else 80.0) * k - 8.0) * reach
            poly = wedge_ray(cx, cy, ang, 8.0, min(r1, 104.0), half, 0.0, peak=0.42)
        if poly:
            subs.append(sub(poly))
    core = {"Glow": 26, "Rim": 16, "Mid": 11, "Core": 7}[layer] * (0.97 + 0.03 * math.sin(4 * math.pi * f / FRAMES))
    subs.append(sub(circle(cx, cy, core, 40)))
    return subs


# ---------------------------------------------------------------- star_pop
def star_pop_frame(layer, f, ctx):
    cx, cy = ctx["cx"], ctx["cy"]
    pad = GLOW_PAD if layer == "Glow" else 0.0
    R_BASE = 92.0
    scale = {"Glow": 1.0, "Rim": 1.0, "Mid": 0.62, "Core": 0.3}[layer]
    subs = []
    grow = [0.25, 0.5, 0.78, 0.98, 1.1, 1.0, 0.95, 1.03, 1.12]   # swell, overshoot, wobble like a bubble, swell to pop
    if f < len(grow):
        R = R_BASE * grow[f] * scale
        rot = math.radians(4 * f)
        squash = [1, 1, 1, 1, 0.94, 1.04, 1.0, 0.96, 1.0][f]
        if R > 2:
            subs.append(sub(astroid(cx, cy, R, rot, pad, squash)))
        if layer in ("Mid", "Core") or f <= 1:
            pass
        if layer != "Core":
            subs.append(sub(circle(cx, cy, (10 if layer == "Mid" else 13) * grow[f] + pad, 28)))
        else:
            subs.append(sub(circle(cx, cy, 6 * grow[f], 24)))
        return subs
    # pop: f9 a flash ring with dashes, f10-13 the dashes fly out and thin, f14-15 empty
    k = f - 9
    if k == 0:
        r_out, r_in = 44.0, 30.0
        if layer == "Core":
            r_out, r_in = 38.0, 33.0
        if layer == "Mid":
            r_in = 34.0
        subs.append(sub(circle(cx, cy, r_out + pad, 48)))
        subs.append(sub(circle(cx, cy, max(r_in - pad, 1), 48), "subtract"))
    if k <= 4:
        t = k / 4
        for i in range(8):
            ang = 2 * math.pi * i / 8 + math.pi / 8 + ctx["jitter"][i] * 0.5
            r1 = lerp(66, 104, ease_out(t)) * (1.0 if i % 2 == 0 else 0.86)
            length = lerp(26, 10, t) * (1.0 if i % 2 == 0 else 0.8)
            width = lerp(7, 2.4, t) * {"Glow": 1.0, "Rim": 1.0, "Mid": 0.55, "Core": 0.3}[layer]
            poly = dash(cx, cy, ang, r1 - length, r1, width, pad)
            if poly:
                subs.append(sub(poly))
    return subs


GLOW_BLUR_FOR = {"rays_loop": 9.0}   # god-ray haze wants softer ends than a hit

EFFECTS = {
    "reveal_burst": reveal_burst_frame,
    "rays_loop": rays_loop_frame,
    "star_pop": star_pop_frame,
}


def make_ctx(name, rng):
    if name == "reveal_burst":
        sparkles = []
        for i in range(7):
            ang = 2 * math.pi * i / 7 + rng.uniform(-0.3, 0.3)
            r = rng.uniform(60, 92)
            sparkles.append({"x": r * math.cos(ang), "y": -r * math.sin(ang), "R": rng.uniform(7, 12),
                             "rot": rng.uniform(0, 0.5)})
        return {"rays": burst_rays(rng), "phase": rng.uniform(0, math.pi), "sparkles": sparkles}
    if name == "rays_loop":
        jit = [rng.uniform(-0.05, 0.05) for _ in range(2)]
        # keep the loop seamless: ray i and ray i+2 must share a jitter, because ray i moves into ray i+2's place
        jit = [jit[i % 2] for i in range(10)]
        return {"jitter": jit}
    if name == "star_pop":
        return {"jitter": [rng.uniform(-0.15, 0.15) for _ in range(8)]}
    return {}


def frame_paths(name, layer, f, ctx):
    ox, oy = (f % GRID) * CELL, (f // GRID) * CELL
    local = dict(ctx, cx=ox + C, cy=oy + C)
    return EFFECTS[name](layer, f, local)


def draw(name, out_root, cli, seed, bg):
    rng = random.Random(seed)
    ctx = make_ctx(name, rng)
    out = os.path.join(out_root, name)
    os.makedirs(out, exist_ok=True)
    paths = {layer: [frame_paths(name, layer, f, ctx) for f in range(FRAMES)] for layer in LAYERS}
    for layer, per_frame in paths.items():
        sps = [s for fr in per_frame for s in fr]
        blur = GLOW_BLUR_FOR.get(name, GLOW_BLUR)
        need = EDGE_MARGIN + (3 * blur if layer == "Glow" else 2)
        ok, worst = check_bounds(sps, need)
        print(f"{name} {layer}: {len(sps)} subpaths, closest to a cell edge {worst:.1f}px (need {need:.0f})")
        if not ok:
            sys.exit(f"{name} {layer} gets too close to a cell edge")
    pc = PhotoCraft(cli, out)
    pc.call("doc.new", {"width": CELL * GRID, "height": CELL * GRID, "background": bg, "name": name})
    bg_id = pc.call("doc.inspect")["activeLayer"]
    for layer in LAYERS:
        pc.cmd("layer.new.layer", {"name": layer})
        for fr in paths[layer]:
            if not fr:
                continue
            pc.cmd("path.set", {"name": "work", "path": {"subpaths": fr, "fillRule": "nonzero"}})
            pc.cmd("path.fill", {"color": "#ffffff", "antiAlias": True})
            pc.cmd("path.delete", {"name": "work"})
        if layer == "Glow":
            pc.cmd("filter.blur.gaussianBlur", {"radius": GLOW_BLUR_FOR.get(name, GLOW_BLUR)})
    pc.cmd("layer.setProps", {"layer": bg_id, "visible": False})
    res = pc.call("doc.exportLayers", {"dir": "layers", "format": "png", "prefix": name, "visible_only": True})
    pc.cmd("layer.setProps", {"layer": bg_id, "visible": True})
    pc.call("doc.save", {"path": name + ".pcraft"})
    pc.call("doc.save", {"path": name + "_preview.png"})
    pc.close()
    print("\n".join(res["files"]))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--only", default=",".join(EFFECTS))
    ap.add_argument("--seed", type=int, default=5)
    ap.add_argument("--bg", default="#121820")
    ap.add_argument("--cli", default=shutil.which("photocraft-cli"))
    args = ap.parse_args()
    if not args.cli:
        ap.error("Add photocraft-cli to PATH or supply --cli with its absolute path.")
    out = os.path.abspath(os.path.expanduser(args.out))
    for name in args.only.split(","):
        draw(name.strip(), out, args.cli, args.seed, args.bg)


if __name__ == "__main__":
    main()
