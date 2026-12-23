"""Frostclaw: ice spreads from one claw until it buries the crab.
Base: a calm crab with one larger snowy claw. Medium: that claw grows ice blades. Evolved: the ice reaches its back as a glacier.
"""
from parts import *
NAME, D, SIZE, GLOW = 'Frostclaw', 14, (512, 512), 1.2
BUDGET = 6500
RAMP['chitin'] = hexes('0e1030 1b2152 2b3a7c 3f5ba6 5a84c8 86b2e0 bcdaf0 e8f6fc')
RAMP['snow'] = hexes('46568f 6f84bb 9db2d9 c6d6ed e6f0fa ffffff')
RAMP['ice'] = hexes('0d2558 134a8a 1b7cb6 2db0d6 5edaea a6f2f3 e2fffb ffffff')

SHOULDER, ELBOW = V((2.3, -1.3, 1.9)), V((4.35, -2.3, 1.45))
WRIST = {1: V((4.75, -2.9, 2.35)), -1: V((3.7, -3.0, 1.7))}      # by side: 1 = left, the big claw
AIM = {1: unit(.16, -.40, .90), -1: unit(-.25, -.88, .40)}
LEGS = [((2.4, -.2, 1.8), (4.5, -.3, 3.0), (6.0, -.5, 0)), ((2.4, .8, 1.8), (4.4, 1.5, 3.0), (5.7, 2.2, 0)), ((2.0, 1.7, 1.8), (3.4, 3.0, 2.8), (4.3, 4.4, 0))]
BONES = dict(root=((0, 0, 0), (0, .6, 0), None), body=((0, 1.6, 2.1), (0, -1.0, 2.2), 'root'), head=((0, -1.3, 2.7), (0, -2.4, 3.4), 'body'))
IKS = legs(BONES, LEGS)


def local(s, g=1.):
    """Claw space: +Z runs along the claw, +X is its outer edge, Y its thickness."""
    z = AIM[s]; x = (V((s, 0, 0)) - z * z.x * s).normalized(); y = z.cross(x)
    m = M((x, y, z)).transposed().to_4x4(); m.translation = WRIST[s]
    return m @ M.Scale(g, 4)


for s, S in ((1, 'L'), (-1, 'R')):
    f, g = (lambda p: tuple(flip(p, s))), (1.25 if s > 0 else .62)
    BONES[f'arm_{S}'] = (f(SHOULDER), f(ELBOW), 'body')
    WRIST[s] = flip(WRIST[s], s); AIM[s] = flip(AIM[s], s)
    m = local(s, g)
    BONES[f'fore_{S}'] = (f(ELBOW), tuple(WRIST[s]), f'arm_{S}')
    BONES[f'claw_{S}'] = (tuple(WRIST[s]), tuple(m @ V((0, 0, 1.9))), f'fore_{S}')
    BONES[f'pinch_{S}'] = (tuple(m @ V((-.5, 0, 1.75))), tuple(m @ V((-.5, 0, 3.6))), f'claw_{S}')


def claw(s, g, mats, open_=0.):
    S = 'L' if s > 0 else 'R'; w = f'claw_{S}'; palm, finger = mats; P12 = squircle(12, 2.3)
    a, b, c = flip(SHOULDER, s), flip(ELBOW, s), WRIST[s]; t = .5 * (.7 + .3 * g)
    begin(f'Arm_{S}', chain([f'arm_{S}', f'fore_{S}', w], [a, b, c, c + AIM[s]], .4))
    seg(a, b, UP, t * .92, 'leg'); seg(b, c + AIM[s] * .25, UP, t, 'leg', over=(.12, 0))
    end()
    begin(f'Palm_{S}', w, local(s, g))
    shell(stack([(-.05, 0, .38, .36, .36), (.35, 0, .70, .54, .54), (1.1, 0, 1.02, .66, .66), (1.85, 0, 1.08, .62, .62), (2.35, 0, .80, .44, .44)], P12), palm, (None, 'snow' if s > 0 else None), seam=3)
    end()
    begin(f'Finger_{S}', w, local(s, g))
    spike([(.46, 0, 1.85), (.98, 0, 2.75), (1.02, 0, 3.7), (.30, 0, 4.85)], [(.50, .44), (.42, .36), (.29, .24)], finger, n=7)
    for z, x in ((2.75, .62), (3.45, .72)): spike([(x + .1, 0, z), (x - .28, 0, z + .10)], [.17], 'tooth', n=5, axis=(0, 1, 0))
    end()
    begin(f'Pinch_{S}', f'pinch_{S}', local(s, g) @ move(-.5, 0, 1.75) @ M.Rotation(-open_, 4, 'Y') @ move(.5, 0, -1.75))
    spike([(-.46, 0, 1.85), (-1.02, 0, 2.65), (-.98, 0, 3.4), (-.30, 0, 4.25)], [(.42, .40), (.36, .32), (.25, .22)], finger, n=7)
    spike([(-.74, 0, 2.8), (-.30, 0, 2.98)], [.16], 'tooth', n=5, axis=(0, 1, 0))
    end()


