"""Creature parts and paints on top of core.py: smooth paths, horns, curved sheets, insect legs, armour, cracks."""
from core import *
from paint import *
import core

KNIFE = [(0, 1.25), (-.80, .30), (-.62, -.75), (0, -1.0), (.62, -.75), (.80, .30)]
EDGE = [(0, 1.0), (-.55, .25), (-.9, -.55), (0, -1.0), (.9, -.55), (.55, .25)]          # one cutting side at v+
ANGRY = [(-1, -.62), (-.40, -.98), (.45, -.62), (1, .30), (.72, .72), (-.20, .40), (-.95, -.05)]
DOT = [(-1, -.4), (-.4, -1), (.5, -.9), (1, 0), (.5, .8), (-.4, .7)]
HEXA = [(-1, -.5), (0, -1.1), (1, -.5), (1, .5), (0, 1.1), (-1, .5)]
UP, FWD = V((0, 0, 1)), V((0, -1, 0))
unit = lambda *p: V(p[0] if len(p) == 1 else p).normalized()
flip = lambda p, s: V((p[0] * s, p[1], p[2]))


def cr(P, n):
    """Catmull-Rom through P, n points."""
    P = [V(p) for p in P]; P = [P[0] * 2 - P[1]] + P + [P[-1] * 2 - P[-2]]; m = len(P) - 3; out = []
    for i in range(n):
        s = i / (n - 1) * m; k = min(int(s), m - 1); t = s - k; a, b, c, d = P[k:k + 4]
        out.append(.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return out


def ip(v, n):
    """Resample a list of numbers or tuples to n entries."""
    a = np.array(v, float); x = np.linspace(0, len(a) - 1, n); i = np.minimum(x.astype(int), len(a) - 2); f = (x - i)
    r = a[i] * (1 - f)[(...,) + (None,) * (a.ndim - 1)] + a[i + 1] * f[(...,) + (None,) * (a.ndim - 1)]
    return [tuple(q) if a.ndim > 1 else float(q) for q in r]


def tangents(P): return [(P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized() for i in range(len(P))]


def framed(P, radii, prof, ups):
    """Rings with an explicit upper side per ring: u = tangent x up, v = up."""
    P = [V(p) for p in P]; out = []
    ups = ups if isinstance(ups, list) else [ups] * len(P)
    for p, t, r, up in zip(P, tangents(P), radii, ups):
        x = t.cross(V(up)).normalized(); z = x.cross(t)
        r = (r, r, r) if isinstance(r, (int, float)) else (r[0], r[1], r[1]) if len(r) == 2 else r
        out.append([p + x * (u * r[0]) + z * (v * (r[1] if v > 0 else r[2])) for u, v in prof])
    return out


def sheet(G, mat, thick=.08, inside=None, rim=None, w=None, out=None, **kw):
    """Curved panel from a grid of points (rows x columns) with real thickness: wings, hoods, shell halves. `out` points to the `mat` side."""
    G = [[V(p) for p in r] for r in G]; n, m = len(G), len(G[0])
    if out is not None and sum((G[n // 2][k + 1] - G[n // 2][k]).cross(G[n // 2 + 1][k] - G[n // 2][k]).dot(V(out)) for k in range(m - 1)) < 0: G = [r[::-1] for r in G]
    th = thick if isinstance(thick, (list, tuple)) else [thick] * n
    N = []
    for i in range(n):
        r = []
        for k in range(m):
            d = (G[i][min(k + 1, m - 1)] - G[i][max(k - 1, 0)]).cross(G[min(i + 1, n - 1)][k] - G[max(i - 1, 0)][k])
            r.append(d.normalized() if d.length > 1e-9 else r[-1] if r else V((0, 0, 1)))
        N.append(r)
    A = [verts([p + q * th[i] / 2 for p, q in zip(G[i], N[i])], w) for i in range(n)]
    B = [verts([p - q * th[i] / 2 for p, q in zip(G[i], N[i])], w) for i in range(n)]
    X, Y = [], [[0] * m]
    for i in range(n):
        s = [0]
        for k in range(1, m): s.append(s[-1] + (G[i][k] - G[i][k - 1]).length)
        X.append([q - s[-1] / 2 for q in s])
        if i: Y.append([Y[-1][k] + (G[i][k] - G[i - 1][k]).length for k in range(m)])
    ca = chart(mat, **kw); cb = chart(inside, **kw) if inside else ca; rc = chart(rim or mat, **kw)
    at = lambda i, k: (2 * k / (m - 1) - 1, i / (n - 1))
    for i in range(n - 1):
        for k in range(m - 1):
            c = [(i, k), (i, k + 1), (i + 1, k + 1), (i + 1, k)]
            for S, ch in ((A, ca), (B, cb)): face([S[p][q] for p, q in c], ch, [(X[p][q], Y[p][q]) for p, q in c], [at(*z) for z in c])
    loop = [(0, k) for k in range(m)] + [(i, m - 1) for i in range(1, n)] + [(n - 1, k) for k in range(m - 2, -1, -1)] + [(i, 0) for i in range(n - 2, 0, -1)]
    s = 0
    for a, b in zip(loop, loop[1:] + loop[:1]):
        l = (G[a[0]][a[1]] - G[b[0]][b[1]]).length; ta, tb = a[0] / (n - 1), b[0] / (n - 1); h = max(th[a[0]], .06)
        face([A[a[0]][a[1]], A[b[0]][b[1]], B[b[0]][b[1]], B[a[0]][a[1]]], rc, [(s, 0), (s + l, 0), (s + l, h), (s, h)], [(1, ta), (1, tb), (1, tb), (1, ta)]); s += l


def horn(P, r, mat, n=7, k=None, axis=None, pw=.8, flat=1., **kw):
    """Smooth tapering horn through P with base radius r."""
    k = k or len(P) + 1; Q = cr(P, k + 1); d = Q[-1] - Q[0]
    ax = V(axis) if axis is not None else (V((1, 0, 0)) if abs(d.normalized().x) < .8 else V((0, 1, 0)))
    rr = [r * (1 - i / k) ** pw for i in range(k)]
    return spike(Q, [(a, a * flat) for a in rr], mat, axis=ax, n=n, **kw)


def edged(P, widths, thick, normal, mat, n=9, back=.55, **kw):
    """Scythe or sickle: single cutting side towards normal x tangent. a = 0 on the back, 1 at the edge."""
    Q = cr(P, n + 1); W = ip(widths, n + 1); T = ip(thick, n + 1)
    R = tube(Q, [(max(t, .012), max(w, .012), max(w * back, .012)) for t, w in zip(T, W)], EDGE, normal)
    return shell(R[:-1], mat, seam=0, tip=Q[-1], **kw)


def seg(a, b, out, r, mat, k=(.75, 1, .92, .7), over=(0, 0), caps='joint', **kw):
    """One armoured limb segment with its ridge on the outer side."""
    a, b = V(a), V(b); d = b - a
    R = framed([a + d * t for t in (-over[0], .18, .62, 1 + over[1])], [r * q for q in k], KNIFE, V(out))
    shell(R, mat, (caps, caps), seam=3, **kw)


def legs(BONES, L, parent='body'):
    """leg/shin bones per side for a list of (hip, knee, foot), plus the IK rows."""
    ik = []
    for i, (h, k, e) in enumerate(L):
        for s, S in ((1, 'L'), (-1, 'R')):
            f = lambda p: tuple(flip(p, s))
            BONES[f'leg{i + 1}_{S}'] = (f(h), f(k), parent); BONES[f'shin{i + 1}_{S}'] = (f(k), f(e), f'leg{i + 1}_{S}')
            o = V((k[0] - h[0], k[1] - h[1], 0)).normalized()
            ik.append((f'shin{i + 1}_{S}', f'ik_leg{i + 1}_{S}', 2, (s * (k[0] + o.x * .8), k[1] + o.y * .8, k[2] + 3.5)))
    return ik


def leg(i, h, k, e, r=.42, rs=.34, thorns=(.30, .55, .78), th=.6, foot='blade', knee=1., bend=.4, ank=.56, mats=('leg', 'joint', 'thorn')):
    """Insect leg: thigh, knee thorn, shin with a slight outward bend, ankle, scythe foot."""
    leg_, joint, thorn = mats
    h, k, e = V(h), V(k), V(e); L, Sh = f'leg{i}_L', f'shin{i}_L'
    begin(f'Leg{i}_L', L)
    out = V((k.x - h.x, k.y - h.y, 0)).normalized(); sd = UP.cross(out)
    u = (k - h).normalized(); of = (UP - u * UP.dot(u)).normalized()
    shell(tube([h - out * r * .8, h + out * r * .25, h + out * r + UP * r * .5], [r * .76, r, r * .78], KNIFE, sd), joint, seam=3)
    seg(h + u * r * .3, k - u * .05, of, r, leg_, (.62, 1, .92, .66), caps=joint)
    for t in thorns[::2] + thorns[1::2] if th else ():
        o = h.lerp(k, t) + of * r * .95
        spike([o - of * .12, o + of * th * .5 + u * th * .25, o + of * th * .85 + u * th * .85], [r * .28, r * .18], thorn, n=5)
    skin(Sh)
    an = k.lerp(e, ank) + out * bend; d = (an - k).normalized(); o1 = (out + UP * .55).normalized()
    shell(tube([k - of * r * .46 - u * .04, k + of * r * .14, k + of * r * .5], [r * .62, r * .72, r * .44], oval(6), sd), joint, seam=3)
    if knee: spike([k + u * .05, k + of * .50 * knee + out * .30 * knee, k + of * .85 * knee + out * .85 * knee], [r * .62, r * .36], thorn, n=6)
    seg(k + d * .02, an, o1, rs, leg_, (.72, 1, .85, .60), over=(.03, .03), caps=joint)
    if th:
        for t in (.30, .62):
            o = k.lerp(an, t) + o1 * rs * .9
            spike([o - o1 * .10, o + o1 * th * .45 + d * th * .2, o + o1 * th * .7 + d * th * .75], [rs * .28, rs * .18], thorn, n=5)
    shell(tube([an - d * .10, an + d * .08], [rs * .6, rs * .6], oval(6), sd), joint, seam=3)
    b = e - an; R = [an - b * .03, an + b * .18 + out * .05, an + b * .55 + out * .09, an + b * .82 + out * .06]
    spike(R + [e], [(rs * .38, rs * .58), (rs * .44, rs * .8), (rs * .30, rs * .56), (rs * .16, rs * .30)], foot, axis=sd, n=6)
    mirror(end())


# ---------------------------------------------------------------- paint

def plated(ramp, base=3.2, dt=.8, line=1.6, inset=(.62, .76), glow=None, gl=.7):
    """Bevelled armour plate: dark inset line, bright rims; optional glowing inset."""
    def f(q):
        d = np.maximum(np.abs(q['a']), np.abs(q['t'])); ring = (d > inset[0]) & (d < inset[1])
        v = base + q['shade'] * .8 + 1.4 * np.maximum(q['edge'], 0) + dt * q['t'] + .4 * speck(q, q['c'], 3, 3)
        out = step(ramp, v - line * ring, q, .13)
        return (pick(ring, step(glow, 4.0, q, .5), out), np.where(ring, gl, 0)) if glow else out
    return f


def horned(ramp, lo=1.4, hi=4.8, ring=6, tip=None, cut=.72, em=.8, shade=.7, base=3.4):
    """Horn: dark growth rings at the root, bright towards the point, optional glowing tip."""
    def f(q):
        t = q['t']; v = lo + (hi - lo) * np.clip(t * 1.1, 0, 1) ** 1.1 + shade * q['shade'] + .8 * np.maximum(q['edge'], 0) - (.9 * ((q['py'] % ring == 0) & (t < .62)) if ring else 0)
        out = step(ramp, v, q, .17)
        if not tip: return out
        g = t > cut + .05 * np.sin(q['px'] * 2.1)
        return pick(g, step(tip, base + 3.2 * (t - cut) / (1 - cut), q, .3), out), np.where(g, em, 0)
    return f


def limb(ramp, base=2.6, bands=(.16, .84), glow=None, at=.895, gw=.022, em=.8):
    """Leg segment: bright ridge (a = 0), dark underside, dark bands, optional glowing ring."""
    def f(q):
        t, a = q['t'], np.abs(q['a'])
        v = base + .9 * q['shade'] + 1.7 * (a < .10) + .8 * ((a > .10) & (a < .33)) - .9 * (a > .7) + .5 * speck(q, q['c'], 3, 4, .86, .14)
        b = np.zeros(len(t), bool)
        for k in bands: b |= np.abs(t - k) < .03
        out = step(ramp, v - 1.6 * b, q, .13)
        if not glow: return out
        g = (np.abs(t - at) < gw) & (a > .06)
        return pick(g, step(glow, 4.2, q, .4), out), np.where(g, em, 0)
    return f


def lit(ramp, base=4., dt=0, em=1., da=0):
    return lambda q: (step(ramp, base + dt * q['t'] + da * np.abs(q['a']) + .8 * np.maximum(q['edge'], 0), q, .4), em + 0 * q['t'])


def dots(ramp):
    def f(q):
        r = np.hypot(q['a'], q['t']); return step(ramp, 6.4 - 3.4 * r - .8 * q['t'], q, .3), 1 - .5 * (r > .85)
    return f


def cracks(q, scale=1.1, width=.06, seed=0):
    """Thin branching lines from the borders of a jittered cell pattern in 3D."""
    P = q['pos'] * scale; c = np.floor(P).astype(int); d1 = np.full(len(P), 9.); d2 = d1.copy()
    for i in (-1, 0, 1):
        for j in (-1, 0, 1):
            for k in (-1, 0, 1):
                n = c + (i, j, k); s = n[:, 0] * 73 + n[:, 2] * 19 + seed
                o = np.stack([h2(s, n[:, 1] * 7 + 3, e) for e in (1, 2, 3)], -1); d = np.linalg.norm(n + o - P, axis=1)
                d2 = np.where(d < d1, d1, np.minimum(d2, d)); d1 = np.minimum(d1, d)
    return (d2 - d1) < width


def crystal(o, d, L, r, mat, n=6, waist=.72, **kw):
    """Prism that widens slightly, then closes to an off-centre point."""
    o, d = V(o), V(d).normalized(); ax = d.orthogonal().normalized(); s = d.cross(ax)
    return shell(tube([o, o + d * L * .35, o + d * L * waist], [r * .78, r, r * .86], oval(n, .3), ax), mat, tip=o + d * L + ax * r * .3 + s * r * .15, **kw)
