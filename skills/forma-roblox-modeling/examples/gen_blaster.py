#!/usr/bin/env python3
"""Generator example: a toy sci-fi blaster built 1:1 from a turnaround sheet + exploded diagram.

    python3 gen_blaster.py > blaster.forma
    forma eval --strict --scene --out blaster.glb --render blaster_quad.png --view quad blaster.forma

How it was made (the method SKILL.md teaches):
1. Reference PACK first, not one picture: blaster_turnaround.png (side, top, front, back and
   3/4 of the same object in ONE image, so the views agree) and blaster_exploded_ref.png (every
   part pulled apart: where one part ends, the next begins, and how they connect).
2. Every part is measured in pixels: heights and outlines from the SIDE view, widths from the
   TOP and FRONT views (each converted with its own scale).
3. No cookie-cutter slabs. Bodies are lofts of rounded sections (scripts/shapes.py): each
   section is as tall as the side view and as wide as the top view at that spot, so the part is
   round from every angle. Frames, loops and levers are rounded tubes swept along a path.
   Trims, glow lines and vents are swept ON the curved surface, not stuck on as flat plates.
4. The layout follows how a hand holds it: grip under the rear of the body, lever just ahead
   of it inside a closed finger loop, the tank ahead of the loop, the shoulder rest on the
   bore axis, the sight on top above the grip.

Layout: +X forward, Z up, Y across. About 4.6 studs long. Pixel coordinates are from the side
panel of blaster_turnaround.png (x right, y down).
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
from shapes import superellipse, Station, smooth_stations, catmull_open, catmull_closed, fmt3, resample  # noqa: E402

S = 4.6 / 1230          # studs per side-view pixel (the toy is 1230 px long, x 75..1305)
X0, Y0 = 690, 171       # side pixel that becomes the origin: under the sight, on the bore axis

lines = []
out = lines.append


def X(px):
    return (px - X0) * S


def Z(py):
    return (Y0 - py) * S


def r4(v):
    return round(v, 4)


def R(v):
    return r4(v * S)


def smooth_rows(rows, steps=3):
    """Catmull-Rom through rows of numbers (tuples), so outlines are curves, not polylines."""
    if steps <= 1 or len(rows) < 3:
        return [tuple(r) for r in rows]
    P = [rows[0]] + list(rows) + [rows[-1]]
    res = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for j in range(steps):
            t = j / steps
            res.append(tuple(0.5 * (2 * b + (-a + c) * t + (2 * a - 5 * b + 4 * c - d) * t * t
                                    + (-a + 3 * b - 3 * c + d) * t ** 3) for a, b, c, d in zip(p0, p1, p2, p3)))
    res.append(tuple(rows[-1]))
    return res


# --------------------------------------------------------------------------- builders
def hull_px(name, mat, stations_px, n=2.5, smooth=3):
    """Loft along +X. stations_px: [(x, y_top, y_bottom, width_px[, n])] in side pixels.
    Returns the smoothed Station list (studs) so trims can be laid on its surface."""
    st = [Station(X(s[0]), Z(s[2]), Z(s[1]), s[3] * S, s[4] if len(s) > 4 else n) for s in stations_px]
    st = smooth_stations(st, smooth) if smooth else st
    secs = []
    for s in st:
        ring = superellipse(s.w, s.z_top - s.z_bot, s.n, cz=(s.z_top + s.z_bot) / 2)
        secs.append(f"({r4(s.x)}, [" + ", ".join(f"({r4(-zz)}, {r4(yy)})" for yy, zz in ring) + "])")
    out(f"{name} = {mat}(loft([{', '.join(secs)}]) | rot(0, 90, 0))")
    return st


def vloft_px(name, mat, slices_px, n=2.4, smooth=3, pivot=(X0, Y0), tilt=0.0):
    """Vertical loft for grips, tanks, pads. slices_px: [(y, x_back, x_front, width_px[, n])].

    Built around `pivot` (side px), leaned by `tilt` degrees about Y. Forma: rot(0, +t, 0)
    leans the TOP FORWARD (+X) and the bottom back."""
    rows = sorted([(s[0], s[1], s[2], s[3], s[4] if len(s) > 4 else n) for s in slices_px], key=lambda r: -r[0])
    rows = smooth_rows(rows, smooth)
    px0, py0 = pivot
    secs = []
    for y, xb, xf, w, nn in rows:
        b, f = (xb - px0) * S, (xf - px0) * S
        ring = superellipse(f - b, w * S, nn, cy=(b + f) / 2)
        secs.append(f"({r4((py0 - y) * S)}, [" + ", ".join(f"({r4(a)}, {r4(c)})" for a, c in ring) + "])")
    rot = f" | rot(0, {tilt}, 0)" if tilt else ""
    out(f"{name} = {mat}(loft([{', '.join(secs)}]){rot} | move({r4(X(px0))}, 0, {r4(Z(py0))}))")


def surface_y(st, x, z, out_by=0.0):
    """Half-width of a hull (from hull_px) at (x, z) in studs: where a trim must sit."""
    for a, b in zip(st, st[1:]):
        if a.x <= x <= b.x:
            t = (x - a.x) / ((b.x - a.x) or 1)
            zb, zt = a.z_bot + (b.z_bot - a.z_bot) * t, a.z_top + (b.z_top - a.z_top) * t
            w, n = a.w + (b.w - a.w) * t, a.n + (b.n - a.n) * t
            break
    else:
        s = st[0] if x < st[0].x else st[-1]
        zb, zt, w, n = s.z_bot, s.z_top, s.w, s.n
    h = (zt - zb) / 2
    u = min(0.97, abs(z - (zt + zb) / 2) / h) if h > 0 else 0.97
    return w / 2 * (1 - u ** n) ** (1 / n) + out_by


def strip_px(name, mat, st, path_px, thick_px, height_px, out_px=1.0, steps=5, groove=None):
    """A strip swept ON a hull's side surface (both sides), following a side-view path.

    groove=(hull_name, depth_px) makes it an INDENT instead: a channel `depth_px` deep is cut
    into that hull (cut with a swept tube), and the strip sits at the bottom of the channel, so
    you see a recessed white line with shadowed walls, not a stuck-on ribbon."""
    pts = resample(catmull_open([(X(x), Z(y)) for x, y in path_px], steps), height_px * S * 0.5)
    if groove:
        hull_name, depth = groove
        # cutter: centred 1.5 px OUTSIDE the surface and sampled coarser than the strip, so the
        # boolean never meets the shell tangentially (that gives non-manifold seams)
        cprof = superellipse((depth + 1.5) * 2 * S, (height_px + 3) * S, 2.2, k=14)
        c2 = ", ".join(f"({r4(a)}, {r4(b)})" for a, b in cprof)
        cpts = resample(catmull_open([(X(x), Z(y)) for x, y in path_px], steps), height_px * S * 0.9)
        c3 = [(x, surface_y(st, x, z, 1.5 * S), z) for x, z in cpts]
        out(f"_cut_{name} = sweep([{c2}], {fmt3(c3)}) | mirror(y)")
        GROOVES.setdefault(hull_name, []).append(f"_cut_{name}")
        prof = superellipse(depth * 1.1 * S, height_px * S, 2.4, k=10)
        p3 = [(x, surface_y(st, x, z, -depth * 0.95 * S), z) for x, z in pts]
    else:
        prof = superellipse(thick_px * S, height_px * S, 2.4, k=10)   # first axis = Y = out of the surface
        p3 = [(x, surface_y(st, x, z, out_px * S - thick_px * S * 0.3), z) for x, z in pts]
    prof2 = ", ".join(f"({r4(a)}, {r4(b)})" for a, b in prof)
    out(f"{name} = {mat}(sweep([{prof2}], {fmt3(p3)}) | mirror(y))")


GROOVES = {}


def band_px(name, mat, st, x_px, from_deg, to_deg, r_px, groove=None):
    """A trim that crosses OVER the body at one x (the top view shows the white bands wrapping
    across the top). Follows the hull's section ring from from_deg to to_deg (0 = straight up,
    90 = the +Y side). Round profile, so the sweep's frame orientation does not matter."""
    x = X(x_px)
    for a, b in zip(st, st[1:]):
        if a.x <= x <= b.x:
            t = (x - a.x) / ((b.x - a.x) or 1)
            zb, zt = a.z_bot + (b.z_bot - a.z_bot) * t, a.z_top + (b.z_top - a.z_top) * t
            w, n = a.w + (b.w - a.w) * t, a.n + (b.n - a.n) * t
            break
    zc, h = (zt + zb) / 2, (zt - zb) / 2

    def ring(deg, inset):
        th = math.radians(deg)
        c, s_ = math.sin(th), math.cos(th)            # y component, z component
        y = (w / 2 - inset) * math.copysign(abs(c) ** (2 / n), c)
        z = zc + (h - inset) * math.copysign(abs(s_) ** (2 / n), s_)
        return (x, y, z)
    k = max(8, int(abs(to_deg - from_deg) / 4))
    degs = [from_deg + (to_deg - from_deg) * i / k for i in range(k + 1)]
    circ = lambda r: ", ".join(f"({r4(r * math.cos(2 * math.pi * i / 12))}, {r4(r * math.sin(2 * math.pi * i / 12))})" for i in range(12))  # noqa: E731
    if groove:
        hull_name, depth = groove
        out(f"_cut_{name} = sweep([{circ((r_px + 1.5) * S)}], {fmt3([ring(d, 0) for d in degs])})")
        GROOVES.setdefault(hull_name, []).append(f"_cut_{name}")
        out(f"{name} = {mat}(sweep([{circ(r_px * S)}], {fmt3([ring(d, (depth + r_px * 0.2) * S) for d in degs])}))")
    else:
        out(f"{name} = {mat}(sweep([{circ(r_px * S)}], {fmt3([ring(d, -r_px * 0.4 * S) for d in degs])}))")