def iceblade(o, d, side, L, W, mat='ice', thick=.17):
    """Swept double-edged blade, rooted a little inside the surface."""
    o, d, side = V(o), V(d).normalized(), V(side).normalized(); f = lambda t: o + d * L * t + side * L * .22 * t * t
    lens([(f(t) - side * W * a, f(t), f(t) + side * W * b) for t, a, b in ((0, .7, .7), (.30, 1, .95), (.68, .55, .72))] + [(f(1),)], mat, [thick, thick, thick * .7, 0])


def build(k):
    pick3 = lambda *v: v[k]
    big = pick3(1, 1.07, 1.16); P16 = squircle(16, 2.3)
    lv = [(1.05, .25, 1.7, 1.2, 1.3), (1.55, .2, 2.6, 1.9, 2.0), (2.15, .2, 3.05, 2.25, 2.3), (2.60, .25, 2.85, 2.05, 2.2), (3.05, .35, 2.1, 1.4, 1.7), (3.28, .4, 1.1, .7, .9)]
    begin('Carapace', 'body')
    shell(stack([(z, y, a * big, b * (1 + (big - 1) * .4), c * big) for z, y, a, b, c in lv], P16), 'shell', ('belly', 'snow'), seam=4, gores=4)
    end()
    begin('Rim_L', 'body')                                   # side points of the shell
    for x, y, L in ((2.72, -.95, .55), (3.0, -.1, .7), (2.85, .85, .55)):
        d = unit(1, (y - .2) * .35, .10); spike([V((x * big, y, 2.18)) - d * .3, V((x * big, y, 2.2)) + d * .15, V((x * big, y, 2.28)) + d * L * big], [(.34, .26), (.24, .18)], 'point', axis=(0, 1, 0), n=5)
    mirror(end())

    for i, (h, kn, e) in enumerate(LEGS): leg(i + 1, h, kn, e, r=.40 * pick3(1, 1.12, 1.28), rs=.31 * pick3(1, 1.12, 1.28), thorns=(.55,), th=.34, knee=.5, foot='foot', mats=('leg', 'joint', 'point'))

    # Face: stout eye pods that lean back a little, so the eyes also meet a raised camera.
    begin('Pod_L', 'head')
    shell(tube([(.78, -1.35, 2.75), (.86, -1.50, 3.3), (.92, -1.58, 3.8), (.94, -1.56, 4.15)], [(.42, .42), (.56, .52), (.60, .54), (.36, .34)], squircle(10, 2.3)), 'pod', seam=2)
    mirror(end())
    begin('Eye_L' if k else 'CalmEye_L', 'head')
    eye((1.0, -2.08, 3.66), (.30, -1, .22), .47, .44, tilt=pick3(0, 8, 14), mat='eye' if k else 'calmeye', rim=1.1)
    mirror(end())
    begin('Brow_L', 'head')
    a, b = pick3((4.10, 4.17), (3.94, 4.22), (3.92, 4.42))
    spike([(.46, -2.02, a), (.96, -2.20, (a + b) / 2), (1.46, -1.92, b), (1.66, -1.45, b + pick3(.02, .22, .55))], [(pick3(.07, .10, .10), .13), (pick3(.07, .15, .19), .22), (pick3(.06, .14, .19), .20)], 'brow', axis=(0, 0, 1), n=6)
    mirror(end())
    begin('Mouth_L', 'head')                                 # folded mouth plates
    plate((.36, -2.02, 2.12), (.34, .06, 0), (0, -.10, .42), HEXA, .16, 'mouthplate', 'joint')
    mirror(end())
    if k:
        begin(f'Fangs{k}_L', 'head'); L = pick3(0, .5, .85)
        spike([(.62, -2.0, 2.0), (.60, -2.32, 1.9 - L * .3), (.34, -2.36, 1.85 - L)], [.20 * big, .14 * big], 'tooth', n=5)
        mirror(end())

    G = pick3(.88, 1.16, 1.44)
    claw(1, G, ('snowpalm', 'snowfinger'), pick3(.05, .22, .40)); claw(-1, .66 * pick3(1, 1.1, 1.25), ('palm', 'finger'), pick3(.05, .15, .25))

    # The feature that grows: ice on the claw, then everywhere.
    if k:
        begin(f'Blades{k}', 'claw_L', local(1, G))
        for z, L, W in pick3([], [(.55, 1.5, .30), (1.2, 2.1, .38), (1.85, 2.3, .38)], [(.40, 1.7, .34), (1.0, 2.4, .44), (1.65, 2.9, .48), (2.4, 2.5, .40)]):
            iceblade((.75, 0, z), (1, 0, .75), (-.5, 0, 1), L, W)
        iceblade((-.80, 0, .9), (-1, 0, .75), (.5, 0, 1), pick3(0, .9, 1.3), .28)
        end()
        begin(f'Shards{k}', 'body')                          # frost creeping over the shoulder
        for x, y, z, L in pick3([], [(2.2, -.2, 2.75, 1.0), (1.75, .7, 2.95, 1.4), (2.3, 1.2, 2.65, .8)], [(2.9, -.6, 2.6, 1.3), (-2.7, .1, 2.7, 1.5), (3.0, 1.4, 2.6, 1.5), (-2.6, 1.6, 2.6, 1.2)]):
            crystal((x, y, z - .3), (x * .28, y * .12, 1), L + .3, .24 + L * .14, 'ice', n=5, waist=.6)
        end()
    if k == 2:
        rock = [(1, .1), (.72, .72), (.12, .92), (-.45, 1.0), (-.98, .48), (-.88, -.35), (-.42, -.95), (.30, -.86), (.80, -.62)]
        begin('Glacier', 'body')                             # a broken ice cliff that wraps the shell
        top = stack([(2.35, .75, 2.95, 1.70, 2.25), (3.4, .75, 3.05, 1.75, 2.4), (4.15, .85, 2.6, 1.45, 2.05), (4.45, .9, 1.7, .95, 1.4)], rock)
        for j, q in enumerate(top[2]): top[2][j] = (q[0], q[1], q[2] + (.2, -.35, .15, -.3, .2, -.3, .1, -.35, .15)[j])
        shell(top, 'glacier', ('ice', 'glacier'), seam=3, gores=3)
        end()
        begin('Peaks', 'body')
        for x, y, h, r, lx, ly, turn in ((.35, 1.0, 5.6, 1.45, .25, .25, 0), (-1.45, .8, 3.9, 1.05, -.55, .10, 2), (1.75, 1.3, 3.2, .95, .65, .20, 5), (-.35, 2.2, 3.1, 1.0, -.10, .75, 4)):
            p = rock[turn:] + rock[:turn]; f = lambda t: V((x + lx * t, y + ly * t, 3.5 + h * t))
            rings = [[f(t) + V((u * r * m, v * r * m, .35 * u * m * (i > 0))) for u, v in p] for i, (t, m) in enumerate(((0, 1), (.38, .80), (.70, .46)))]
            shell(rings, 'glacier', ('ice', None), tip=f(1), seam=3)
        end()
        begin('Seracs', 'body')
        for x, y, z, dx, dy, L, r in ((-2.35, .4, 2.8, -.75, -.10, 2.3, .46), (2.45, .5, 2.8, .85, -.05, 1.9, .42), (-1.9, 2.3, 2.8, -.6, .7, 2.2, .46), (1.7, 2.6, 2.8, .5, .85, 2.3, .46), (-.95, -.35, 3.4, -.22, -.35, 1.5, .32)):
            crystal((x, y, z), (dx, dy, 1), L, r, 'ice', n=6, waist=.66)
        end()


