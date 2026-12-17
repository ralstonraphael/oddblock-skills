#!/usr/bin/env python3
"""Hero VFX set for the White Layer Method video, drawn in PhotoCraft as white layers.

Effects (each a 1024x1024 doc, 4x4 grid of 256 px frames, layers Glow / Rim / Mid / Core):
  cleave     heavy crescent slash: thick head, long tail, a thinner echo blade behind it,
             speed lines riding the outside of the arc, breaks into long dashes
  starhit    anime impact: frame 0-1 full flash with a 4-point star, then a shock ring with
             needle spikes, then the ring breaks into long arcs and dashes fly out
  bolt       lightning crackle for the weapon: jagged bolt with branches, new shape every 2 frames
  speedlines 3 full-size (1024) radial speed-line frames for an anime "impact frame" overlay

Run:  python3 hero_set.py --out "out/hero" [--only cleave]
"""
import argparse
import shutil
import math
import os
import random

from slash_flipbook import PhotoCraft  # noqa: E402  (the skill's PhotoCraft driver)

CELL, GRID, FRAMES = 256, 4, 16
LAYERS = ["Glow", "Rim", "Mid", "Core"]
GLOW_BLUR = 6.0


def smoothstep(e0, e1, x):
    t = min(1.0, max(0.0, (x - e0) / (e1 - e0)))
    return t * t * (3 - 2 * t)


def poly(knots, op="combine"):
    return {"closed": True, "op": op, "knots": [[round(x, 2), round(y, 2)] for x, y in knots]}


def needle(cx, cy, ang, r0, r1, w, ox, oy):
    """A long thin spike from radius r0 to r1 along angle ang, widest at 30% of its length."""
    dx, dy = math.cos(ang), -math.sin(ang)
    nx, ny = -dy, dx
    pts = []
    n = 14
    side_a, side_b = [], []
    for j in range(n + 1):
        u = j / n
        r = r0 + (r1 - r0) * u
        h = w * (math.sin(math.pi * min(1, u / 0.6) * 0.5) if u < 0.3 else (1 - u) / 0.7) * 0.5
        h = w * 0.5 * (u / 0.3 if u < 0.3 else (1 - u) / 0.7)
        px, py = ox + cx + dx * r, oy + cy + dy * r
        side_a.append((px + nx * h, py + ny * h))
        side_b.append((px - nx * h, py - ny * h))
    pts = side_a + side_b[::-1]
    return pts


def arc_band(cx, cy, th0, th1, r_out_fn, r_in_fn, ox, oy, n=90):
    outer, inner = [], []
    for j in range(n + 1):
        u = j / n
        th = th0 + (th1 - th0) * u
        ro, ri = r_out_fn(u), r_in_fn(u)
        ri = min(ri, ro)
        outer.append((ox + cx + ro * math.cos(th), oy + cy - ro * math.sin(th)))
        inner.append((ox + cx + ri * math.cos(th), oy + cy - ri * math.sin(th)))
    return outer + inner[::-1]


def ring(cx, cy, r_out, r_in, ox, oy, th0=0.0, th1=2 * math.pi, n=120):
    return arc_band(cx, cy, th0, th1, lambda u: r_out, lambda u: r_in, ox, oy, n)


# ------------------------------------------------------------------ cleave

def profile(u, p=1.6, q=0.42):
    if u <= 0 or u >= 1:
        return 0.0
    pk = p / (p + q)
    return (u ** p * (1 - u) ** q) / (pk ** p * (1 - pk) ** q)


