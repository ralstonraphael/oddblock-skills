"""Shared voxel field, limb and eye helpers for procedural creature models.
Units: studs, face toward -Y, up +Z."""
import math
import numpy as np

def rot_x(deg):
    a = math.radians(deg); c, s = math.cos(a), math.sin(a)
    return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])

def sd_ellipsoid(P, C, R, M=None):
    Q = P - np.array(C, float)
    if M is not None: Q = Q @ M
    k = np.linalg.norm(Q / np.array(R, float), axis=-1)
    return (k - 1.0) * min(R)

def sd_box(P, C, H):
    q = np.abs(P - np.array(C, float)) - np.array(H, float)
    return np.linalg.norm(np.maximum(q, 0), axis=-1) + np.minimum(np.max(q, axis=-1), 0)

def sd_capsule(P, a, b, r):
    a = np.array(a, float); b = np.array(b, float); ba = b - a
    t = np.clip(((P - a) @ ba) / (ba @ ba), 0, 1)
    return np.linalg.norm(P - (a + t[:, None] * ba), axis=1) - r

def smin(a, b, k):
    h = np.clip(0.5 + 0.5 * (b - a) / k, 0, 1)
    return b * (1 - h) + a * h - k * h * (1 - h)

def catmull(pts, n):
    pts = [pts[0]] + list(pts) + [pts[-1]]; res = []
    for i in range(1, len(pts) - 2):
        p0, p1, p2, p3 = [np.array(p, float) for p in pts[i - 1:i + 3]]
        for k in range(n):
            t = k / n
            res.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
    res.append(np.array(pts[-2], float)); return np.array(res)

def make_chain(ctrl, n, rad_fn):
    """a limb / tail / tentacle: Catmull-Rom path with arc length s and a radius per sample (rad_fn(s, L))"""
    path = catmull(ctrl, n)
    seg = np.linalg.norm(np.diff(path, axis=0), axis=1); s = np.concatenate([[0], np.cumsum(seg)])
    L = s[-1]
    return dict(path=path, s=s, L=L, rad=np.array([rad_fn(v, L) for v in s]))

def make_grid(lo, hi, V):
    lo = np.array(lo, float); hi = np.array(hi, float)
    nx, ny, nz = [int(math.ceil((hi[i] - lo[i]) / V)) for i in range(3)]
    xs = lo[0] + (np.arange(nx) + 0.5) * V; ys = lo[1] + (np.arange(ny) + 0.5) * V; zs = lo[2] + (np.arange(nz) + 0.5) * V
    G = np.stack(np.meshgrid(xs, ys, zs, indexing="ij"), axis=-1).reshape(-1, 3)
    return lo, nx, ny, nz, G

def chain_field(G, chains):
    """distance to the nearest chain + its id, arc length and axis foot point, for every grid point"""
    N = len(G)
    d_arm = np.full(N, 1e9); arm_id = np.full(N, -1); arm_s = np.zeros(N); arm_axis = np.zeros((N, 3))
    for ai, A in enumerate(chains):
        P_ = A["path"]
        for k in range(len(P_) - 1):
            a, b = P_[k], P_[k + 1]; ra, rb = A["rad"][k], A["rad"][k + 1]
            ba = b - a; t = np.clip(((G - a) @ ba) / (ba @ ba), 0, 1)
            foot = a + t[:, None] * ba
            d = np.linalg.norm(G - foot, axis=1) - (ra + t * (rb - ra))
            m = d < d_arm
            if m.any():
                d_arm[m] = d[m]; arm_id[m] = ai; arm_s[m] = A["s"][k] + t[m] * np.linalg.norm(ba); arm_axis[m] = foot[m]
    return d_arm, arm_id, arm_s, arm_axis

def surface(S):
    pad = np.pad(S, 1, constant_values=False); e = np.zeros_like(S)
    for ax in range(3):
        for sh in (1, -1): e |= ~np.roll(pad, sh, axis=ax)[1:-1, 1:-1, 1:-1]
    return e & S

def recessed_glow(solid, cut, shape):
    """remove the cut surface voxels; the voxels that were INTERIOR and touch a cut become glow (not the side walls)"""
    S = solid.reshape(shape); surf = surface(S).reshape(-1)
    solid2 = solid & ~cut
    pad = np.pad(cut.reshape(shape), 1, constant_values=False); adj = np.zeros(shape, bool)
    for ax in range(3):
        for sh in (1, -1): adj |= np.roll(pad, sh, axis=ax)[1:-1, 1:-1, 1:-1]
    glow = adj.reshape(-1) & solid2 & ~surf
    return solid2, glow

def open_faces(solid, shape, axis, sign):
    """voxels whose neighbour on (axis, sign) is empty"""
    S = solid.reshape(shape); o = np.ones_like(S)
    sl_a = [slice(None)] * 3; sl_b = [slice(None)] * 3
    if sign < 0:
        sl_a[axis] = slice(1, None); sl_b[axis] = slice(None, -1)
    else:
        sl_a[axis] = slice(None, -1); sl_b[axis] = slice(1, None)
    o[tuple(sl_a)] = ~S[tuple(sl_b)]
    return o.reshape(-1)

def stamp_eye(col, G, mask, solid, shape, c, r, V, IDX, axis=1, sign=-1, inner_sign=1, pupil=True, iris="iris", ring="eyering", lid="lid", core=None):
    """hand-drawn voxel eye on the faces of an eye bulge that look along (axis, sign):
    dark ring, glowing iris, optional slit pupil, slanted lid lower at the 'inner' side (inner_sign picks which way on the
    first in-plane axis counts as inner) -- the lid is what makes it look angry"""
    a1, a2 = [a for a in range(3) if a != axis]
    fm = mask & open_faces(solid, shape, axis, sign)
    fu = np.round((G[:, a1] - c[a1]) / V); fv = np.round((G[:, a2] - c[a2]) / V)
    rr = np.sqrt(fu ** 2 + fv ** 2) * V
    col[mask] = IDX[lid]
    col[fm & (rr <= r - 0.1)] = IDX[ring]
    col[fm & (rr <= 0.8 * r)] = IDX[iris]
    if core: col[fm & (rr <= 0.38 * r)] = IDX[core]
    if pupil: col[fm & (np.abs(fv) <= 0) & (np.abs(fu) <= max(1, round(0.27 * r / V)))] = IDX["pupil"]
    inner = inner_sign * fu
    lidm = fm & (rr <= r - 0.1) & (fv >= 0.54 * (r / V) - 0.75 * inner) & (fv >= 1)
    col[lidm] = IDX[lid]