# ---- paint

def clump(q, f=2.6, seed=0):
    """Blotches placed in 3D, -1..1, so an edge runs on across neighbouring parts."""
    x, y, z = q['x'] * f, q['y'] * f, q['z'] * f
    return (np.sin(x * 1.3 + seed) + np.sin(y * 1.7 + x * .6 + seed * 2) + np.sin(z * 1.1 - y * .9)) / 3


def snowy(q, v=4.1):
    return step('snow', v + 1.1 * q['shade'] + .5 * clump(q, 3.4) + .5 * speck(q, 5, 3, 2, .9, .06) + .5 * np.maximum(q['edge'], 0), q, .1)


def m_shell(q):
    line = cracks(q, .75, .07, 4); rim = np.abs(q['z'] - 2.15) < .10
    v = 3.2 + q['shade'] + .9 * np.clip((q['z'] - 2) / 1.2, 0, 1) + .5 * speck(q, 2, 3, 2) - 1.5 * line + 1.8 * rim - 1.2 * (q['z'] < 1.75)
    return pick(q['z'] > 2.92 + .28 * clump(q, 2.6), snowy(q), step('chitin', v, q, .13))


def m_snowpalm(q):
    """Fresh snow over a blue claw; it drips down to the wrist."""
    drip = q['t'] < .30 + .05 * clump(q, 5) + .07 * np.sin(q['a'] * 12)
    return pick(drip, step('chitin', 3.6 + q['shade'] + .5 * speck(q, 3, 3, 2), q, .13), snowy(q, 4.2))


