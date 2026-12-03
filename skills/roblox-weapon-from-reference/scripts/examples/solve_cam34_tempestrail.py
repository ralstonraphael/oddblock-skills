# Fit a perspective camera to the mockup's 3/4 view (bottom gun) from hand-picked correspondences.
# Model points come from the side-view trace (crop px -> studs, K=386, origin crop (1930,350)).
# Image points are in mock_34 crop pixels (crop of the mockup at (176,735), size 2313x663).
import json, numpy as np, os
K, OX, OZ = 386.0, 1930.0, 350.0
P = lambda px, py, x: [x, (OX - px) / K, (OZ - py) / K]
corr = [  # (model xyz, image xy)
    ([0, 4.974, 0.267], (12, 467)),                 # spear tip
    (P(383, 208, 0.0), (487, 357)),                 # top prong hook
    (P(383, 286, 0.0), (490, 458)),                 # bottom prong hook
    ([0.0, 1.185, 0.751], (1605, 72)),              # optic lens centre
    (P(1417, 543, -0.16), (1495, 605)),             # mag cap front-bottom
    (P(1637, 607, -0.16), (1690, 640)),             # mag cap rear-bottom
    (P(1927, 553, -0.12), (1870, 550)),             # grip toe
    (P(2557, 165, -0.13), (2300, 130)),             # butt top-rear
    (P(2175, 147, -0.10), (2035, 140)),             # cheek block top-front
    (P(1363, 240, -0.245), (1533, 270)),            # chevron tip
    (P(1477, 130, -0.245), (1540, 150)),            # receiver top-front
    (P(1977, 270, -0.25), (1955, 268)),             # node 2
    (P(1503, 280, -0.25), (1628, 318)),             # node 1
]
X = np.array([c[0] for c in corr], float); U = np.array([c[1] for c in corr], float)
W, H = 2313, 663

def rot(rx, ry, rz):  # Blender XYZ euler -> matrix
    cx, sx, cy, sy, cz, sz = np.cos(rx), np.sin(rx), np.cos(ry), np.sin(ry), np.cos(rz), np.sin(rz)
    Rx = np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]]); Ry = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]])
    Rz = np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]])
    return Rz @ Ry @ Rx

def proj(p):
    loc, eul, lens = p[:3], p[3:6], p[6]
    R = rot(*eul)
    c = (X - loc) @ R           # camera-space coords (columns of R are cam axes)
    f = lens / 36.0 * W
    return np.stack([W / 2 + f * c[:, 0] / -c[:, 2], H / 2 - f * c[:, 1] / -c[:, 2]], 1)

def res(p):
    return (proj(p) - U).ravel()

# initial guess: front-left, above, looking back along the gun
loc0 = np.array([-6.0, 7.0, 2.0]); tgt = np.array([0, 1.5, 0.1])
d = tgt - loc0; d /= np.linalg.norm(d)
# build euler for look-at via -Z forward, Y up
z = -d; xax = np.cross([0, 0, 1], z); xax /= np.linalg.norm(xax); yax = np.cross(z, xax)
R0 = np.stack([xax, yax, z], 1)
ry = -np.arcsin(R0[2, 0]); rx = np.arctan2(R0[2, 1], R0[2, 2]); rz = np.arctan2(R0[1, 0], R0[0, 0])
p = np.array([*loc0, rx, ry, rz, 50.0])
lam = 1e-2
for it in range(400):
    r = res(p); J = np.zeros((len(r), len(p)))
    for i in range(len(p)):
        dp = np.zeros(len(p)); dp[i] = 1e-5 * max(1, abs(p[i]))
        J[:, i] = (res(p + dp) - r) / dp[i]
    A = J.T @ J; g = J.T @ r
    step = np.linalg.solve(A + lam * np.diag(np.diag(A) + 1e-9), -g)
    if (res(p + step) ** 2).sum() < (r ** 2).sum():
        p = p + step; lam *= 0.5
    else:
        lam *= 4
err = np.abs(proj(p) - U)
print("rms px", float(np.sqrt((res(p) ** 2).mean())), "per-point", np.round(np.hypot(err[:, 0], err[:, 1]), 1).tolist())
out = {"loc": p[:3].tolist(), "euler": p[3:6].tolist(), "lens": float(p[6]), "W": W, "H": H}
print(json.dumps(out))
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "cam34.json"), "w"), indent=1)
