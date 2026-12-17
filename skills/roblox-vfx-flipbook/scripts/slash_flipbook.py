#!/usr/bin/env python3
"""Draw an anime sword-slash flipbook in PhotoCraft as four WHITE layers.

Method (yorusdevs, "How Opus 5.5 drew every visual effect in my Roblox game"):
- the effect is drawn as code: outlines are point lists that PhotoCraft fills
- four separate white layers (Glow, Rim, Mid, Core) so the game tints each one
- 4x4 flipbook, 16 frames: grows in, lives, breaks apart
- no symmetry: thick head, long thin tail; both ends taper to a point on every frame
- the inner edge is torn ALONG the flow (slanted shards), never square bites
- thin rips inside so it reads as fast
- nothing within 4 px of a cell edge (else Roblox shows a box around the effect)

Usage:
  python3 slash_flipbook.py --out out/slash_v2 --seed 7 [--name slash]
Writes:
  <out>/layers/<name>_000N_{Core,Mid,Rim,Glow}.png   white on transparent, 1024x1024, 4x4 grid
  <out>/<name>.pcraft          the layers on a dark background (open it in the PhotoCraft app)
  <out>/<name>_preview.png     flattened white preview
A new --seed gives a new drawing with the same rules. Tune the look with the constants
below and the tables in frame_spec(). Then run flipbook_preview.py on <out>/layers.
"""
import argparse
import shutil
import json
import math
import os
import random
import subprocess
import sys

CELL = 256
GRID = 4
FRAMES = GRID * GRID
CX, CY = 128.0, 200.0                      # arc centre inside a cell (shape lands centred)
TH_TAIL, TH_HEAD = math.radians(150), math.radians(30)
W_MAX = 44.0                               # head thickness in px
GLOW_PAD = 4.0
GLOW_BLUR = 6.0
EDGE_MARGIN = 4


# ---------------------------------------------------------------- geometry

def profile(u, p=1.5, q=0.45):
    """0 at both ends, peak near u = p/(p+q) (thick head, long thin tail)."""
    if u <= 0.0 or u >= 1.0:
        return 0.0
    pk = p / (p + q)
    return (u ** p * (1 - u) ** q) / (pk ** p * (1 - pk) ** q)


def smoothstep(e0, e1, x):
    t = min(1.0, max(0.0, (x - e0) / (e1 - e0)))
    return t * t * (3 - 2 * t)


def make_teeth(rng, a, b, amp_lo, amp_hi):
    """Slanted tears along the flow: depth jumps in, then eases back toward the head."""
    teeth, s = [], a + rng.uniform(0.02, 0.06) * (b - a)
    while s < b:
        length = rng.uniform(0.05, 0.12)
        if rng.random() > 0.3:
            teeth.append((s, length, rng.uniform(amp_lo, amp_hi)))
        s += length + rng.uniform(0.0, 0.03)
    return teeth


def tear_at(teeth, s):
    for s0, length, amp in teeth:
        if s0 <= s < s0 + length:
            v = (s - s0) / length
            return amp * (1 - v) ** 1.3
    return 0.0


def frame_spec(f, rng):
    if f < 4:                                       # grow in
        a, b = 0.0, [0.36, 0.63, 0.85, 0.97][f]
        k, R, phase = [0.55, 0.78, 0.93, 1.0][f], 90.0 + f, "grow"
    elif f < 9:                                     # live
        i = f - 4
        a, b = [0.0, 0.05, 0.10, 0.16, 0.23][i], 1.0
        k, R, phase = [1.0, 1.0, 0.97, 0.94, 0.9][i], 94.0 + 1.2 * i, "live"
    else:                                           # break apart
        i = f - 9
        t = i / 6.0
        a, b = 0.30 + 0.45 * t, 1.0 - 0.06 * t
        k, R, phase = 0.6 - 0.45 * t, 100.0 + 1.0 * i, "break"   # thins to its outer edge

    frags = []
    if phase != "break":
        frags.append((a, b, 0.0, False))
    else:
        i = f - 9
        n = 2 + i // 2
        weights = [rng.uniform(0.7, 1.3) for _ in range(n)]
        gap = (0.03 + 0.015 * i) * (b - a)
        span = (b - a) - gap * (n - 1)
        s = a
        survive = 1.0 - 0.09 * i
        for wgt in weights:
            seg = span * wgt / sum(weights)
            if rng.random() < survive:
                drift = (1.5 + 1.4 * i) * rng.uniform(0.6, 1.3)
                frags.append((s, s + seg, drift, True))
            s += seg + gap
        if not frags:
            frags.append((a + 0.6 * (b - a), a + 0.8 * (b - a), 9.0, True))

    rips = []
    n_rips = {"grow": rng.randint(1, 2), "live": rng.randint(3, 5), "break": rng.randint(0, 2)}[phase]
    for _ in range(n_rips):
        u = rng.uniform(0.35, 0.9)
        rips.append((a + u * (b - a), rng.uniform(0.06, 0.15) * (b - a),
                     rng.uniform(0.35, 0.65), rng.uniform(1.2, 2.4)))

    return {
        "a": a, "b": b, "k": k, "R": R, "phase": phase, "frags": frags, "rips": rips,
        "rim_teeth": make_teeth(rng, a, b, 0.25, 0.6),
        "mid_teeth": make_teeth(rng, a, b, 0.15, 0.45),
    }


