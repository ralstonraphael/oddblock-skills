"""Pixel painting: colour ramps, pattern masks and the eye art."""
import numpy as np
import tiles

hexes = lambda s: np.array([[int(h[i:i + 2], 16) for i in (0, 2, 4)] for h in s.split()]) / 255
RAMP = {k: hexes(v) for k, v in dict(
    bone='35203f 65394a 9a6350 c8935f e6bf85 f7dfac fff2cf fffdf0',
    gold='3b173a 6d2b41 a04a3a cd7440 eb9f4b fbc365 ffde8b fff1b8 fffbe0',
    fire='2c0c33 591540 911f42 c93338 ee5526 fb8420 ffb02e ffd557 fff39a fffee0',
    mouth='120b24 2a1033 4f1a3f 80294a b8405a e2696f ffa196',
    ink='07060f 110f22 1c1b38 2b2c52 414672 63709a',
    leaf='0d2130 11383a 155242 1f7443 3b9a3e 6fc23c a9e04a dcf46e f7ffb0',
    moss='14251f 1c3a27 2a5630 41773a 63993f 8fbd4b bfdc67 e6f49a',
    white='3a3a66 5f6796 8f9dc4 bccbe3 e2ecf6 ffffff',
    pink='4a1546 7f2160 b93a78 e8608e ff8fa8 ffbfc4 ffe6e0').items()}
for _k, _v in tiles.PALETTES.items(): RAMP.setdefault(_k, hexes(_v))     # moss, gold and bone keep the creature versions above
LIB = {}


def h2(a, b, seed=0):
    n = (np.asarray(a).astype(np.int64) * 374761393 + np.asarray(b).astype(np.int64) * 668265263 + seed * 1274126177) & 0xffffffff
    n = ((n ^ (n >> 13)) * 1274126177) & 0xffffffff
    return ((n ^ (n >> 16)) & 0xffff) / 65535


DROPS = {8: (3, 1, 0, 0, 0, 0, 1, 3), 6: (2, 1, 0, 0, 1, 2), 10: (4, 2, 1, 0, 0, 0, 0, 1, 2, 4)}


