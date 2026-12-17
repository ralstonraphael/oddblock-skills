"""Rounded 3D shape helpers for Forma generators.

Why this exists: an `extrude2d` side profile is a cookie cutter. Even with rim bevels its
cross-section is a slab with rounded edges, so the part looks flat from every angle except the
side. Real moulded toys and props are round in EVERY section. These helpers build parts as
lofts of superellipse sections, with each section's height taken from the SIDE view and its
width from the TOP view, so the part matches both pictures and is round everywhere.

    from shapes import Station, hull, loop_tube, fmt3
    body = hull("body", "shell", [Station(x, z_bot, z_top, width), ...])

Conventions (same as gen_*.py): +X forward, Z up, Y across. Units are studs.
"""
import math

SECTION_PTS = 28        # points per section ring (more = rounder, more triangles)


def superellipse(w, h, n=2.6, k=SECTION_PTS, cy=0.0, cz=0.0, flat_bottom=0.0):
    """Ring of points (y, z) for a rounded section `w` wide and `h` tall.

    n = 2 is an ellipse, 2.5-3 a soft rounded box (moulded plastic), 4+ nearly square.
    flat_bottom (0..1) squashes the lower half toward a flatter base.
    """
    pts = []
    for i in range(k):
        t = 2 * math.pi * i / k
        c, s = math.cos(t), math.sin(t)
        y = w / 2 * math.copysign(abs(c) ** (2 / n), c)
        z = h / 2 * math.copysign(abs(s) ** (2 / n), s)
        if s < 0 and flat_bottom:
            z *= 1 - flat_bottom * (1 - abs(c))
        pts.append((cy + y, cz + z))
    return pts


class Station:
    """One section of a hull: at position `x` along the axis, spanning z_bot..z_top, `w` wide."""

    def __init__(self, x, z_bot, z_top, w, n=2.6, cy=0.0):
        self.x, self.z_bot, self.z_top, self.w, self.n, self.cy = x, z_bot, z_top, w, n, cy


def smooth_stations(stations, steps=3):
    """Catmull-Rom between stations so the hull's outline is a curve, not a polyline."""
    if len(stations) < 3:
        return stations
    out = []
    keys = ["x", "z_bot", "z_top", "w", "n", "cy"]
    P = [[getattr(s, k) for k in keys] for s in stations]
    P = [P[0]] + P + [P[-1]]
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for j in range(steps):
            t = j / steps
            v = [0.5 * (2 * b + (-a + c) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (-a + 3 * b - 3 * c + d) * t ** 3)
                 for a, b, c, d in zip(p0, p1, p2, p3)]
            out.append(Station(*v))
    out.append(stations[-1])
    return out


def _r(v):
    return round(v, 4)


def hull(stations, smooth=3, axis="x", end_round=0.0):
    """Forma expression: a loft through the stations along +X (default) or along a tilted axis.

    The loft is built along Forma's Z and rotated so Z -> +X. Each station's section is centred
    at its own (cy, (z_bot+z_top)/2), so the hull can rise and fall like the side picture.
    end_round > 0 adds extra shrinking stations at both ends so the caps are domes, not cuts.
    """
    st = smooth_stations(stations, smooth) if smooth else list(stations)
    if end_round:
        a, b = st[0], st[-1]
        cap0 = [Station(a.x - end_round * f, a.z_bot + (a.z_top - a.z_bot) * (1 - g) / 2,
                        a.z_top - (a.z_top - a.z_bot) * (1 - g) / 2, a.w * g, a.n, a.cy)
                for f, g in ((1.0, 0.45), (0.7, 0.75), (0.35, 0.93))]
        cap1 = [Station(b.x + end_round * f, b.z_bot + (b.z_top - b.z_bot) * (1 - g) / 2,
                        b.z_top - (b.z_top - b.z_bot) * (1 - g) / 2, b.w * g, b.n, b.cy)
                for f, g in ((0.35, 0.93), (0.7, 0.75), (1.0, 0.45))]
        st = cap0 + st + cap1
    secs = []
    for s in st:
        ring = superellipse(s.w, s.z_top - s.z_bot, s.n, cy=s.cy, cz=(s.z_top + s.z_bot) / 2)
        # loft section coords are (x, y) at height z. We loft along z = station x, with
        # section x = -height(z) and section y = width(y); rot(0, 90, 0) turns z->+x, x->-z.
        secs.append(f"({_r(s.x)}, [" + ", ".join(f"({_r(-zz)}, {_r(yy)})" for yy, zz in ring) + "])")
    return "loft([" + ", ".join(secs) + "]) | rot(0, 90, 0)"


def catmull_closed(pts, steps=6):
    """Smooth closed curve through 3D points (no duplicate end point: Forma rejects those)."""
    n = len(pts)
    out = []
    for i in range(n):
        p0, p1, p2, p3 = pts[i - 1], pts[i], pts[(i + 1) % n], pts[(i + 2) % n]
        for j in range(steps):
            t = j / steps
            out.append(tuple(0.5 * (2 * b + (-a + c) * t + (2 * a - 5 * b + 4 * c - d) * t * t
                                     + (-a + 3 * b - 3 * c + d) * t ** 3) for a, b, c, d in zip(p0, p1, p2, p3)))
    return out


def catmull_open(pts, steps=6):
    P = [pts[0]] + list(pts) + [pts[-1]]
    out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for j in range(steps):
            t = j / steps
            out.append(tuple(0.5 * (2 * b + (-a + c) * t + (2 * a - 5 * b + 4 * c - d) * t * t
                                     + (-a + 3 * b - 3 * c + d) * t ** 3) for a, b, c, d in zip(p0, p1, p2, p3)))
    out.append(tuple(pts[-1]))
    return out


def fmt3(pts):
    return "[" + ", ".join(f"({_r(a)}, {_r(b)}, {_r(c)})" for a, b, c in pts) + "]"


def loop_tube(path_xz, w, h, n=2.4, closed=True, steps=6, k=16):
    """A rounded bar that follows a path in the side plane (y = 0): frames, loops, guards.

    path_xz: [(x, z), ...] control points. The bar's section is a superellipse w across
    (Y) by h in the plane, so loops and frames are round, not plates with holes.
    """
    pts3 = [(x, 0.0, z) for x, z in path_xz]
    path = catmull_closed(pts3, steps) if closed else catmull_open(pts3, steps)
    prof = superellipse(h, w, n, k=k)
    prof2 = ", ".join(f"({_r(a)}, {_r(b)})" for a, b in prof)
    return f"sweep([{prof2}], {fmt3(path)}, closed={'true' if closed else 'false'})"


def resample(pts, step, closed=False):
    """Even spacing along a path. Sweeps fail ('segment too short for the miter joints') when a
    smoothed path bunches points in a tight turn; equal steps fix that."""
    P = list(pts) + ([pts[0]] if closed else [])
    seg = [math.dist(a, b) for a, b in zip(P, P[1:])]
    total = sum(seg)
    n = max(3, int(round(total / step)))
    res, i, acc = [], 0, 0.0
    for k in range(n if closed else n + 1):
        d = total * k / n
        while i < len(seg) - 1 and acc + seg[i] < d:
            acc += seg[i]
            i += 1
        t = (d - acc) / (seg[i] or 1)
        a, b = P[i], P[i + 1]
        res.append(tuple(a[j] + (b[j] - a[j]) * min(1.0, t) for j in range(len(a))))
    return res