def width_at(spec, s, frag):
    a, b = spec["a"], spec["b"]
    w = W_MAX * spec["k"] * profile((s - a) / (b - a))
    fs0, fs1, _, taper = frag
    if taper:
        lu = (s - fs0) / (fs1 - fs0)
        w *= math.sin(math.pi * min(1.0, max(0.0, lu))) ** 0.7
        # a shard is a long dash, never a triangle: cap thickness at a fifth of its length
        frag_len_px = (fs1 - fs0) * abs(TH_HEAD - TH_TAIL) * spec["R"]
        w = min(w, 0.2 * frag_len_px)
    return w


def radii(layer, spec, s, frag):
    """(r_out, r_in) for a layer at arc position s; both measured from the arc centre."""
    R = spec["R"] + frag[2]
    w = width_at(spec, s, frag)
    if layer == "Glow":
        e = min(1.0, w / 8.0)
        return R + GLOW_PAD * e, R - w - GLOW_PAD * e
    if layer == "Rim":
        return R, R - w * (1 - tear_at(spec["rim_teeth"], s))
    if layer == "Mid":
        top = R - 0.10 * w
        return top, top - 0.68 * w * (1 - tear_at(spec["mid_teeth"], s))
    if layer == "Core":
        u = (s - spec["a"]) / (spec["b"] - spec["a"])
        top = R - 0.08 * w
        return top, top - 0.27 * w * smoothstep(0.15, 0.45, u)
    raise ValueError(layer)


def arc_xy(s, r, ox, oy):
    th = TH_TAIL + (TH_HEAD - TH_TAIL) * s
    return [round(ox + CX + r * math.cos(th), 2), round(oy + CY - r * math.sin(th), 2)]


def band_polygon(layer, spec, frag, ox, oy, extra_s=()):
    fs0, fs1 = frag[0], frag[1]
    n = 110
    ss = sorted(set([fs0 + (fs1 - fs0) * j / n for j in range(n + 1)] +
                    [s for s in extra_s if fs0 < s < fs1]))
    outer, inner = [], []
    for s in ss:
        r_out, r_in = radii(layer, spec, s, frag)
        r_in = min(r_in, r_out)
        outer.append(arc_xy(s, r_out, ox, oy))
        inner.append(arc_xy(s, r_in, ox, oy))
    return outer + inner[::-1]


def rip_polygon(spec, rip, ox, oy):
    sc, ls, depth, hw = rip
    frag = (spec["a"], spec["b"], 0.0, False)
    pts_a, pts_b = [], []
    for j in range(25):
        v = j / 24
        s = sc - ls / 2 + ls * v
        w = width_at(spec, s, frag)
        rc = spec["R"] - depth * w
        h = hw * math.sin(math.pi * v)
        pts_a.append(arc_xy(s, rc + h, ox, oy))
        pts_b.append(arc_xy(s, rc - h, ox, oy))
    return pts_a + pts_b[::-1]


def layer_subpaths(layer, specs):
    """Subpaths per frame (PhotoCraft caps one path at 4096 knots, so each frame is its own fill)."""
    return [frame_subpaths(layer, f, spec) for f, spec in enumerate(specs)]


