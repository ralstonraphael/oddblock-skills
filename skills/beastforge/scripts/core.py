"""Beastforge core: closed shells, skin weights, one pixel atlas and the rig.

Axes: -Y is forward, +X is the creature's left, +Z is up, 1 unit = 1 stud.
Every shell owns one continuous chart measured in studs, so a texel covers the same distance everywhere.
A part built again under the same name in a later form keeps the first form's texels and weights.
"""
from math import sin, cos, pi, floor, ceil, radians
import numpy as np
import bpy, bmesh
from mathutils import Vector as V, Matrix as M, Quaternion as Q

D = 20                      # texels per stud
charts, parts = [], []
book = {}                   # first version of every part name
stage = 0                   # form being built: 0 base, 1 medium, 2 evolved
cur = None
move = lambda *p: M.Translation(V(p))
lerp = lambda a, b, t: a + (b - a) * t


# ---------------------------------------------------------------- shells

def begin(name, w='root', xf=None):
    global cur
    cur = dict(name=name, stage=stage, w=w, xf=xf or M.Identity(4), v=[], wt=[], f=[])


def end():
    first = book.get(cur['name'])
    if first is None:
        book[cur['name']] = cur
    else:
        same = len(first['v']) == len(cur['v']) and [f[0] for f in first['f']] == [f[0] for f in cur['f']]
        assert same, f"{cur['name']}: later forms may move points but not add or remove them. Use a new part name for new geometry."
        cur['f'], cur['wt'], cur['shared'] = first['f'], first['wt'], True
    parts.append(cur)
    return cur


def skin(w):
    """Weights for what comes next: a bone name, a dict, or a function of the point."""
    cur['w'] = w


def place(xf=None):
    cur['xf'] = xf or M.Identity(4)


def wt(w, q):
    w = w(q) if callable(w) else w
    return {w: 1.0} if isinstance(w, str) else w


def chart(mat, **kw):
    charts.append(dict(mat=mat, **kw))
    return len(charts) - 1


def verts(points, w=None):
    n = len(cur['v'])
    for q in points:
        q = cur['xf'] @ V(q)
        cur['v'].append(q)
        cur['wt'].append(wt(cur['w'] if w is None else w, q))
    return list(range(n, len(cur['v'])))


def face(idx, ch, xy, at):
    cur['f'].append((list(idx), ch, xy, at))


def oval(n, start=0):
    return [(cos(start + 2 * pi * j / n), sin(start + 2 * pi * j / n)) for j in range(n)]


def squircle(n, e=2.0, start=0):
    f = lambda c: (1 if c >= 0 else -1) * abs(c) ** (2 / e)
    return [(f(c), f(s)) for c, s in oval(n, start)]


def cap(ids, mat, **kw):
    p = [cur['v'][i] for i in ids]
    c = sum(p, V()) / len(p)
    n = V()
    for a, b in zip(p, p[1:] + p[:1]):
        n += (a - c).cross(b - c)
    n.normalize()
    x = (p[0] - c).normalized()
    y = n.cross(x)
    r = max((q - c).length for q in p) or 1
    xy = [((q - c).dot(x), (q - c).dot(y)) for q in p]
    face(ids, chart(mat, **kw), xy, [(a / r, b / r) for a, b in xy])