def carve(hull_name):
    """Cut every groove registered for this hull: re-declares the part with the channels cut."""
    for g in GROOVES.get(hull_name, []):
        out(f"{hull_name} = {hull_name} | cut({g})")


def tube_px(name, mat, path_px, w_px, h_px, closed=False, n=2.4, steps=6):
    """A rounded bar along a side-view path: frames, loops, levers. w = across (Y), h = in plane."""
    p = [(X(x), 0.0, Z(y)) for x, y in path_px]
    path = catmull_closed(p, steps) if closed else catmull_open(p, steps)
    path = resample(path, min(h_px, w_px) * S * 0.8, closed)
    prof = superellipse(w_px * S, h_px * S, n, k=16)   # sweep profile: first axis = Y (across)
    prof2 = ", ".join(f"({r4(a)}, {r4(b)})" for a, b in prof)
    out(f"{name} = {mat}(sweep([{prof2}], {fmt3(path)}, closed={'true' if closed else 'false'}))")


# --------------------------------------------------------------------------- materials
out("# Toy sci-fi blaster, generated by gen_blaster.py from blaster_turnaround.png + blaster_exploded_ref.png.")
out("# +X forward, Z up. Every body is a loft of rounded sections; no flat slabs.")
out('def body(p) = p | mat("shell_orange", color=(0.93, 0.43, 0.1), metallic=0.05, roughness=0.38) | smooth(angle=50)')
out('def frame(p) = p | mat("graphite", color=(0.25, 0.27, 0.3), metallic=0.3, roughness=0.55) | smooth(angle=50)')
out('def rubber(p) = p | mat("rubber", color=(0.16, 0.17, 0.19), roughness=0.85) | smooth(angle=50)')
out('def trim(p) = p | mat("trim_white", color=(0.92, 0.93, 0.92), roughness=0.4) | smooth(angle=50)')
out('def glow(p) = p | mat("core_glow", color=(0.1, 0.92, 1.0), emissive=(0.1, 0.92, 1.0)) | smooth(angle=50)')
out('def tankglass(p) = p | mat("tank_glass", color=(0.2, 0.85, 0.95), emissive=(0.05, 0.45, 0.5), roughness=0.15) | smooth(angle=50)')
out('def steel(p) = p | mat("steel", color=(0.62, 0.64, 0.68), metallic=0.85, roughness=0.3) | smooth(angle=50)')
out('def lens(p) = p | mat("lens", color=(0.55, 0.85, 0.9), emissive=(0.1, 0.3, 0.35), roughness=0.1) | smooth(angle=50)')
out("")

