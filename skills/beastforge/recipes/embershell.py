"""Embershell: a calm tortoise that grows into a walking volcano. Copy this file to start a new creature.

build(k) runs three times: k = 0 Base, 1 Medium, 2 Evolved.
Keep a part's name to move its points and reuse its paint. Use a new name for new geometry or new paint.
"""
from parts import *
NAME, D, SIZE, GLOW = 'Embershell', 14, (512, 512), 1.5
BUDGET = 6500
RAMP['moss'] = hexes('10231d 183a2a 22563a 367a43 58a04a 8cc65a c4e67c f0fbb8')
RAMP['rock'] = hexes('120d18 241a28 3a2b38 56424a 77605f 9c8578 c4ae96 ebdcc0')
RAMP['lava'] = hexes('2a0a14 5c1216 a3260e e24a08 ff7a12 ffac28 ffdc6a fff8d4')

LEGS = dict(F=(1.75, -1.9), B=(1.85, 2.1))
BONES = dict(root=((0, 0, 0), (0, .6, 0), None), body=((0, 1.6, 2.2), (0, -1.6, 2.3), 'root'),
             neck=((0, -2.3, 2.3), (0, -3.5, 2.7), 'body'), head=((0, -3.5, 2.7), (0, -5.2, 2.8), 'neck'),
             jaw=((0, -3.7, 2.3), (0, -5.1, 2.15), 'head'),
             tail1=((0, 2.9, 2.0), (0, 4.2, 1.6), 'body'), tail2=((0, 4.2, 1.6), (0, 5.6, 1.5), 'tail1'))
for s, S in ((1, 'L'), (-1, 'R')):
    for e, (x, y) in LEGS.items():
        BONES[f'leg{e}_{S}'] = ((x * s, y, 2.2), (x * 1.16 * s, y, 1.0), 'body')
        BONES[f'foot{e}_{S}'] = ((x * 1.16 * s, y, 1.0), (x * 1.18 * s, y - .2, .05), f'leg{e}_{S}')