def shell(rings, mat, caps=(None, None), seam=0, tip=None, w=None, gores=1, **kw):
    """Closed tube through rings of points, cut at `seam` and laid out flat. `w` may list weights per ring.
    Domes and cones look streaky in one piece: gores=4 cuts them into slices like an orange."""
    wl = w if isinstance(w, list) else [w] * (len(rings) + 1)
    ids = [verts(r, k) for r, k in zip(rings, wl)]
    n = len(rings[0])
    chs = [chart(mat, **kw) for _ in range(gores)]
    pos = cur['v']
    order = [(seam + k) % n for k in range(n + 1)]
    ys, rows = [0], []
    for r in ids:
        s = [0]
        for a, b in zip(order, order[1:]):
            s.append(s[-1] + (pos[r[a]] - pos[r[b]]).length)
        rows.append([q - s[-1] / 2 for q in s])
    for a, b in zip(ids, ids[1:]):
        ys.append(ys[-1] + sum((pos[i] - pos[j]).length for i, j in zip(a, b)) / n)
    if tip is not None:
        t = verts([tip], wl[min(len(rings), len(wl) - 1)])[0]
        ys.append(ys[-1] + sum((pos[i] - pos[t]).length for i in ids[-1]) / n)
    L = ys[-1] or 1
    at = lambda i, k: (2 * k / n - 1, ys[i] / L)
    slice_ = lambda k: k * gores // n
    first = [next(k for k in range(n + 1) if k == n or slice_(k) >= g) for g in range(gores)] + [n]
    def x(i, k, g): return rows[i][k] - ((rows[i][first[g]] + rows[i][first[g + 1]]) / 2 if gores > 1 else 0)
    for i in range(len(ids) - 1):
        for k in range(n):
            j, l = order[k], order[k + 1]; g = slice_(k)
            face([ids[i][j], ids[i][l], ids[i + 1][l], ids[i + 1][j]], chs[g],
                 [(x(i, k, g), ys[i]), (x(i, k + 1, g), ys[i]), (x(i + 1, k + 1, g), ys[i + 1]), (x(i + 1, k, g), ys[i + 1])],
                 [at(i, k), at(i, k + 1), at(i + 1, k + 1), at(i + 1, k)])
    if tip is not None:
        i = len(ids) - 1
        for k in range(n):
            g = slice_(k)
            face([ids[i][order[k]], ids[i][order[k + 1]], t], chs[g],
                 [(x(i, k, g), ys[i]), (x(i, k + 1, g), ys[i]), ((x(i, k, g) + x(i, k + 1, g)) * .06, ys[-1])],
                 [at(i, k), at(i, k + 1), ((at(i, k)[0] + at(i, k + 1)[0]) / 2, 1)])
    else:
        cap(ids[-1], caps[1] or mat, **kw)
    cap(ids[0], caps[0] or mat, **kw)
    return ids


def tube(path, radii, prof, axis=(1, 0, 0)):
    """Rings along a path. u follows `axis`, v follows axis x tangent. Radii: r, (ru, rv) or (ru, rv+, rv-)."""
    path = [V(q) for q in path]
    x, out = V(axis).normalized(), []
    for i, (o, s) in enumerate(zip(path, radii)):
        t = (path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).normalized()
        z = x.cross(t).normalized()
        x = t.cross(z).normalized()
        s = (s, s, s) if isinstance(s, (int, float)) else (s[0], s[1], s[1]) if len(s) == 2 else s
        out.append([o + x * (u * s[0]) + z * (v * (s[1] if v > 0 else s[2])) for u, v in prof])
    return out


def stack(levels, prof):
    """Horizontal slices, bottom to top: (z, y centre, half width, front depth, back depth)."""
    return [[(u * rx, y - v * (f if v > 0 else b), z) for u, v in prof] for z, y, rx, f, b in levels]