# --------------------------------------------------------------------------- 1. receiver
# (x, top y, bottom y, width): side view gives top/bottom, top view gives width (max 43 top px).
out("# 1. receiver: rear wedge rises into a long soft capsule, drops at the front to wrap the tank top")
REC = hull_px("receiver", "body", [
    (366, 198, 222, 46), (378, 176, 226, 80), (395, 150, 228, 100), (420, 126, 228, 112),
    (455, 108, 228, 120), (520, 98, 228, 126), (600, 94, 228, 128), (690, 93, 229, 128),
    (760, 95, 237, 126), (800, 97, 252, 124), (835, 100, 252, 120), (858, 103, 244, 116),
], n=2.6)

# --------------------------------------------------------------------------- 2. collar, nose, nozzle
out("# 2. collar band, tapering nose, nozzle neck and flared nozzle")
COL = hull_px("collar", "body", [(855, 101, 246, 124, 2.4), (862, 99, 248, 128, 2.4),
                                  (890, 103, 242, 126, 2.4), (898, 106, 239, 120, 2.4)], n=2.4, smooth=0)
NOSE = hull_px("nose", "body", [
    (896, 105, 238, 118), (950, 111, 233, 112), (1020, 118, 226, 102), (1090, 126, 219, 92),
    (1122, 130, 214, 86), (1134, 136, 207, 72),
], n=2.5)
out(f"neck = frame(cyl({R(36)}, {R(52)}, segs=40, axis=x, at=({r4(X(1156))}, 0, 0)))")
out(f"neck_ring = glow(torus({R(36)}, {R(5)}) | rot(0, 90, 0) | move({r4(X(1184))}, 0, 0))")
flare_prof = [(30, 0), (36, 0), (38, 8), (44, 35), (53, 62), (62, 85), (67, 100), (69, 108), (68, 116),
              (63, 119), (50, 119), (44, 112), (38, 80), (32, 30), (30, 10)]