def cleave_frames(rng):
    CX, CY = 128.0, 192.0
    TH_T, TH_H = math.radians(168), math.radians(12)
    W = 60.0
    frames = []
    for f in range(FRAMES):
        layers = {k: [] for k in LAYERS}
        ox, oy = (f % GRID) * CELL, (f // GRID) * CELL
        if f < 3:
            a, b, k, R = 0.0, [0.45, 0.78, 0.97][f], [0.7, 0.92, 1.0][f], 86 + 2 * f
            phase = "grow"
        elif f < 9:
            i = f - 3
            a, b, k, R = [0.0, 0.04, 0.09, 0.15, 0.22, 0.30][i], 1.0, [1.0, 1.0, 0.97, 0.93, 0.88, 0.82][i], 91 + 0.8 * i
            phase = "live"
        else:
            i = f - 9
            t = i / 6
            a, b, k, R = 0.36 + 0.42 * t, 1.0 - 0.05 * t, 0.62 - 0.46 * t, 96 + 0.8 * i
            phase = "break"

        def th(s):
            return TH_T + (TH_H - TH_T) * s

        def blade(s0, s1, k_, R_, wscale, drift=0.0, taper=False):
            """returns dict layer->polygon for one blade fragment s0..s1 of a blade spanning a..b."""
            out = {}
            def w(u_abs):
                uu = (u_abs - a) / (b - a)
                ww = W * k_ * wscale * profile(uu)
                if taper:
                    lu = (u_abs - s0) / (s1 - s0)
                    ww *= math.sin(math.pi * min(1, max(0, lu))) ** 0.7
                    ww = min(ww, 0.2 * (s1 - s0) * abs(TH_H - TH_T) * R_)
                return ww
            def band(fo, fi):
                n = 100
                outer, inner = [], []
                for j in range(n + 1):
                    s = s0 + (s1 - s0) * j / n
                    ww = w(s)
                    ro, ri = fo(ww), fi(ww, s)
                    ri = min(ri, ro)
                    outer.append((ox + CX + ro * math.cos(th(s)), oy + CY - ro * math.sin(th(s))))
                    inner.append((ox + CX + ri * math.cos(th(s)), oy + CY - ri * math.sin(th(s))))
                return outer + inner[::-1]
            Rr = R_ + drift
            out["Glow"] = band(lambda ww: Rr + 4 * min(1, ww / 8), lambda ww, s: Rr - ww - 4 * min(1, ww / 8))
            # torn inner edge: slanted shards along the flow
            def tear(s):
                v = (s * 23.0 + f * 0.37) % 1.0
                return 0.42 * (1 - v) ** 1.4 if int(s * 23.0 + f * 0.37) % 3 != 0 else 0.0
            out["Rim"] = band(lambda ww: Rr, lambda ww, s: Rr - ww * (1 - tear(s)))
            out["Mid"] = band(lambda ww: Rr - 0.1 * ww, lambda ww, s: Rr - 0.1 * ww - 0.62 * ww * (1 - 0.7 * tear(s + 0.013)))
            out["Core"] = band(lambda ww: Rr - 0.06 * ww,
                               lambda ww, s: Rr - 0.06 * ww - 0.24 * ww * smoothstep(0.12, 0.4, (s - a) / (b - a)))
            return out

        if phase != "break":
            main = blade(a, b, k, R, 1.0)
            for L in LAYERS:
                layers[L].append(poly(main[L]))
            # echo blade: thinner, inside the main one, lagging behind
            if f >= 1:
                ea = min(b - 0.2, a + 0.06)
                echo = blade(ea, b * 0.94, k * 0.55, R - 30, 0.55)
                for L in ("Glow", "Rim", "Mid"):
                    layers[L].append(poly(echo[L]))
            # rips inside the main blade
            for _ in range(rng.randint(2, 4) if phase == "live" else 1):
                sc = a + rng.uniform(0.4, 0.88) * (b - a)
                ls = rng.uniform(0.06, 0.13) * (b - a)
                pa, pb = [], []
                for j in range(25):
                    v = j / 24
                    s = sc - ls / 2 + ls * v
                    ww = W * k * profile((s - a) / (b - a))
                    if ww < 14:
                        pa = []
                        break
                    rc = R - rng.uniform(0.45, 0.6) * ww if j == 0 else rc
                    h = 1.8 * math.sin(math.pi * v)
                    pa.append((ox + CX + (rc + h) * math.cos(th(s)), oy + CY - (rc + h) * math.sin(th(s))))
                    pb.append((ox + CX + (rc - h) * math.cos(th(s)), oy + CY - (rc - h) * math.sin(th(s))))
                if pa:
                    for L in ("Rim", "Mid"):
                        layers[L].append(poly(pa + pb[::-1], "subtract"))
            # speed lines riding outside the arc (live frames)
            if phase == "live" or f == 2:
                for _ in range(rng.randint(3, 5)):
                    s0 = rng.uniform(a, b - 0.25)
                    s1 = min(b, s0 + rng.uniform(0.15, 0.32))
                    rr = R + rng.uniform(7, 15)
                    wd = rng.uniform(2.0, 3.4)
                    knots = arc_band(CX, CY, th(s0), th(s1),
                                     lambda u, rr=rr, wd=wd: rr + wd * math.sin(math.pi * u),
                                     lambda u, rr=rr: rr, ox, oy, 40)
                    layers["Rim"].append(poly(knots))
                    layers["Core"].append(poly(arc_band(CX, CY, th(s0), th(s1),
                                                        lambda u, rr=rr, wd=wd: rr + 0.45 * wd * math.sin(math.pi * u),
                                                        lambda u, rr=rr: rr, ox, oy, 40)))
        else:
            n = 3 + i // 2
            gap = (0.03 + 0.015 * i) * (b - a)
            span = (b - a) - gap * (n - 1)
            ws = [rng.uniform(0.7, 1.3) for _ in range(n)]
            s = a
            for wgt in ws:
                seg = span * wgt / sum(ws)
                if rng.random() < 1.0 - 0.08 * i:
                    drift = (2 + 1.6 * i) * rng.uniform(0.6, 1.3)
                    frag = blade(s, s + seg, k, R, 1.0, drift, taper=True)
                    for L in LAYERS:
                        layers[L].append(poly(frag[L]))
                s += seg + gap
        frames.append(layers)
    return frames, 22.0


# ------------------------------------------------------------------ starhit

def starhit_frames(rng):
    C = 128.0
    frames = []
    base_rot = math.radians(14)
    for f in range(FRAMES):
        L = {k: [] for k in LAYERS}
        ox, oy = (f % GRID) * CELL, (f // GRID) * CELL
        if f <= 1:
            # full flash: fat disk + 4-point star (long horizontal, shorter vertical)
            rd = [30, 38][f]
            sl = [(104, 20), (66, 16), (104, 20), (66, 16)] if f == 0 else [(112, 18), (74, 14), (112, 18), (74, 14)]
            L["Glow"].append(poly(ring(C, C, rd + 18, 0, ox, oy)))
            L["Rim"].append(poly(ring(C, C, rd, 0, ox, oy)))
            L["Mid"].append(poly(ring(C, C, rd - 6, 0, ox, oy)))
            L["Core"].append(poly(ring(C, C, rd - 13, 0, ox, oy)))
            for q, (ln, wd) in enumerate(sl):
                ang = base_rot + q * math.pi / 2
                L["Rim"].append(poly(needle(C, C, ang, rd * 0.4, ln, wd, ox, oy)))
                L["Mid"].append(poly(needle(C, C, ang, rd * 0.4, ln * 0.85, wd * 0.6, ox, oy)))
                L["Core"].append(poly(needle(C, C, ang, rd * 0.3, ln * 0.65, wd * 0.3, ox, oy)))
            # diagonal minor spikes
            for q in range(4):
                ang = base_rot + math.pi / 4 + q * math.pi / 2
                L["Rim"].append(poly(needle(C, C, ang, rd * 0.5, 58 + 6 * f, 10, ox, oy)))
                L["Core"].append(poly(needle(C, C, ang, rd * 0.5, 44 + 6 * f, 3.5, ox, oy)))
        elif f <= 4:
            # thick shock ring with a wobbling (crackling) outer edge and big needle spikes
            i = f - 2
            ro = [48, 62, 74][i]
            th_ = [26, 17, 11][i]
            ri = ro - th_
            ph = rng.uniform(0, 6.28)
            wob = lambda u, ro=ro, ph=ph: ro + 3.0 * math.sin(u * 2 * math.pi * 9 + ph) * math.sin(u * 2 * math.pi * 4 + 1)
            L["Glow"].append(poly(ring(C, C, ro + 6, max(0, ri - 6), ox, oy)))
            L["Rim"].append(poly(arc_band(C, C, 0, 2 * math.pi, wob, lambda u: ri, ox, oy, 160)))
            L["Mid"].append(poly(ring(C, C, ro - th_ * 0.12, ri + th_ * 0.3, ox, oy)))
            L["Core"].append(poly(ring(C, C, ro - th_ * 0.18, ro - th_ * 0.5, ox, oy)))
            nsp = 12
            for q in range(nsp):
                ang = base_rot + q * 2 * math.pi / nsp + rng.uniform(-0.15, 0.15)
                major = q % 3 == 0
                r1 = min(118, ro + (52 if major else 26) + rng.uniform(-4, 8))
                w = (14 if major else 7) * (1 - 0.18 * i)
                L["Rim"].append(poly(needle(C, C, ang, ri + 2, r1, w, ox, oy)))
                L["Core"].append(poly(needle(C, C, ang, ro - 2, r1 - 8, w * 0.32, ox, oy)))
                if major:
                    L["Mid"].append(poly(needle(C, C, ang, ri + 2, r1 - 4, w * 0.6, ox, oy)))
        else:
            # the ring shatters into long arcs that drift out and thin, dashes fly out past them
            i = f - 5
            t = i / 10
            ro = 80 + 26 * t
            th_ = max(1.6, 8 - 7 * t)
            narcs = 6 + i // 2
            for q in range(narcs):
                if q > 0 and rng.random() < 0.06 * i:
                    continue
                c = q * 2 * math.pi / narcs + rng.uniform(-0.12, 0.12) + 0.06 * i
                half = (math.pi / narcs) * (0.78 - 0.5 * t)
                L["Rim"].append(poly(arc_band(C, C, c - half, c + half,
                                              lambda u: ro + th_ * 0.5 * math.sin(math.pi * u) ** 0.6,
                                              lambda u: ro - th_ * 0.5 * math.sin(math.pi * u) ** 0.6, ox, oy, 40)))
                L["Mid"].append(poly(arc_band(C, C, c - half * 0.85, c + half * 0.85,
                                              lambda u: ro + th_ * 0.3 * math.sin(math.pi * u),
                                              lambda u: ro - th_ * 0.3 * math.sin(math.pi * u), ox, oy, 30)))
                L["Core"].append(poly(arc_band(C, C, c - half * 0.6, c + half * 0.6,
                                               lambda u: ro + th_ * 0.15 * math.sin(math.pi * u),
                                               lambda u: ro - th_ * 0.15 * math.sin(math.pi * u), ox, oy, 30)))
            if i < 3:
                L["Glow"].append(poly(ring(C, C, ro + 4, ro - 5, ox, oy)))
            nd = max(4, 14 - i)
            for q in range(nd):
                ang = rng.uniform(0, 2 * math.pi)
                r0 = 50 + 58 * t + rng.uniform(-8, 8)
                ln = (40 - 26 * t) * rng.uniform(0.7, 1.2)
                r1 = min(118, r0 + ln)
                if r1 - r0 < 6:
                    continue
                L["Rim"].append(poly(needle(C, C, ang, r0, r1, 5.5 * (1 - 0.5 * t), ox, oy)))
                L["Mid"].append(poly(needle(C, C, ang, r0, r1, 3.0 * (1 - 0.5 * t), ox, oy)))
                L["Core"].append(poly(needle(C, C, ang, r0 + 2, r1 - 2, 1.4, ox, oy)))
        frames.append(L)
    return frames, 22.0


# ------------------------------------------------------------------ bolt

def jag_path(rng, x0, y0, x1, y1, n, amp):
    pts = []
    for j in range(n + 1):
        u = j / n
        x = x0 + (x1 - x0) * u
        y = y0 + (y1 - y0) * u
        if 0 < j < n:
            dx, dy = x1 - x0, y1 - y0
            L = math.hypot(dx, dy)
            nx, ny = -dy / L, dx / L
            o = rng.uniform(-amp, amp) * math.sin(math.pi * u) ** 0.5
            x += nx * o
            y += ny * o
        pts.append((x, y))
    return pts


def thick(pts, w, ox, oy):
    a, b = [], []
    n = len(pts)
    for j, (x, y) in enumerate(pts):
        u = j / (n - 1)
        ww = w * 0.5 * math.sin(math.pi * min(1, max(0.02, u))) ** 0.6
        if j == 0:
            dx, dy = pts[1][0] - x, pts[1][1] - y
        elif j == n - 1:
            dx, dy = x - pts[j - 1][0], y - pts[j - 1][1]
        else:
            dx, dy = pts[j + 1][0] - pts[j - 1][0], pts[j + 1][1] - pts[j - 1][1]
        L = math.hypot(dx, dy) or 1
        nx, ny = -dy / L, dx / L
        a.append((ox + x + nx * ww, oy + y + ny * ww))
        b.append((ox + x - nx * ww, oy + y - ny * ww))
    return a + b[::-1]


def bolt_frames(rng):
    frames = []
    shapes = {}
    for f in range(FRAMES):
        L = {k: [] for k in LAYERS}
        ox, oy = (f % GRID) * CELL, (f // GRID) * CELL
        key = f // 2
        if key not in shapes:
            r2 = random.Random(rng.random())
            main = jag_path(r2, 128 + r2.uniform(-20, 20), 228, 128 + r2.uniform(-20, 20), 28, 9, 26)
            branches = []
            for _ in range(r2.randint(2, 3)):
                j = r2.randint(2, 6)
                x0, y0 = main[j]
                ang = r2.choice([-1, 1]) * r2.uniform(0.5, 1.1)
                ln = r2.uniform(40, 70)
                x1 = min(226, max(30, x0 + math.sin(ang) * ln))
                y1 = max(30, y0 - math.cos(ang) * ln)
                branches.append(jag_path(r2, x0, y0, x1, y1, 4, 10))
            shapes[key] = (main, branches)
        main, branches = shapes[key]
        dim = 1.0 if f % 2 == 0 else 0.7
        for pts, w in [(main, 9 * dim)] + [(b, 5 * dim) for b in branches]:
            L["Glow"].append(poly(thick(pts, w + 8, ox, oy)))
            L["Rim"].append(poly(thick(pts, w, ox, oy)))
            L["Mid"].append(poly(thick(pts, w * 0.6, ox, oy)))
            L["Core"].append(poly(thick(pts, w * 0.28, ox, oy)))
        frames.append(L)
    return frames, 22.0


# ------------------------------------------------------------------ speedlines (full 1024 frames)

def speedline_layers(rng):
    """3 frames, each a full 1024 image: needles pointing at the centre, empty middle."""
    out = []
    C = 512.0
    for fr in range(3):
        sps = []
        n = 70
        for q in range(n):
            ang = (q + rng.uniform(-0.4, 0.4)) * 2 * math.pi / n
            r0 = rng.uniform(250, 400)
            r1 = 760  # beyond the corner; clipped by the canvas
            w = rng.uniform(5, 16)
            # needle pointing inward: widest at the outside
            dx, dy = math.cos(ang), -math.sin(ang)
            nx, ny = -dy, dx
            p_in = (C + dx * r0, C + dy * r0)
            p_out_a = (C + dx * r1 + nx * w, C + dy * r1 + ny * w)
            p_out_b = (C + dx * r1 - nx * w, C + dy * r1 - ny * w)
            sps.append(poly([p_in, p_out_a, p_out_b]))
        out.append(sps)
    return out


# ------------------------------------------------------------------ driver

def draw_grid(pc, name, frames, out):
    pc.call("doc.new", {"width": CELL * GRID, "height": CELL * GRID, "background": "#121820", "name": name})
    bg = pc.call("doc.inspect")["activeLayer"]
    for Ln in LAYERS:
        pc.cmd("layer.new.layer", {"name": Ln})
        for fr in frames:
            sps = fr[Ln]
            if not sps:
                continue
            pc.cmd("path.set", {"name": "work", "path": {"subpaths": sps, "fillRule": "nonzero"}})
            pc.cmd("path.fill", {"color": "#ffffff", "antiAlias": True})
            pc.cmd("path.delete", {"name": "work"})
        if Ln == "Glow":
            pc.cmd("filter.blur.gaussianBlur", {"radius": GLOW_BLUR})
    pc.cmd("layer.setProps", {"layer": bg, "visible": False})
    pc.call("doc.exportLayers", {"dir": "layers", "format": "png", "prefix": name, "visible_only": True})
    pc.cmd("layer.setProps", {"layer": bg, "visible": True})
    pc.call("doc.save", {"path": name + ".pcraft"})
    pc.call("doc.save", {"path": name + "_preview.png"})


def check(frames, name):
    for Ln in LAYERS:
        need = 4 + (3 * GLOW_BLUR if Ln == "Glow" else 2)
        worst = CELL
        for fr in frames:
            for sp in fr[Ln]:
                if sp["op"] != "combine":
                    continue
                for x, y in sp["knots"]:
                    lx, ly = x % CELL, y % CELL
                    worst = min(worst, lx, ly, CELL - lx, CELL - ly)
        flag = "OK" if worst >= need else "TOO CLOSE"
        print(f"{name} {Ln}: closest {worst:.1f}px (need {need:.0f}) {flag}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--only", default="")
    ap.add_argument("--seed", type=int, default=21)
    ap.add_argument("--cli", default=shutil.which("photocraft-cli"))
    args = ap.parse_args()
    if not args.cli:
        ap.error("Add photocraft-cli to PATH or supply --cli with its absolute path.")
    root = os.path.abspath(os.path.expanduser(args.out))
    makers = {"cleave": cleave_frames, "starhit": starhit_frames, "bolt": bolt_frames}
    todo = [args.only] if args.only else list(makers) + ["speedlines"]
    for name in todo:
        out = os.path.join(root, name)
        os.makedirs(out, exist_ok=True)
        rng = random.Random(args.seed)
        pc = PhotoCraft(args.cli, out)
        if name == "speedlines":
            pc.call("doc.new", {"width": 1024, "height": 1024, "background": "#121820", "name": name})
            bg = pc.call("doc.inspect")["activeLayer"]
            for k, sps in enumerate(speedline_layers(rng)):
                pc.cmd("layer.new.layer", {"name": f"F{k}"})
                pc.cmd("path.set", {"name": "work", "path": {"subpaths": sps, "fillRule": "nonzero"}})
                pc.cmd("path.fill", {"color": "#ffffff", "antiAlias": True})
                pc.cmd("path.delete", {"name": "work"})
            pc.cmd("layer.setProps", {"layer": bg, "visible": False})
            pc.call("doc.exportLayers", {"dir": "layers", "format": "png", "prefix": name, "visible_only": True})
            pc.cmd("layer.setProps", {"layer": bg, "visible": True})
            pc.call("doc.save", {"path": name + ".pcraft"})
            pc.call("doc.save", {"path": name + "_preview.png"})
        else:
            frames, _ = makers[name](rng)
            check(frames, name)
            draw_grid(pc, name, frames, out)
        pc.close()
        print("done", name)


if __name__ == "__main__":
    main()