def build(k):
    pick3 = lambda *v: v[k]
    big = pick3(1, 1.10, 1.22)
    P16, P12, P10 = squircle(16, 2.3), squircle(12, 2.4), squircle(10, 2.4)

    # Body under the shell, then the shell itself: low dome, high dome, mountain with an open top.
    begin('Hull', 'body')
    shell(tube([(0, y, 2.0) for y in (-2.9, -2.2, 0, 2.2, 3.0)], [(1.5, .75), (2.15, 1.0), (2.45, 1.1), (2.2, 1.0), (1.4, .7)], P12), 'belly', seam=9)
    end()
    h = pick3(2.3, 2.9, 3.4)
    lv = [(1.95, .1, 2.95, 3.35, 3.55), (2.35, .1, 3.12, 3.50, 3.70), (2.35 + h * .38, .1, 2.72, 3.0, 3.2), (2.35 + h * .70, .15, 1.95, 2.1, 2.3), (2.35 + h * .93, .2, 1.05, 1.1, 1.25), (2.35 + h, .2, .45, .5, .55)]
    lv = [(z, y, rx * (big if i > 0 else 1), f * (big if i > 0 else 1), b * (big if i > 0 else 1)) for i, (z, y, rx, f, b) in enumerate(lv)]
    if k == 2: lv = lv[:4] + [(5.55, .2, 1.35, 1.35, 1.5), (5.95, .2, 1.15, 1.15, 1.3), (5.35, .2, .75, .75, .85)]
    begin('Shell' if k < 2 else 'Volcano', 'body')
    shell(stack(lv, P16), 'shell' if k < 2 else 'volcano', ('rim', 'shell' if k < 2 else 'lavapool'), seam=4, gores=8)
    end()

    # Plates standing around the shell. More and taller with every form.
    begin(f'Crown{k}', 'body')
    ring = pick3([(0, 1.3, .8), (0, 2.6, .7)], [(0, -.2, 1.0), (0, 1.3, 1.5), (0, 2.7, 1.2), (1.3, .3, .9), (1.3, 1.9, .9)],
                 [(1.35, -1.0, 1.7), (2.2, .4, 2.2), (1.5, 2.0, 2.4), (0, 2.9, 2.2), (2.9, -1.5, 1.1), (3.0, 2.3, 1.3)])
    for x, y, L in ring:
        for s in ((1, -1) if x else (1,)):
            r = min(.98, ((x / (3.12 * big)) ** 2 + ((y - .1) / (3.6 * big)) ** 2) ** .5)
            z = float(np.interp(1 - r, [0, .13, .38, .66, .86, 1], [2.35, 2.35 + h * .30, 2.35 + h * .66, 2.35 + h * .9, 2.35 + h * .98, 2.35 + h]))
            d = unit(x * s * .33, (y + .5) * .24, 1)
            o = V((x * s, y, z)) - d * .35
            crystal(o, d, L + .35, .26 + L * .17, 'spine' if k < 2 else 'hotspine', n=6, waist=.62)
    end()

    # Legs. The soles never move, so clips made for the Base still plant the feet.
    for e, (x, y) in LEGS.items():
        begin(f'Leg{e}_L', chain([f'leg{e}_L', f'foot{e}_L'], [(x, y, 2.2), (x * 1.16, y, 1.0), (x * 1.18, y - .2, 0)], .4))
        t = pick3(1, 1.14, 1.30)
        shell(stack([(0, y, .74, .78, .70), (.30, y, .80 * t, .84 * t, .74 * t), (.95, y, .64 * t, .64 * t, .64 * t), (1.7, y, .82 * t, .86 * t, .84 * t), (2.5, y, .70 * t, .74 * t, .74 * t)], P10), 'leg', ('sole', 'leg'), seam=2)
        for i in range(len(cur_points())): cur_points()[i].x += x * 1.10
        skin(f'foot{e}_L')
        for i in (-1, 0, 1):
            c = V((x * 1.10 + i * .42, y - .62 * t + abs(i) * .10, .24))
            L = pick3(.42, .62, .95)
            spike([c, c + V((i * .10, -L * .6, -.02)), c + V((i * .16, -L, -.20))], [.20 * t, .15 * t], 'claw', n=6)
        mirror(end())

    # Neck, head, jaw. The head grows and the brow turns from level to angry.
    w = chain(['body', 'neck', 'head'], [(0, -1.6, 2.2), (0, -2.3, 2.3), (0, -3.5, 2.7), (0, -5.2, 2.8)], .4)
    begin('Neck', w)
    shell(tube([(0, -1.9, 2.1), (0, -2.8, 2.4), (0, -3.5, 2.65), (0, -4.0, 2.75)], [(1.05 * big, .85 * big), (.92 * big, .78 * big), (.86 * big, .74 * big), (.6, .55)], P12), 'hide', seam=9)
    end()
    g = pick3(1, 1.08, 1.20)
    begin('Head', 'head')
    shell(tube([(0, -3.15, 2.85), (0, -3.55, 2.95), (0, -4.3, 2.98), (0, -5.0, 2.82), (0, -5.55, 2.66), (0, -5.85, 2.56)],
               [(.75 * g, .62 * g), (1.12 * g, .90 * g, .62), (1.20 * g, .92 * g, .58), (.98 * g, .66 * g, .46), (.70 * g, .42 * g, .40), (.36 * g, .20 * g, .30)], P12), 'face', ('hide', 'beak'), seam=9)
    end()
    begin('Jaw', 'jaw')
    drop = pick3(0, .10, .34)
    shell(tube([(0, -3.6, 2.34), (0, -4.4, 2.26 - drop * .4), (0, -5.1, 2.20 - drop * .8), (0, -5.55, 2.20 - drop)], [(.86 * g, .26), (.92 * g, .30), (.72 * g, .26), (.40 * g, .16)], P10), 'jaw', seam=7)
    end()
    begin('Eye_L' if k else 'CalmEye_L', 'head')            # a new name, because the calm eye has its own paint
    eye((1.10 * g, -4.50, 3.12), (.80, -.62, .10), .44 * g, .40 * g, tilt=pick3(0, 8, 14), depth=.05, mat='eye' if k else 'calmeye', rim=1.05)
    end(); mirror(parts[-1])
    begin('Brow_L', 'head')
    a, b = pick3((3.46, 3.40), (3.34, 3.64), (3.30, 3.92))
    spike([(.55 * g, -5.16, a), (1.02 * g, -4.92, (a + b) / 2), (1.36 * g, -4.42, b), (1.46 * g, -3.95, b + pick3(.0, .16, .5))],
          [(.10, .14), (pick3(.13, .18, .22), .27), (pick3(.13, .17, .22), .25)], 'brow', axis=(0, 0, 1), n=6)
    mirror(end())
    begin('NoseHorn', 'head')
    L = pick3(.35, .95, 1.75)
    spike([(0, -5.10, 3.18), (0, -5.32, 3.36 + L * .45), (0, -5.30 - L * .10, 3.36 + L)], [.24 * g, .17 * g], 'horn', n=7)
    end()
    if k:
        begin(f'Horns{k}_L', 'head')
        horn([(.85, -3.95, 3.6), (2.0, -3.9, 4.0), (2.75, -4.6, 4.7), (2.6, -5.7, 5.5)] if k == 2 else [(.75, -3.7, 3.5), (1.3, -3.4, 3.9), (1.6, -3.3, 4.5)], pick3(0, .28, .46), 'horn' if k == 1 else 'tiphorn', n=8, k=5)
        mirror(end())
    if k == 2:
        begin('Fangs_L', 'head')
        for x, y, L in ((.62, -5.15, .50), (.86, -4.75, .36)): spike([(x, y, 2.50), (x + .03, y - .03, 2.5 - L * .6), (x, y - .06, 2.5 - L)], [.13, .09], 'tooth', n=5)
        mirror(end())

    # Tail with a club.
    begin('Tail', chain(['body', 'tail1', 'tail2'], [(0, 1.6, 2.2), (0, 2.9, 2.0), (0, 4.2, 1.6), (0, 5.6, 1.5)], .4))
    c = pick3(.34, .52, .80)
    shell(tube([(0, 2.4, 2.0), (0, 3.3, 1.9), (0, 4.2, 1.6), (0, 4.8, 1.5), (0, 5.3, 1.5), (0, 5.8, 1.55)], [.85, .62 * big, .40 * big, c * .95, c * 1.15, c * .6], P10, (1, 0, 0)), 'hide', ('hide', 'rockcap'), seam=7)
    end()
    if k == 2:
        begin('ClubSpikes', 'tail2')
        for x, z in ((1, .25), (-1, .25), (.55, .95), (-.55, .95)):
            d = unit(x, .25, z); o = V((0, 5.2, 1.5)) + d * .7
            spike([o, o + d * .5, o + d * 1.0 + V((0, .15, .1))], [.30, .20], 'hothorn', n=6)
        end()