out("flare = frame(revolve([" + ", ".join(f"({R(r)}, {R(z)})" for r, z in flare_prof) +
    f"], segs=48) | rot(0, 90, 0) | move({r4(X(1186))}, 0, 0))")
out(f"flare_ring = glow(torus({R(66)}, {R(6)}) | rot(0, 90, 0) | move({r4(X(1286))}, 0, 0))")
out(f"bore = frame(cyl({R(31)}, {R(4)}, segs=32, axis=x, at=({r4(X(1215))}, 0, 0)))")
out(f"bore_ring = glow(torus({R(44)}, {R(4)}) | rot(0, 90, 0) | move({r4(X(1270))}, 0, 0))")

# --------------------------------------------------------------------------- 3. lower frame, grip, loop, lever
out("# 3. lower frame under the receiver, grip, closed finger loop, lever")
hull_px("lower_frame", "frame", [(392, 214, 238, 70), (420, 216, 240, 76), (560, 218, 240, 78),
                                 (625, 218, 240, 78), (650, 214, 236, 72)], n=3.0)
# Grip slices: (y, back x, front x, width). The in/out front edge is the finger grooves.
GRIP = [(402, 418, 476, 50), (394, 401, 484, 58), (384, 393, 489, 62), (372, 389, 494, 64),
        (362, 389, 486, 64), (350, 390, 495, 64), (338, 392, 499, 63), (326, 398, 489, 62),
        (314, 401, 497, 61), (300, 405, 503, 60), (285, 409, 505, 60), (262, 414, 505, 62),
        (240, 419, 503, 66), (226, 421, 500, 66)]
vloft_px("grip", "rubber", GRIP, n=2.3, smooth=2)
# orange inlay: narrower front-to-back but a bit fatter, so it only shows on the grip's sides
INLAY = [(380, 404, 472, 67), (365, 400, 478, 69), (345, 401, 480, 69), (320, 405, 480, 68),
         (300, 410, 485, 67), (280, 420, 486, 66), (268, 436, 484, 64)]
vloft_px("grip_inlay", "body", INLAY, n=2.2, smooth=2)
tube_px("finger_loop", "frame", [(506, 262), (514, 292), (560, 296), (612, 294), (628, 270),
                                 (622, 240), (600, 232), (560, 232), (520, 236)], 42, 13, closed=True, steps=10)
tube_px("lever", "frame", [(550, 234), (539, 248), (542, 262), (553, 271), (562, 269)], 18, 13, n=2.2, steps=8)

