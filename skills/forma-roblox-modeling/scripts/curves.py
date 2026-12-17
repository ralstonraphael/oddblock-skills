"""Curve helpers for Forma generators: turn a rough outline into a smooth, rounded one.

Long straight edges are what make a model look cheap. Draw the outline with a few control
points, then let these helpers round every corner and bend the long runs:

    from curves import outline, fmt
    stock = outline([(0, 0), (1.2, 0.1, "bulge", 0.08), (1.4, -0.5), (0, -0.4)], r=0.08)
    print(f"stock = extrude2d({fmt(stock)}, -0.15, 0.15)")

A point is (x, y) or (x, y, "bulge", amount): the edge that ENDS at that point bows outward by
`amount` (negative = inward), sampled as a smooth arc. Every corner then gets a fillet of
radius r (clamped to fit), so nothing in the outline is a hard 90 degree step.
"""
import math


def _bow(a, b, amount, n):
    """Points along a->b bent sideways by `amount` at the middle (quadratic bezier)."""
    mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
    dx, dy = b[0] - a[0], b[1] - a[1]
    L = math.hypot(dx, dy) or 1.0
    # outward normal for a counter-clockwise outline is (dy, -dx)
    cx, cy = mx + dy / L * amount * 2, my - dx / L * amount * 2
    pts = []
    for i in range(1, n):
        t = i / n
        pts.append(((1 - t) ** 2 * a[0] + 2 * (1 - t) * t * cx + t * t * b[0],
                    (1 - t) ** 2 * a[1] + 2 * (1 - t) * t * cy + t * t * b[1]))
    return pts


def _ccw(pts):
    area = sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1] for i in range(len(pts)))
    return pts if area > 0 else pts[::-1]


def bend(points, n=8):
    """Expand ("bulge", amount) edges into curves. Returns plain (x, y) points."""
    plain = [(p[0], p[1]) for p in points]
    flip = sum(plain[i][0] * plain[(i + 1) % len(plain)][1] - plain[(i + 1) % len(plain)][0] * plain[i][1]
               for i in range(len(plain))) < 0
    out = []
    for i, p in enumerate(points):
        prev = plain[i - 1]
        if len(p) >= 4 and p[2] == "bulge" and p[3]:
            out.extend(_bow(prev, (p[0], p[1]), -p[3] if flip else p[3], n))
        out.append((p[0], p[1]))
    return out


def fillet(pts, r, n=4):
    """Round every corner with radius r (clamped to a third of the shorter neighbouring edge)."""
    out = []
    k = len(pts)
    for i in range(k):
        p0, p1, p2 = pts[i - 1], pts[i], pts[(i + 1) % k]
        v1 = (p0[0] - p1[0], p0[1] - p1[1]); v2 = (p2[0] - p1[0], p2[1] - p1[1])
        l1, l2 = math.hypot(*v1), math.hypot(*v2)
        if l1 < 1e-9 or l2 < 1e-9:
            continue
        cosang = max(-1.0, min(1.0, (v1[0] * v2[0] + v1[1] * v2[1]) / (l1 * l2)))
        ang = math.acos(cosang)
        if ang > math.radians(170):        # nearly straight: already smooth
            out.append(p1); continue
        d = min(r / math.tan(ang / 2), l1 / 3, l2 / 3)
        a = (p1[0] + v1[0] / l1 * d, p1[1] + v1[1] / l1 * d)
        b = (p1[0] + v2[0] / l2 * d, p1[1] + v2[1] / l2 * d)
        for j in range(n + 1):            # quadratic through the corner = smooth round
            t = j / n
            out.append(((1 - t) ** 2 * a[0] + 2 * (1 - t) * t * p1[0] + t * t * b[0],
                        (1 - t) ** 2 * a[1] + 2 * (1 - t) * t * p1[1] + t * t * b[1]))
    return out


def outline(points, r=0.05, n_bulge=8, n_round=4):
    """Bulge the marked edges, then fillet every corner. Counter-clockwise result."""
    return _ccw(fillet(bend(points, n_bulge), r, n_round))


def fmt(pts, nd=3):
    """Format points for a .forma file."""
    return "[" + ", ".join(f"({round(x, nd)}, {round(y, nd)})" for x, y in pts) + "]"