def spike(path, radii, mat, axis=(1, 0, 0), n=6, seam=None, **kw):
    """Tapered shell ending in a true point; one radius fewer than path points."""
    r = tube(path, list(radii) + [.01], oval(n), axis)[:-1]
    return shell(r, mat, seam=n * 3 // 4 if seam is None else seam, tip=path[-1], **kw)


def curl(o, d, bend, length, r, mat, up=None, k=3, n=5, flat=1.0, pw=1.0, axis=None, **kw):
    """Tuft, claw or hair: leaves `o` along `d`, bends towards `bend`, ends in a point."""
    o, d, bend = V(o), V(d).normalized(), V(bend)
    pts, q = [o], o
    for i in range(k):
        d = (d + bend / k).normalized()
        q = q + d * (length / k)
        pts.append(q)
    ax = V(axis) if axis is not None else d.cross(V((0, 0, 1)) if abs(d.z) < .95 else V((0, 1, 0)))
    rr = [r * (1 - i / k) ** pw for i in range(k)]
    return spike(pts, [(a, a * flat) for a in rr], mat, axis=ax, n=n, **kw)


def plate(c, right, up, shape, depth, mat, rim, taper=.86, dome=0, w=None, **kw):
    """Bevelled plaque. Shape corners in -1..1, right x up points outward."""
    c, x, y = V(c), V(right), V(up)
    z = x.cross(y).normalized()
    lo = verts([c + x * i + y * j for i, j in shape], w)
    hi = verts([c + z * depth + (x * i + y * j) * taper for i, j in shape], w)
    n = len(shape)
    r = chart(rim)
    s = 0
    for k in range(n):
        l = (k + 1) % n
        a = (cur['v'][lo[k]] - cur['v'][lo[l]]).length
        h = max((cur['v'][lo[k]] - cur['v'][hi[k]]).length, .05)
        face([lo[k], lo[l], hi[l], hi[k]], r, [(s, 0), (s + a, 0), (s + a, h), (s, h)], [(0, 0), (0, 0), (0, 1), (0, 1)])
        s += a
    X, Y = x.length * taper, y.length * taper
    ch = chart(mat, half=(X, Y), **kw)
    if dome:
        m = verts([c + z * (depth + dome)], w)[0]
        for k in range(n):
            l = (k + 1) % n
            face([hi[k], hi[l], m], ch, [(shape[k][0] * X, shape[k][1] * Y), (shape[l][0] * X, shape[l][1] * Y), (0, 0)], [shape[k], shape[l], (0, 0)])
    else:
        face(hi, ch, [(i * X, j * Y) for i, j in shape], list(shape))
    cap(lo, rim)


def blade(rows, mat, thick=.05, w=None, rim=None, **kw):
    """Thin double-sided leaf or feather. rows: [(left, mid, right)] base to tip; both faces share one chart, last row may be a point."""
    L = [[V(p) for p in r] for r in rows]
    wl = w if isinstance(w, list) else [w] * len(L)
    nrm = []
    for i, r in enumerate(L):
        a, b = L[max(i - 1, 0)], L[min(i + 1, len(L) - 1)]
        s = (r[-1] - r[0]) if len(r) > 1 else (L[i - 1][-1] - L[i - 1][0])
        nrm.append(s.cross(b[len(b) // 2] - a[len(a) // 2]).normalized())
    f = [verts([p + nz * thick / 2 for p in r], k) for r, nz, k in zip(L, nrm, wl)]
    g = [verts([p - nz * thick / 2 for p in r], k) for r, nz, k in zip(L, nrm, wl)]
    ch, rc = chart(mat, **kw), chart(rim or mat, **kw)
    ys = [0]
    for a, b in zip(L, L[1:]):
        ys.append(ys[-1] + (b[len(b) // 2] - a[len(a) // 2]).length)
    H = ys[-1]
    def xy(i, k):
        r = L[i]
        if len(r) == 1: return (0, ys[i]), (0, 1)
        m = len(r) // 2
        d = (r[k] - r[m]).length * (1 if k > m else -1 if k < m else 0)
        return (d, ys[i] + (r[k] - r[m]).dot((L[min(i + 1, len(L) - 1)][len(L[min(i + 1, len(L) - 1)]) // 2] - L[max(i - 1, 0)][len(L[max(i - 1, 0)]) // 2]).normalized())), (k / m - 1, ys[i] / H)
    for i in range(len(L) - 1):
        a, b = L[i], L[i + 1]
        cells = [((i, k), (i, k + 1), (i + 1, k + 1), (i + 1, k)) for k in range(len(a) - 1)] if len(b) > 1 else [((i, k), (i, k + 1), (i + 1, 0)) for k in range(len(a) - 1)]
        for c in cells:
            q = [xy(*p) for p in c]
            for s in (f, g):
                face([s[p][k] for p, k in c], ch, [z[0] for z in q], [z[1] for z in q])
    edge = [(i, 0) for i in range(len(L))] + ([(len(L) - 1, k) for k in range(1, len(L[-1]))]) + [(i, len(L[i]) - 1) for i in range(len(L) - 2, -1, -1)] + [(0, k) for k in range(len(L[0]) - 2, 0, -1)]
    s = 0
    for a, b in zip(edge, edge[1:] + edge[:1]):
        l = (L[a[0]][a[1]] - L[b[0]][b[1]]).length
        ta, tb = ys[a[0]] / H, ys[b[0]] / H
        face([f[a[0]][a[1]], f[b[0]][b[1]], g[b[0]][b[1]], g[a[0]][a[1]]], rc, [(s, 0), (s + l, 0), (s + l, .06), (s, .06)], [(1, ta), (1, tb), (1, tb), (1, ta)])
        s += l


def lens(rows, mat, thick=.1, w=None, **kw):
    """Sharp-edged blade with a raised midrib on both faces: jagged plates, feathers, horn sheets.
    rows: (left, mid, right) from base to a single-point tip. Both faces share one chart."""
    L = [[V(p) for p in r] for r in rows]
    wl = w if isinstance(w, list) else [w] * len(L)
    th = thick if isinstance(thick, (list, tuple)) else [thick * (1 - .75 * i / (len(L) - 1)) for i in range(len(L))]
    ids = []
    for i, r in enumerate(L):
        if len(r) == 1:
            ids.append(verts(r, wl[i])); continue
        a, b = L[max(i - 1, 0)], L[min(i + 1, len(L) - 1)]
        n = (r[2] - r[0]).cross(b[len(b) // 2] - a[len(a) // 2]).normalized() * th[i]
        ids.append(verts([r[0], r[1] + n, r[2], r[1] - n], wl[i]))
    ch = chart(mat, **kw)
    ys = [0]
    for a, b in zip(L, L[1:]): ys.append(ys[-1] + (b[len(b) // 2] - a[len(a) // 2]).length)
    H = ys[-1]
    def xy(i, k):
        r = L[i]
        if len(r) == 1: return (0, ys[i]), (0, 1)
        if k == 1: return (0, ys[i]), (0, ys[i] / H)
        a, b = L[max(i - 1, 0)], L[min(i + 1, len(L) - 1)]
        d = (b[len(b) // 2] - a[len(a) // 2]).normalized(); e = r[k] - r[1]; y = e.dot(d)
        return ((e - d * y).length * (1 if k == 2 else -1), ys[i] + y), (k - 1, ys[i] / H)
    for i in range(len(L) - 1):
        for k in (0, 1):
            top = len(L[i + 1]) == 1
            c = [(i, k), (i, k + 1), (i + 1, 0)] if top else [(i, k), (i, k + 1), (i + 1, k + 1), (i + 1, k)]
            q = [xy(*p) for p in c]
            for side in (1, 3):
                face([ids[p][(side if j == 1 else j) if len(ids[p]) > 1 else 0] for p, j in c], ch, [z[0] for z in q], [z[1] for z in q])
    cap(ids[0], mat, **kw)


def jag(o, up, side, h, w, mat, thick=.12, barbs=3, sweep=.25, lean=0, w_=None, root=.55, **kw):
    """Serrated plate: a swept blade whose edges step out into barbs."""
    o, up, side = V(o), V(up).normalized(), V(side).normalized()
    f = lambda t: o + up * (h * t) + side * (sweep * h * t * t)
    env = lambda t: w * (root + (1 - root) * min(1, t * 3.2)) * (1 - max(0, t - .30) / .70) ** .8
    rows = [(f(-.06) - side * w * root, f(-.06), f(-.06) + side * w * root)]
    for b in range(barbs):
        t0, t1 = b / (barbs + .3), (b + .72) / (barbs + .3)
        a = env(t1) * 1.0
        rows.append((f(t1 - .10) - side * a * 1.02 + up * h * .04, f(t1), f(t1 - .10) + side * a * 1.10 + up * h * .04))
        n = env(min(t1 + .10, .97)) * .66
        rows.append((f(t1 + .07) - side * n, f(t1 + .07), f(t1 + .07) + side * n))
    rows.append((f(1.0),))
    lens(rows, mat, thick, w_, **kw)


EYE = [(-1, -.30), (-.66, -.92), (.50, -.95), (.96, -.42), (1, .42), (.62, .96), (-.52, .84), (-1, .34)]


def eye(c, normal, w, h, tilt=0, bone='head', lid=None, shape=EYE, mat='eye', socket='socket', depth=.05, lidmat='lid', rim=1.14):
    """Painted eye plate in a dark socket. The lid waits inside the skull, leaning forward at the top;
    pushing its bone out along the normal wipes the eye shut without any bone scaling."""
    z = V(normal).normalized()
    x = V((0, 0, 1)).cross(z).normalized()          # towards the creature's left when it faces -Y
    y = z.cross(x)
    r = Q(z, radians(tilt))
    x, y = r @ x, r @ y
    c = V(c)
    plate(c - z * .16, x * w * rim, y * h * rim, shape, .16 + depth * .5, socket, socket, taper=.97, w=bone)
    plate(c - z * .02, x * w, y * h, shape, .02 + depth, mat, socket, taper=1, w=bone)
    if lid:
        a = radians(13)
        zz, yy = z * cos(a) + y * sin(a), y * cos(a) - z * sin(a)
        plate(c - z * (.30 + .10 * h), x * w * 1.05, yy * h * 1.05, shape, .05, lidmat, lidmat, taper=.98, w=lid)
    return cur['xf'].to_3x3() @ z


def mirror(part, name=None):
    """Right-hand twin sharing the left twin's texels."""
    sw = lambda b: b[:-2] + '_R' if b.endswith('_L') else b[:-2] + '_L' if b.endswith('_R') else b
    parts.append(dict(name=name or part['name'].replace('_L', '_R'), stage=part['stage'], twin=True, v=[V((-q.x, q.y, q.z)) for q in part['v']],
                      wt=[{sw(b): x for b, x in d.items()} for d in part['wt']],
                      f=[(i[::-1], c, a[::-1], b[::-1]) for i, c, a, b in part['f']]))


# ---------------------------------------------------------------- weights

def chain(names, pts, blend=.35):
    """Smooth weights along a bone chain. pts has one more entry than names."""
    pts = [V(p) for p in pts]
    seg = [(b - a).length for a, b in zip(pts, pts[1:])]
    cum = [0]
    for s in seg:
        cum.append(cum[-1] + s)

    def f(q):
        best = (1e9, 0)
        for i, (a, b) in enumerate(zip(pts, pts[1:])):
            t = (q - a).dot(b - a) / max(seg[i] ** 2, 1e-9)
            u = min(max(t, 0), 1)
            d = (a + (b - a) * u - q).length
            if d < best[0] - 1e-6:
                best = (d, cum[i] + u * seg[i])
        return along(best[1])

    def along(s):
        for j in range(1, len(names)):
            r = blend * min(seg[j - 1], seg[j])
            if abs(s - cum[j]) < r:
                t = (s - cum[j] + r) / (2 * r)
                t = t * t * (3 - 2 * t)
                return {names[j - 1]: 1 - t, names[j]: t}
        for j in range(len(names)):
            if s <= cum[j + 1] + 1e-6:
                return {names[j]: 1.0}
        return {names[-1]: 1.0}
    f.along, f.cum = along, cum
    return f


# ---------------------------------------------------------------- atlas

def pack(width, pad=2):
    boxes = {}
    for p in parts:
        for _, c, xy, _ in p['f']:
            b = boxes.setdefault(c, [1e9, 1e9, -1e9, -1e9])
            for x, y in xy:
                b[0], b[1], b[2], b[3] = min(b[0], x), min(b[1], y), max(b[2], x), max(b[3], y)
    size = {c: (max(1, ceil(b[2] * D) - floor(b[0] * D)), max(1, ceil(b[3] * D) - floor(b[1] * D))) for c, b in boxes.items()}
    sky = np.zeros(width, int)
    for c in sorted(size, key=lambda c: (-size[c][1], -size[c][0])):
        w, h = size[c][0] + 2 * pad, size[c][1] + 2 * pad
        assert w <= width, (charts[c]['mat'], w)
        top = np.lib.stride_tricks.sliding_window_view(sky, w).max(1)
        x = int(top.argmin()); y = int(top[x])
        sky[x:x + w] = y + h
        charts[c]['o'] = (x + pad - floor(boxes[c][0] * D), y + pad - floor(boxes[c][1] * D))
        charts[c]['len'] = boxes[c][3] - boxes[c][1]
        charts[c]['wid'] = boxes[c][2] - boxes[c][0]
    return int(sky.max())


def realize(col, mat, W, H):
    for p in parts:
        me = bpy.data.meshes.new(p['name'])
        me.from_pydata([tuple(q) for q in p['v']], [], [f[0] for f in p['f']])
        me.update()
        assert not me.validate(), p['name']
        uv, at = me.uv_layers.new(name='UVMap'), me.uv_layers.new(name='AT')
        k = 0
        for _, c, xy, a in p['f']:
            ox, oy = charts[c]['o']
            for (x, y), q in zip(xy, a):
                uv.data[k].uv = ((x * D + ox) / W, (y * D + oy) / H)
                at.data[k].uv = q
                k += 1
        me.attributes.new('chart', 'INT', 'FACE').data.foreach_set('value', [f[1] for f in p['f']])
        bm = bmesh.new(); bm.from_mesh(me)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
        bad = [e for e in bm.edges if not e.is_manifold]
        assert not bad, (p['name'], 'open edges', len(bad))
        bm.to_mesh(me); bm.free()
        ob = bpy.data.objects.new(p['name'], me)
        me.materials.append(mat)
        me.shade_flat()
        col.objects.link(ob)
        gs = {}
        for i, d in enumerate(p['wt']):
            for b, x in d.items():
                if x > .001:
                    (gs.get(b) or gs.setdefault(b, ob.vertex_groups.new(name=b))).add([i], x, 'REPLACE')
        p['ob'] = ob


def raster(W, H):
    """Per-texel chart coordinates, positions, normals and nearby hard edges."""
    S = dict(ch=np.full((H, W), -1), px=np.zeros((H, W), int), py=np.zeros((H, W), int),
             a=np.zeros((H, W)), t=np.zeros((H, W)), pos=np.zeros((H, W, 3)), n=np.zeros((H, W, 3)), edge=np.zeros((H, W)))
    for p in parts:
        if p.get('twin') or p.get('shared'):
            continue
        bm = bmesh.new(); bm.from_mesh(p['ob'].data)
        uv, at, ci = bm.loops.layers.uv['UVMap'], bm.loops.layers.uv['AT'], bm.faces.layers.int['chart']
        for tri in bm.calc_loop_triangles():
            f = tri[0].face
            c = f[ci]
            P = np.array([(l[uv].uv.x * W, l[uv].uv.y * H) for l in tri])
            (x0, y0), (x1, y1) = np.floor(P.min(0)).astype(int), np.ceil(P.max(0)).astype(int)
            det = (P[1, 0] - P[0, 0]) * (P[2, 1] - P[0, 1]) - (P[2, 0] - P[0, 0]) * (P[1, 1] - P[0, 1])
            if abs(det) < 1e-9:
                continue
            X, Y = np.meshgrid(np.arange(x0, x1) + .5, np.arange(y0, y1) + .5)
            b1 = ((X - P[0, 0]) * (P[2, 1] - P[0, 1]) - (P[2, 0] - P[0, 0]) * (Y - P[0, 1])) / det
            b2 = ((P[1, 0] - P[0, 0]) * (Y - P[0, 1]) - (X - P[0, 0]) * (P[1, 1] - P[0, 1])) / det
            B = np.stack([1 - b1 - b2, b1, b2], -1)
            m = (B > -1e-6).all(-1)
            if not m.any():
                continue
            iy, ix = (Y[m] - .5).astype(int), (X[m] - .5).astype(int)
            B = B[m]
            ox, oy = charts[c]['o']
            S['ch'][iy, ix], S['px'][iy, ix], S['py'][iy, ix] = c, ix - ox, iy - oy
            A = B @ np.array([tuple(l[at].uv) for l in tri])
            S['a'][iy, ix], S['t'][iy, ix] = A[:, 0], A[:, 1]
            S['pos'][iy, ix] = B @ np.array([tuple(l.vert.co) for l in tri])
            S['n'][iy, ix] = f.normal
            for k in range(3):
                u, v = tri[k], tri[(k + 1) % 3]
                e = bm.edges.get((u.vert, v.vert))
                if e is None or not e.is_manifold:
                    continue
                ang = e.calc_face_angle_signed(0)
                if abs(ang) < .5:
                    continue
                dist = B[:, (k + 2) % 3] * abs(det) / max(1e-6, np.hypot(*(P[(k + 1) % 3] - P[k])))
                hit = dist < 1.05
                S['edge'][iy[hit], ix[hit]] = np.where(ang > 0, np.maximum(S['edge'][iy[hit], ix[hit]], 1), -1)
        bm.free()
    return S


def dilate(rgb, mask, steps=4):
    rgb, mask = rgb.copy(), mask.copy()
    for _ in range(steps):
        for ax, sh in ((0, 1), (0, -1), (1, 1), (1, -1)):
            m2, c2 = np.roll(mask, sh, ax), np.roll(rgb, sh, ax)
            new = m2 & ~mask
            rgb[new] = c2[new]
            mask |= new
    return rgb


# ---------------------------------------------------------------- rig

def rig(name, col, bones, iks=()):
    """bones: name -> (head, tail, parent). iks: (last bone, target name, chain length, pole point)."""
    ad = bpy.data.armatures.new('ARM_' + name)
    ao = bpy.data.objects.new('ARM_' + name, ad); col.objects.link(ao)
    ad.display_type = 'BBONE'; ao.show_in_front = True
    bpy.context.view_layer.objects.active = ao; ao.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    eb = ad.edit_bones
    for n, (h, t, p) in bones.items():
        b = eb.new(n); b.head, b.tail = V(h), V(t)
        assert b.length > .01, n
        d = (b.tail - b.head).normalized()
        b.align_roll(V((0, 0, 1)) if abs(d.z) < .9 else V((0, -1, 0)))
        if p: b.parent = eb[p]
    ctrl = []
    for last, tgt, n, pole, *foot in iks:
        e = eb[last]
        b = eb.new(tgt); b.head, b.tail = e.tail, e.tail + V((0, .45, 0)); b.use_deform = False; b.parent = eb['root'] if 'root' in eb else None
        if foot: b.tail, b.roll = eb[foot[0]].tail, eb[foot[0]].roll
        q = eb.new('pole_' + tgt); q.head, q.tail = V(pole), V(pole) + V((0, .25, 0)); q.use_deform = False; q.parent = b.parent
        ctrl += [tgt, 'pole_' + tgt]
    bpy.ops.object.mode_set(mode='OBJECT')
    bc = ad.collections.new('Controls'); dc = ad.collections.new('Deform')
    for b in ad.bones:
        (bc if b.name in ctrl else dc).assign(b)
        b.color.palette = 'THEME01' if b.name in ctrl else 'THEME04' if b.name.endswith('_L') else 'THEME03' if b.name.endswith('_R') else 'THEME09'
    for pb in ao.pose.bones:
        pb.rotation_mode = 'QUATERNION'
    for last, tgt, n, pole, *foot in iks:
        if foot:
            r = ao.pose.bones[foot[0]].constraints.new('COPY_ROTATION'); r.target, r.subtarget = ao, tgt; r.owner_space = r.target_space = 'POSE'
        c = ao.pose.bones[last].constraints.new('IK')
        c.target, c.subtarget, c.pole_target, c.pole_subtarget, c.chain_count = ao, tgt, ao, 'pole_' + tgt, n
        c.pole_angle = pole_angle(ao, last, n, V(pole))
    return ao


def pole_angle(ao, last, n, pole):
    """Pole angle that leaves the rest pose untouched."""
    b = ao.data.bones[last]
    for _ in range(n - 1): b = b.parent
    axis = (ao.data.bones[last].tail_local - b.head_local)
    pn = axis.cross(pole - b.head_local)
    proj = pn.cross(b.tail_local - b.head_local)
    x = b.x_axis if hasattr(b, 'x_axis') else b.matrix_local.to_3x3().col[0]
    x = b.matrix_local.to_3x3().col[0]
    ang = x.angle(proj)
    return -ang if x.cross(proj).angle(b.tail_local - b.head_local) < 1 else ang