# --------------------------------------------------------------------------- 4. tank
out("# 4. tank: capsule leaning 34 deg (top forward) into the receiver, ahead of the finger loop")
TILT = 32
TC = (702, 290)         # side px of the visible glass's middle; slices are measured ALONG the tank axis
T = lambda d, b, f, w, n=2.5: (TC[1] - d, TC[0] + b, TC[0] + f, w, n)  # noqa: E731  d = up the axis
tank = [T(-66, -46, 46, 70, 2.2), T(-60, -51, 51, 78), T(-20, -52, 52, 80), T(40, -52, 52, 80),
        T(80, -50, 50, 78), T(106, -40, 40, 66, 2.2)]
vloft_px("tank", "tankglass", tank, smooth=2, pivot=TC, tilt=TILT)
cap = [T(-112, -52, 54, 80, 3.0), T(-107, -60, 60, 90, 3.2), T(-80, -63, 61, 92, 3.2), T(-64, -60, 58, 88, 3.0)]
vloft_px("tank_cap", "frame", cap, smooth=0, pivot=TC, tilt=TILT)
holder = [T(-70, -64, -36, 76, 2.6), T(-20, -64, -38, 78, 2.6), T(40, -62, -38, 78, 2.6), T(90, -58, -36, 76, 2.6)]
vloft_px("tank_holder", "frame", holder, smooth=0, pivot=TC, tilt=TILT)
a = math.radians(TILT)
cx, cz = X(TC[0]), Z(TC[1])


def along(d_px, side_px=0.0):
    """Point on the tank axis d_px from the middle (+ = up toward the body), pushed side_px in Y."""
    return (cx + math.sin(a) * d_px * S, side_px * S, cz + math.cos(a) * d_px * S)


wins = [along(-88, s) for s in (47, -47)] + [along(-88, 0)]
out(f"_win = glow(sphere({R(10)}, segs=12) | scale(1.6, 0.5, 0.7) | rot(0, {TILT}, 0))")
out(f"cap_windows = inst(_win, at={fmt3(wins)}, name=\"cap_window\")  # material goes on the prototype")
p = along(62)
out(f"tank_collar = frame(torus({R(54)}, {R(7)}) | scale(1, 0.9, 1) | rot(0, {TILT}, 0) | move({r4(p[0])}, 0, {r4(p[2])}))")

# --------------------------------------------------------------------------- 5. shoulder rest
out("# 5. shoulder rest: rounded skeleton frame on the bore axis, neck into the receiver, rubber pad")
tube_px("stock_frame", "frame", [(136, 154), (220, 155), (290, 156), (300, 186), (250, 240),
                                 (180, 276), (138, 298), (132, 226)], 42, 28, closed=True, n=2.6, steps=8)
# neck from the stock top into the receiver's back face: it stays BELOW the receiver's sloped
# top line (receiver top is py 198 at x 366, 176 at 378) so it plugs in instead of poking through
hull_px("stock_gusset", "frame", [(282, 150, 246, 40), (320, 156, 238, 42), (350, 172, 230, 44),
                                  (372, 192, 224, 44), (384, 196, 222, 42)], n=2.6)
hull_px("butt_pad", "rubber", [(74, 152, 306, 56, 3.0), (79, 137, 318, 66, 3.0), (100, 132, 322, 70, 3.0),
                                (118, 134, 320, 68, 3.0), (126, 140, 312, 58, 3.0)], n=3.0, smooth=2)

# --------------------------------------------------------------------------- 6. sight
out("# 6. sight: low mount on the receiver top, stepped body, lens")
hull_px("sight_mount", "frame", [(560, 84, 98, 40, 4), (566, 82, 98, 46, 4), (628, 82, 97, 46, 4), (634, 84, 96, 40, 4)], smooth=0)
# scope: hollow revolved tube (eyepiece, body, flared objective bell), glass at both ends, a reticle
# dot behind the front glass, held by two rings on posts. A box with a lens face reads as a "blue square".
SC_X, SC_Z = 572, 62
scope_prof = [(14, 0), (17, 0), (17, 10), (15, 14), (15, 60), (21, 68), (21, 78), (18, 78), (18, 70), (12, 63), (12, 8), (14, 4)]
out("scope = frame(revolve([" + ", ".join(f"({R(r)}, {R(z)})" for r, z in scope_prof) +
    f"], segs=40) | rot(0, 90, 0) | move({r4(X(SC_X))}, 0, {r4(Z(SC_Z))}))")