def frame_subpaths(layer, f, spec):
    subpaths = []
    ox, oy = (f % GRID) * CELL, (f // GRID) * CELL
    teeth = spec["rim_teeth"] if layer == "Rim" else spec["mid_teeth"] if layer == "Mid" else []
    cuts = []
    for s0, length, _ in teeth:
        cuts += [s0 - 1e-4, s0, s0 + length]
    for frag in spec["frags"]:
        subpaths.append({"closed": True, "op": "combine",
                         "knots": band_polygon(layer, spec, frag, ox, oy, cuts)})
    if layer in ("Rim", "Mid") and spec["phase"] != "break":
        for rip in spec["rips"]:
            if width_at(spec, rip[0], (spec["a"], spec["b"], 0.0, False)) > 12:
                subpaths.append({"closed": True, "op": "subtract",
                                 "knots": rip_polygon(spec, rip, ox, oy)})
    return subpaths


def check_bounds(subpaths, margin):
    worst = CELL
    for sp in subpaths:
        if sp["op"] != "combine":
            continue
        for x, y in sp["knots"]:
            lx, ly = x % CELL, y % CELL
            worst = min(worst, lx, ly, CELL - lx, CELL - ly)
    return worst >= margin, worst


# ---------------------------------------------------------------- PhotoCraft

class PhotoCraft:
    def __init__(self, cli, cwd):
        # serve resolves file paths relative to its working directory and refuses absolute ones
        self.proc = subprocess.Popen([cli, "serve", "--automation-read-root", cwd,
                                      "--automation-write-root", cwd], stdin=subprocess.PIPE,
                                     stdout=subprocess.PIPE, text=True, cwd=cwd)
        self.n = 0

    def call(self, method, params=None):
        self.n += 1
        self.proc.stdin.write(json.dumps({"id": self.n, "method": method, "params": params or {}}) + "\n")
        self.proc.stdin.flush()
        while True:
            line = self.proc.stdout.readline()
            if not line:
                raise RuntimeError("photocraft-cli serve exited")
            msg = json.loads(line)
            if msg.get("id") == self.n:
                break
        if not msg.get("ok"):
            raise RuntimeError(f"{method}: {msg.get('error')}")
        return msg.get("result")

    def cmd(self, command, params=None):
        return self.call("engine.execute", {"command": command, "params": params or {}})

    def close(self):
        self.proc.stdin.close()
        self.proc.wait(timeout=30)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--name", default="slash")
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--bg", default="#121820")
    ap.add_argument("--cli", default=shutil.which("photocraft-cli"))
    args = ap.parse_args()
    if not args.cli:
        ap.error("Add photocraft-cli to PATH or supply --cli with its absolute path.")

    out = os.path.abspath(os.path.expanduser(args.out))
    os.makedirs(out, exist_ok=True)
    rng = random.Random(args.seed)
    specs = [frame_spec(f, rng) for f in range(FRAMES)]

    layers = ["Glow", "Rim", "Mid", "Core"]           # bottom to top
    paths = {name: layer_subpaths(name, specs) for name in layers}
    for name, per_frame in paths.items():
        sps = [sp for frame in per_frame for sp in frame]
        need = EDGE_MARGIN + (3 * GLOW_BLUR if name == "Glow" else 2)
        ok, worst = check_bounds(sps, need)
        print(f"{name}: {len(sps)} subpaths, closest point to a cell edge {worst:.1f}px (need {need:.0f})")
        if not ok:
            sys.exit(f"{name} gets too close to a cell edge; shrink R or W_MAX")

    pc = PhotoCraft(args.cli, out)
    pc.call("doc.new", {"width": CELL * GRID, "height": CELL * GRID,
                        "background": args.bg, "name": args.name})
    bg_id = pc.call("doc.inspect")["activeLayer"]
    ids = {}
    for name in layers:
        ids[name] = pc.cmd("layer.new.layer", {"name": name})["layer"]
        for frame in paths[name]:
            if not frame:
                continue
            pc.cmd("path.set", {"name": "work", "path": {"subpaths": frame, "fillRule": "nonzero"}})
            pc.cmd("path.fill", {"color": "#ffffff", "antiAlias": True})
            pc.cmd("path.delete", {"name": "work"})
        if name == "Glow":
            pc.cmd("filter.blur.gaussianBlur", {"radius": GLOW_BLUR})

    pc.cmd("layer.setProps", {"layer": bg_id, "visible": False})
    res = pc.call("doc.exportLayers", {"dir": "layers", "format": "png", "prefix": args.name, "visible_only": True})
    pc.cmd("layer.setProps", {"layer": bg_id, "visible": True})
    pc.call("doc.save", {"path": args.name + ".pcraft"})
    pc.call("doc.save", {"path": args.name + "_preview.png"})
    pc.close()
    print(json.dumps(res, indent=1)[:1500])


if __name__ == "__main__":
    main()