def cells(px, py, w, h, drop):
    """Overlapping rows with a shaped lower edge. Returns shade and per-cell noise."""
    drop = np.array(drop)
    row, ly = py // h, py % h
    x = (px + (row % 2) * (w // 2)) % w
    under = ly >= h - drop[x]
    r = row + under
    y = np.where(under, ly - h, ly)
    x = (px + (r % 2) * (w // 2)) % w
    c = (px + (r % 2) * (w // 2)) // w
    reach = h - 1 - drop[x] - y
    s = np.where(reach == 0, -2.0, 0.)
    s = np.where((reach == 1) & (x > 0) & (x < w - 1), 1.0, s)
    s = np.where((reach == 2) & (x > 1) & (x < w // 2), .5, s)
    return s, c, r


def scales(px, py, w=8, h=5, seed=0):
    s, c, r = cells(px, py, w, h, DROPS[w])
    return s, h2(c, r, seed)


def fur(px, py, seed=0, w=6, h=7):
    """Pointed clumps hanging towards +py, with a stray strand or two in each."""
    j = (h2(px // w, py // (h * 3), seed) * 3).astype(int)
    drop = [abs(i - (w - 1) / 2) for i in range(w)]
    drop = np.round(np.array(drop) - min(drop)).astype(int)
    s, c, r = cells(px, py + j, w, h, drop)
    n = h2(c, r, seed)
    strand = h2(px, (py + (h2(px, 0, seed) * 6).astype(int)) // 5, seed + 5)
    return np.where(s < 0, -1.1, s * .8) + np.where(strand > .88, .6, np.where(strand < .08, -.5, 0)) + np.where(n > .87, .55, np.where(n < .12, -.45, 0))


def speck(q, seed=0, w=3, h=2, hi=.88, lo=.1):
    n = h2(q['px'] // w, q['py'] // h, seed)
    return np.where(n > hi, .8, np.where(n < lo, -.6, 0))


def step(ramp, v, q, dither=.18):
    if ramp not in RAMP: raise KeyError(f"No colour ramp '{ramp}'. Available: {', '.join(sorted(RAMP))}")
    r = RAMP[ramp]
    v = np.broadcast_to(v, q['px'].shape) + ((q['px'] + q['py']) % 2 - .5) * dither
    return r[np.clip(np.round(v).astype(int), 0, len(r) - 1)]


def pick(cond, a, b):
    return np.where(np.asarray(cond)[:, None], a, b)


def paint(S, charts, ao, D, mats):
    H, W = S['ch'].shape
    out, em = np.zeros((H, W, 3)), np.zeros((H, W))
    lib = {**LIB, **mats}
    # Sort the texels by chart once. Masking the whole picture for every chart is what makes paint slow.
    flat = S['ch'].ravel(); order = np.argsort(flat, kind='stable'); at = np.searchsorted(flat[order], np.arange(len(charts) + 1))
    for c, info in enumerate(charts):
        if at[c] == at[c + 1]:
            continue
        m = np.unravel_index(order[at[c]:at[c + 1]], (H, W))
        q = {k: S[k][m] for k in ('px', 'py', 'a', 't', 'pos', 'n', 'edge')}
        q['ao'] = ao[m]
        q['info'], q['c'], q['D'] = info, c, D
        q['x'], q['y'], q['z'] = q['pos'].T
        q['shade'] = -2.6 * (1 - q['ao']) ** 1.15 + .55 * q['n'][:, 2]
        r = lib[info['mat']](q)
        if isinstance(r, tuple):
            out[m], em[m] = r
        else:
            out[m] = r
    return out, em


def simple(ramp, base, dt=0, sp=.5, ed=.7, dither=.15, shade=.8, a2=0):
    """Plain ramp material: base step, change along the length, specks, lit edges."""
    def f(q):
        v = base + dt * q['t'] + shade * q['shade'] + sp * speck(q, q['c']) + ed * np.maximum(q['edge'], 0) + a2 * np.abs(q['a'])
        return step(ramp, v, q, dither)
    return f


def furry(ramp, base, dt=0, amp=.75, shade=1.0, w=6, h=7, dither=.13):
    def f(q):
        v = base + dt * q['t'] + shade * q['shade'] + amp * fur(q['px'], q['py'], q['c'], w, h)
        return step(ramp, v, q, dither)
    return f


def eye_art(ramp, hue=5.4, pupil='slit', lash=.80, glint=1, ring=1):
    """Dark rim, glowing iris brighter at the floor, square glints. Emissive on iris and glints."""
    F = RAMP[ramp]
    def f(q):
        hx, hy = q['info']['half']
        A, B = hx * q['D'], hy * q['D']
        i, j = q['px'] + .5, q['py'] + .5
        R = min(A, B)
        r = np.sqrt((i / (A * .84)) ** 2 + (j / (B * .90)) ** 2)
        col = np.tile(RAMP['ink'][0], (len(i), 1)); em = np.zeros(len(i))
        v = hue - 2.6 * j / B - np.where(r > .80, 1.6, 0)
        v = np.round(v + ((q['px'] + q['py']) % 2 - .5) * .5).astype(int)
        iris = r < 1
        col[iris] = F[np.clip(v, 1, len(F) - 1)[iris]]; em[iris] = 1
        if ring:
            k = (r >= 1) & (r < 1.13); col[k] = F[1]; em[k] = .2
        if pupil == 'slit': pu = np.abs(i) < .21 * A * np.sqrt(np.clip(1 - (j / (.86 * B)) ** 2, 0, 1))
        elif pupil == 'bar': pu = (np.abs(j) < .30 * B) & (np.abs(i) < .62 * A)
        else: pu = (i / (.46 * A)) ** 2 + (j / (.52 * B)) ** 2 < 1
        pu &= iris; col[pu] = RAMP['ink'][0]; em[pu] = 0
        lid = j > lash * B - .10 * i
        col[lid] = RAMP['ink'][0]; em[lid] = 0
        g = max(2, round(R * .34)); gx, gy = -round(.50 * A), round(.12 * B)
        w = (q['px'] >= gx) & (q['px'] < gx + g) & (q['py'] >= gy) & (q['py'] < gy + g + (g > 2))
        col[w] = 1; em[w] = .8
        g2 = max(1, round(R * .17)); gx, gy = round(.26 * A), -round(.50 * B)
        w = (q['px'] >= gx) & (q['px'] < gx + g2) & (q['py'] >= gy) & (q['py'] < gy + g2)
        col[w] = F[-1]; em[w] = .8
        return col, em
    return f


def lid_art(ramp, base):
    """Closed eye: skin colour with one curved lash line."""
    def f(q):
        hx, hy = q['info'].get('half', (.3, .3))
        c = step(ramp, base + .8 * q['t'] * (q['info'].get('half') is not None), q, .1)
        i, j = (q['px'] + .5) / (hx * q['D']), (q['py'] + .5) / (hy * q['D'])
        line = (np.abs(j + .38 - .42 * i * i) < .14) & (np.abs(i) < .84)
        c[line] = RAMP['ink'][0]
        return c
    return f


LIB.update(socket=lambda q: step('ink', .6 + .5 * np.maximum(q['edge'], 0), q, 0),
         claw=simple('bone', 2.7, 4.0, sp=0, shade=.7), tooth=simple('bone', 5, 2, sp=0, shade=.5),
         ink=simple('ink', 1.4, .6), nose=lambda q: step('ink', 1.2 + q['shade'] * .4 + 2.6 * ((q['t'] > .3) & (q['a'] < -.15) & (q['a'] > -.6)), q, 0),
         gum=simple('mouth', 1.4, 0), tongue=lambda q: step('mouth', 4.6 + .6 * q['shade'] - np.where(np.abs(q['a']) < .12, 1.0, 0) + .8 * q['t'], q, .13))


def tiled(ramp, pattern, lift=0., shade=1.):
    """Paint a surface with one pattern of the texture pack, in any ramp, with the creature's own shading on top."""
    v = getattr(tiles, pattern)()[::-1]
    return lambda q: step(ramp, v[q['py'] % tiles.N, q['px'] % tiles.N] + lift + shade * q['shade'], q, .13)