out(f"scope_glass_front = lens(cyl({R(18)}, {R(1.5)}, segs=40, axis=x, at=({r4(X(SC_X + 73))}, 0, {r4(Z(SC_Z))})))")
out(f"scope_glass_rear = lens(cyl({R(12.5)}, {R(1.5)}, segs=32, axis=x, at=({r4(X(SC_X + 7))}, 0, {r4(Z(SC_Z))})))")
out(f"scope_reticle = glow(sphere({R(2.5)}, segs=12) | move({r4(X(SC_X + 70))}, 0, {r4(Z(SC_Z))}))")
out(f"scope_bell_ring = glow(torus({R(20)}, {R(1.6)}) | rot(0, 90, 0) | move({r4(X(SC_X + 78))}, 0, {r4(Z(SC_Z))}))")
for i, x in enumerate((588, 630)):
    out(f"scope_ring_{i} = steel(torus({R(16.5)}, {R(3.5)}) | rot(0, 90, 0) | move({r4(X(x))}, 0, {r4(Z(SC_Z))}))")
    out(f"scope_post_{i} = frame(box({R(10)}, {R(18)}, {R(12)}) | bevel(sharp, {R(2)}) | move({r4(X(x))}, 0, {r4(Z(82))}))")

# --------------------------------------------------------------------------- 7. trims on the surfaces
out("# 7. trims and glow lines swept on the curved surfaces (both sides)")
strip_px("trim_upper", "trim", REC, [(451, 113), (458, 120), (466, 132), (486, 160), (520, 180), (600, 186), (700, 186),
                                     (770, 174), (812, 148), (836, 110), (840, 100)], 6, 13, groove=("receiver", 4))
strip_px("trim_lower", "trim", REC, [(600, 230), (650, 216), (700, 208), (780, 206), (830, 214), (856, 236)], 5, 11, groove=("receiver", 4))
strip_px("glow_line", "glow", REC, [(372, 194), (420, 192), (470, 192), (500, 194)], 4, 8)
strip_px("collar_glow", "glow", COL, [(897, 104), (895, 110), (884, 150), (870, 186), (858, 206)], 4, 8)
for i, (x1, y1, x2, y2) in enumerate([(945, 146, 902, 205), (983, 146, 940, 207), (1021, 146, 978, 207)]):
    # vents are recessed slots with the glow at the bottom (cut into the nose)
    strip_px(f"vent_glow_{i}", "glow", NOSE, [(x1, y1), ((x1 + x2) / 2, (y1 + y2) / 2), (x2, y2)], 5, 16, steps=3, groove=("nose", 5))

band_px("trim_band_rear", "trim", REC, 449, -62, 62, 6, groove=("receiver", 4))
band_px("trim_band_front", "trim", REC, 840, -66, 66, 6, groove=("receiver", 4))
band_px("collar_band", "glow", COL, 896, -70, 70, 4)
carve("receiver")
carve("nose")

# --------------------------------------------------------------------------- 8. screws
out("# 8. screws at the joints, sitting on the surface")
out(f"_screw = steel(cyl({R(6)}, {R(3)}, segs=14, axis=y))")
screws = []
for x, y, st in [(502, 160, REC), (755, 158, REC), (870, 118, COL), (851, 201, COL), (840, 236, REC), (386, 204, REC)]:
    yy = surface_y(st, X(x), Z(y), 1.0 * S)
    screws += [(X(x), yy, Z(y)), (X(x), -yy, Z(y))]
for x, y in [(340, 198), (366, 210)]:          # on the stock neck (stock_gusset)
    screws += [(X(x), 22 * S, Z(y)), (X(x), -22 * S, Z(y))]
out(f"screws = inst(_screw, at={fmt3(screws)}, name=\"screw\")")