def cur_points():
    return core.cur['v'][:52]           # the leg shell: 5 rings of 10 points plus nothing else


# ---- paint. q holds one entry per texel: a (-1..1 round the part), t (0..1 along it), x y z, shade, edge.

def chips(q):
    """Small chips placed in 3D, so they stay square where the texture narrows towards the top."""
    c = np.floor(q['pos'] * 3.2).astype(int); n = h2(c[:, 0] * 31 + c[:, 2], c[:, 1], 4)
    return np.where(n > .86, 1., np.where(n < .12, -1., 0))


def m_shell(q):
    line = cracks(q, .62, .08, 3)
    v = 3.3 + 1.0 * q['shade'] + 1.0 * cracks(q, .62, .22, 3) - 2.4 * line + .45 * chips(q)
    return step('rock', v, q, 0)


def m_volcano(q):
    line = cracks(q, .62, .055 + .05 * np.clip((q['z'] - 3) / 3, 0, 1), 3); heat = np.clip((q['z'] - 2.2) / 3.4, 0, 1)
    v = 2.6 + 1.0 * q['shade'] + 1.0 * cracks(q, .62, .24, 3) + .45 * chips(q)
    return pick(line, step('lava', 2.6 + 3.2 * heat, q, .5), step('rock', v, q, 0)), np.where(line, .45 + .55 * heat, 0)


def m_leg(q):
    s, n = scales(q['px'], q['py'], 8, 5, 2)
    return step('moss', 3.4 + q['shade'] + .75 * s * (q['t'] < .85) + .7 * (n > .85) - .5 * (n < .12), q, .13)


def m_face(q):
    s, n = scales(q['px'], q['py'], 6, 4, 5); back = np.clip(1 - q['t'] * 1.7, 0, 1)
    v = 4.3 + q['shade'] + .6 * s * back + .5 * speck(q, 7, 3, 2) + .5 * np.maximum(q['edge'], 0)
    nose = (np.abs(np.abs(q['x']) - .26) < .09) & (q['y'] < -5.5) & (q['z'] > 2.70) & (q['z'] < 2.86)
    return step('moss', np.where(nose, .6, v), q, .13)


MATS = dict(belly=tiled('bone', 'belly', -.8), shell=m_shell, volcano=m_volcano, rim=simple('rock', 2.0), lavapool=lit('lava', 6.2, em=1., da=-1.2),
            spine=horned('rock', 2.0, 6.6, 6), hotspine=horned('rock', 1.6, 4.6, 7, 'lava', .55, 1.), leg=m_leg, sole=simple('moss', 1.4),
            hide=tiled('moss', 'scales', -.3), face=m_face,
            beak=simple('moss', 3.4), jaw=simple('moss', 4.9, .3), brow=simple('moss', 2.6, .8), horn=horned('bone', 2.2, 6.4, 5),
            tiphorn=horned('bone', 1.6, 5.4, 6, 'lava', .66, 1.), hothorn=horned('rock', 1.4, 4.2, 6, 'lava', .60, 1.), rockcap=simple('rock', 3.2),
            calmeye=eye_art('gold', 5.2, 'round', lash=.42), eye=eye_art('lava', 5.0, 'slit', lash=.62), socket=lambda q: step('moss', .9 + 0 * q['t'], q, 0))