def m_snowfinger(q):
    tip = q['t'] > .66 + .05 * np.sin(q['px'] * 1.3)
    return pick(tip, step('ice', 1.6 + 5.0 * (q['t'] - .6) / .4 + .7 * np.maximum(q['edge'], 0), q, .2), snowy(q, 4.0))


def m_ice(q):
    """Clear ice: dark root, slanted glints, bright edges and a lit point."""
    glint = (q['px'] + q['py'] * 2) % 13 < 2
    v = 1.7 + 3.6 * q['t'] + .5 * q['shade'] + .9 * glint + 1.3 * np.maximum(q['edge'], 0)
    return step('ice', v, q, .25), np.where(q['t'] > .74, .55, 0)


def m_glacier(q):
    """Ice bands, snow on everything that faces up, and light in the deepest cracks."""
    band = np.sin(q['z'] * 5.2 + .9 * clump(q, 1.4)); line = cracks(q, .55, .035, 9)
    v = 2.5 + .28 * (q['z'] - 2.4) + .8 * q['shade'] + .55 * band + .9 * np.maximum(q['edge'], 0) + .5 * speck(q, 4, 4, 2)
    snow = q['z'] + 1.5 * q['n'][:, 2] + .45 * clump(q, 2.2) > np.where(q['z'] > 4.7, 7.0, 5.0)
    c = pick(line & ~snow, step('ice', 5.0, q, .4), step('ice', v, q, .2))
    return pick(snow, snowy(q, 4.2), c), np.where(line & ~snow, .8, 0)


MATS = dict(shell=m_shell, belly=tiled('chitin', 'belly', .3), snow=snowy, point=horned('snow', 1.2, 5, 5), leg=limb('chitin', 2.9), joint=simple('chitin', 1.3), foot=horned('ice', 1.0, 6.4, 5),
            pod=simple('chitin', 3.8, 1.0), brow=simple('chitin', 2.6, .8), mouthplate=plated('chitin', 3.6), snowpalm=m_snowpalm, snowfinger=m_snowfinger,
            palm=tiled('chitin', 'hide', -.2), finger=horned('chitin', 2.6, 6.6, 0), ice=m_ice, glacier=m_glacier,
            calmeye=eye_art('gold', 5.2, 'round', lash=.42), eye=eye_art('gold', 5.8, 'slit', lash=.62))