# --------------------------------------------------------------------------- 9. extra detail (beyond the reference)
# A low-poly game model reads as "cheap" when big smooth surfaces have nothing on them. These parts
# are not in the reference; each one is something a real moulded toy blaster could have, so the
# model reads as more designed, not noisier. Keep them on the big empty areas only.
out("# 9. extra detail: accessory rail, side hatches + charge meter, gauge, feed hose, neck fins, sight post, sling loop")
# accessory rail ahead of the sight: a base plus a row of ridges
hull_px("rail_base", "frame", [(648, 86, 97, 62, 4), (652, 84, 97, 68, 4), (816, 84, 98, 68, 4), (820, 86, 98, 62, 4)], smooth=0)
out(f"_ridge = frame(box({R(7)}, {R(74)}, {R(6)}) | bevel(sharp, {R(1.5)}))")
out(f"rail_ridges = inst(_ridge, at={fmt3([(X(x), 0.0, Z(81)) for x in range(660, 812, 16)])}, name=\"rail_ridge\")")
# side access hatch (both sides) with corner screws and a 5-pip charge meter
HX, HZ = 692, 146
hy = surface_y(REC, X(HX), Z(HZ), 0.0)
out(f"_hatch = frame(box({R(92)}, {R(5)}, {R(40)}) | bevel(sharp, {R(2)}))")
out(f"hatches = inst(_hatch, at={fmt3([(X(HX), hy, Z(HZ)), (X(HX), -hy, Z(HZ))])}, name=\"hatch\")")
hs = []
for dx, dz in [(-38, -13), (38, -13), (-38, 13), (38, 13)]:
    hs += [(X(HX + dx), hy + R(3), Z(HZ + dz)), (X(HX + dx), -hy - R(3), Z(HZ + dz))]
out(f"hatch_screws = inst(_screw, at={fmt3(hs)}, name=\"hatch_screw\")")
out(f"_pip = glow(box({R(9)}, {R(3)}, {R(12)}) | bevel(sharp, {R(1)}))")
pips = []
for i in range(5):
    pips += [(X(HX - 24 + i * 12), hy + R(3), Z(HZ)), (X(HX - 24 + i * 12), -hy - R(3), Z(HZ))]
out(f"charge_pips = inst(_pip, at={fmt3(pips)}, name=\"charge_pip\")")
# pressure gauge on the -Y side (the side the camera sees), ahead of the hatch
GX, GZ = 800, 196
gy = surface_y(REC, X(GX), Z(GZ), 0.0)
out(f"gauge_body = steel(cyl({R(24)}, {R(8)}, segs=32, axis=y, at=({r4(X(GX))}, {r4(-gy - R(3))}, {r4(Z(GZ))})))")
out(f"gauge_face = lens(cyl({R(20)}, {R(2)}, segs=32, axis=y, at=({r4(X(GX))}, {r4(-gy - R(7.5))}, {r4(Z(GZ))})))")
out(f"gauge_needle = trim(box({R(26)}, {R(1.5)}, {R(3)}) | rot(0, -35, 0) | move({r4(X(GX + 3))}, {r4(-gy - R(9))}, {r4(Z(GZ - 2))}))")
# feed hose: tank cap -> lower frame, on the -Y side, with a fitting at each end
hose_px = [(652, 372, 50), (628, 352, 58), (615, 318, 58), (622, 282, 52), (640, 252, 44)]
hp = [(X(x), -y_ * S, Z(z)) for x, z, y_ in hose_px]
hpath = resample(catmull_open(hp, 8), R(5))
hprof = ", ".join(f"({r4(u)}, {r4(v)})" for u, v in superellipse(R(12), R(12), 2.0, k=14))
out(f"feed_hose = rubber(sweep([{hprof}], {fmt3(hpath)}, closed=false))")
out(f"_fitting = steel(sphere({R(9)}, segs=16) | scale(1, 0.8, 1))")
out(f"hose_fittings = inst(_fitting, at={fmt3([hp[0], hp[-1]])}, name=\"hose_fitting\")")
# cooling fins on the nozzle neck
for i, x in enumerate((1146, 1160, 1174)):
    out(f"neck_fin_{i} = frame(torus({R(38)}, {R(3.5)}) | rot(0, 90, 0) | move({r4(X(x))}, 0, 0))")
# front sight post on the collar, sling loop under the shoulder rest
out(f"sight_post = frame(box({R(10)}, {R(10)}, {R(20)}) | bevel(sharp, {R(2)}) | move({r4(X(876))}, 0, {r4(Z(92))}))")
out(f"sling_loop = steel(torus({R(12)}, {R(3)}) | rot(90, 0, 0) | move({r4(X(158))}, 0, {r4(Z(306))}))")

print("\n".join(lines))
