#!/usr/bin/env python3
"""Draw the Beastforge pixel texture pack: 26 seamless 32 x 32 patterns in 12 palettes.

    python3 tiles.py OUT_DIR                      everything
    python3 tiles.py OUT_DIR --palette "0b0f2c 101f49 123a63 0f7a86 27ba92 9cf0b4 dcffd0" --name mine

Needs numpy and Pillow. Original Oddblock patterns, computed from the functions below.
"""
import argparse, json
from pathlib import Path
import numpy as np
N = 32
Y, X = np.mgrid[0:N, 0:N]
PALETTES = dict(
    moss='10231d 183a2a 22563a 367a43 58a04a 8cc65a c4e67c f0fbb8', jade='0b0f2c 123a63 11587a 0f8186 18a88f 48cf97 9cf0b4 dcffd0',
    ocean='0a1030 12275a 184a86 1f74ae 2ea3cb 62cfdc a8eee6 eafff4', frost='1f2a56 35508c 5580ba 80acd8 a9d0ea cfe8f4 ecf8fb ffffff',
    lava='1c0a1c 4a0f22 8c1c1c cf3b0c f56a10 ff9e24 ffd35a fff6c4', ember='1e1026 47193a 7e2a40 b84a3c e07a3e f5ab55 fcd98a fff5d0',
    gold='33163a 6d2b41 a04a3a cd7440 eb9f4b fbc365 ffe08c fffbe0', bone='35203f 65394a 966354 c08f68 dfb988 f3d9ae fdefcf fffdf0',
    rock='120d18 241a28 3a2b38 56424a 77605f 9c8578 c4ae96 ebdcc0', iron='0b0c16 191b2b 2b3044 434b62 667188 94a1b0 c9d4d8 f7fcf8',
    violet='140a2c 2a1450 4a2382 7038b4 9a5bda c088f2 e2baff faeaff', candy='4a1546 7f2160 b93a78 e8608e ff8fa8 ffbfc4 ffe2de fffaf4')


def rnd(a, b, s=0):
    """Same number for the same cell every time, 0 to 1."""
    n = (np.asarray(a).astype(np.int64) * 92821 + np.asarray(b).astype(np.int64) * 68917 + s * 283923481) & 0xffffffff; n = n.astype(np.uint64)
    n = ((n ^ (n >> 15)) * 2246822519) & 0xffffffff; n = ((n ^ (n >> 13)) * 3266489917) & 0xffffffff
    return ((n ^ (n >> 16)) & 0xffff) / 65535


def speck(w, h, s, hi=.86, lo=.12): n = rnd(X // w, Y // h, s); return np.where(n > hi, 1., np.where(n < lo, -1., 0))


def cells(k, s, jitter=.8):
    """Wrapping cell pattern: distance to the nearest and second nearest centre, and the cell number."""
    g = N / k; d1 = np.full((N, N), 99.); d2 = d1.copy(); who = np.zeros((N, N), int); dx = dy = np.zeros((N, N))
    for i in range(k):
        for j in range(k):
            cx, cy = ((i + .5 + (rnd(i, j, s) - .5) * jitter + .5 * (j % 2)) * g) % N, (j + .5 + (rnd(i, j, s + 1) - .5) * jitter) * g
            ax, ay = (X + .5 - cx + N / 2) % N - N / 2, (Y + .5 - cy + N / 2) % N - N / 2; d = np.hypot(ax, ay); near = d < d1
            d2 = np.where(near, d1, np.minimum(d2, d)); who = np.where(near, i * 31 + j, who); dx, dy = np.where(near, ax, dx), np.where(near, ay, dy); d1 = np.where(near, d, d1)
    return d1, d2, who, dx, dy


def lap(w, h, shape, s, lit=1.):
    """Overlapping rows whose lower edge follows `shape`: scales, feathers, tufts."""
    drop = np.array(shape); Y = N - 1 - globals()['Y']; r = Y // h; y = Y % h; x = (X + (r % 2) * (w // 2)) % w; under = y < drop[x]; r = np.where(under, r - 1, r); y = np.where(under, y + h, y)
    x = (X + (r % 2) * (w // 2)) % w; c = ((X + (r % 2) * (w // 2)) % N) // w; e = y - drop[x]; r = r % (N // h)
    return np.where(e == 0, lit * 1.4, np.where(e == 1, lit * .5, 0)) - np.where(e >= h - 1, 1.6, 0) - e / h * .8 + (rnd(c, r, s) - .5) * 1.3, x, e, c, r


def scales(): return 3.6 + lap(8, 8, (3, 1, 0, 0, 0, 0, 1, 3), 1)[0]
def fine_scales(): return 3.6 + lap(4, 4, (1, 0, 0, 1), 2)[0]
def big_scales():
    v, x, e, c, r = lap(16, 16, (7, 5, 3, 2, 1, 1, 0, 0, 0, 0, 1, 1, 2, 3, 5, 7), 3); return 3.6 + v + .8 * ((x == 7) & (e > 3)) + .5 * speck(2, 2, 3)
def armour():
    v, x, e, c, r = lap(16, 8, (3, 2, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 2, 3), 4, 1.3); return 3.4 + v - 1.2 * (x == 0)
def fur():
    v, x, e, c, r = lap(8, 8, (6, 4, 2, 0, 1, 3, 5, 7), 5, .8); return 3.7 + v + .7 * (rnd(X, Y // 4, 6) > .8) - .5 * (rnd(X, Y // 4, 6) < .15)
def long_fur():
    v, x, e, c, r = lap(8, 16, (9, 6, 3, 0, 2, 5, 8, 11), 7, .9); return 3.6 + v + .8 * (rnd(X, Y // 8, 8) > .78) - .6 * (rnd(X, Y // 8, 8) < .2)
def feathers():
    v, x, e, c, r = lap(16, 16, (8, 6, 4, 3, 2, 1, 0, 0, 0, 0, 1, 2, 3, 4, 6, 8), 9); return 3.6 + v + 1.1 * ((x == 7) | (x == 8)) - .7 * (((np.abs(x - 7.5).astype(int) + e) % 4) == 0)
def hide(): d, e, w, x, y = cells(6, 10); return 3.9 - 1.5 * (e - d < 1.1) + (rnd(w, 0, 1) - .5) * 1.2 + .4 * (y < -1)
def wrinkles(): return 3.6 + 1.3 * np.sin((Y + 2.2 * np.sin(X * 2 * np.pi / 32) + np.sin(X * 6 * np.pi / 32 + 1)) * 2 * np.pi / 8) + .5 * speck(4, 1, 11)
def belly(): return 4.6 - .22 * (Y % 8) - 1.6 * (Y % 8 == 7) + .8 * (Y % 8 == 0) + .5 * speck(4, 1, 12)
def rings(): k = (Y + (np.abs(X % 32 - 16) // 6)) % 8; return 3.4 + .28 * k - 1.8 * (k == 0) + .9 * (k == 7) + .5 * speck(1, 4, 13)
def spots(): d, e, w, x, y = cells(4, 14); r = 2.2 + 1.4 * rnd(w, 1, 2); return 4.6 + .4 * speck(3, 2, 15) - 2.4 * (d < r) - .7 * ((d >= r) & (d < r + 1)) + .7 * (d < r - 1.8)
def stripes(): k = (X + np.round(3 * np.sin(Y * 2 * np.pi / 32) + 1.4 * np.sin(Y * 6 * np.pi / 32))) % 16; return 4.7 - 2.6 * (k < 6) + .6 * (k == 6) - .5 * (k == 0) + .5 * speck(2, 4, 16)
def rosettes(): d, e, w, x, y = cells(3, 17, .6); a = np.arctan2(y, x); ring = (d > 2.4) & (d < 4.5) & (np.sin(a * 3 + w) > -.55); return 4.6 - 2.8 * ring - .8 * (d <= 2.4) + .4 * speck(2, 2, 18)
def shell(): d, e, w, x, y = cells(3, 19, .5); g = e - d; return 3.2 - 2.4 * (g < 1.2) + 1.3 * ((g >= 1.2) & (g < 2.6)) - .8 * (d < 2.2) + .5 * speck(2, 2, 20)
def cracks(): d, e, w, x, y = cells(3, 21, .9); g = e - d; return np.where(g < 1.5, 6.2 - .6 * g, 1.7 + (rnd(w, 3, 3) - .5) * 1.2 + .5 * speck(3, 2, 22) + .9 * ((g < 2.6)))
def stone(): d, e, w, x, y = cells(4, 23, .9); return 3.3 + (rnd(w, 4, 4) - .5) * 2.2 - 1.5 * (e - d < 1.) + .7 * (y < -2.4) + .5 * speck(2, 1, 24)
def crystal(): d, e, w, x, y = cells(4, 25, 1.); f = np.round((np.arctan2(y, x) + 3.2) / 1.05); return 3.8 + (rnd(w, f, 5) - .5) * 3.4 + 1.6 * (e - d < .9)
def ice(): k = (X * 1 + Y * 1) % 32; return 4.7 + 1.4 * np.isin(k, (4, 5, 6, 9)) - .9 * np.isin(k, (18, 19)) + (rnd(X // 8, Y // 8, 26) - .5) * 1. + .5 * speck(3, 1, 27)
def bark(): w = (X + np.round(1.6 * np.sin(Y * 2 * np.pi / 32))) % 8; return 3.2 + .9 * (w == 1) + .5 * (w == 2) - 1.9 * (w == 0) - .6 * (w == 7) + .8 * (rnd(X, Y // 8, 28) > .8) - 1. * (rnd(X // 2, Y // 4, 29) < .12)
def leaves(): d, e, w, x, y = cells(5, 30); return 3.3 + (rnd(w, 5, 6) - .5) * 2.6 - 1.1 * (e - d < .9) + 1.2 * ((np.abs(x + y) < 1) & (d < 3)) + .5 * (y < -1.5)
def slime(): d, e, w, x, y = cells(4, 31); r = 1.6 + 1.9 * rnd(w, 6, 7); b = np.abs(d - r) < .7; return 3.7 + .7 * np.sin((X + Y) * 2 * np.pi / 32) + 1.3 * b - .5 * (d < r - .7) + 2.2 * ((x < 0) & (y < 0) & (np.abs(d - r + 1.3) < .6))
def plates():
    x, y = X % 16, Y % 16; edge = (x == 0) | (y == 0); rivet = np.isin(x, (2, 3, 13, 14)) & np.isin(y, (2, 3, 13, 14)); return 3.2 - 2.2 * edge + 1. * ((x == 1) | (y == 1)) - .8 * ((x == 15) | (y == 15)) + 1.7 * rivet - 1.1 * (np.isin(x, (3, 14)) & np.isin(y, (3, 14))) + .5 * speck(4, 1, 32) * ~edge
def web(): u = X % 16; k = (Y + np.abs(u - 8)) % 16; return 3.2 + .1 * (Y % 16) - 2. * (u == 0) + .9 * np.isin(u, (1, 15)) - 1.4 * (k == 0) + .5 * speck(2, 2, 33)
def studs(): x, y = X % 8, Y % 8; i = (x > 0) & (y > 0) & (x < 7) & (y < 7); return 2.9 + 1. * i + .9 * (i & ((y == 1) | (x == 1))) - .8 * (i & ((y == 6) | (x == 6))) + (rnd(X // 8, Y // 8, 34) - .5) * .9
def stars(): d, e, w, x, y = cells(4, 35, 1.); b = rnd(w, 7, 8); c = ((np.abs(x) < .6) & (np.abs(y) < 1 + 2 * b)) | ((np.abs(y) < .6) & (np.abs(x) < 1 + 2 * b)); return 1.4 + .8 * np.sin(X * 2 * np.pi / 32) * np.cos(Y * 2 * np.pi / 32) + .5 * speck(3, 3, 36) + 5.4 * c


PATTERNS = [scales, fine_scales, big_scales, armour, fur, long_fur, feathers, hide, wrinkles, belly, rings, spots, stripes, rosettes, shell, cracks, stone, crystal, ice, bark, leaves, slime, plates, web, studs, stars]


def tile(f, ramp, dither=.16):
    v = f() + ((X + Y) % 2 - .5) * dither
    return ramp[np.clip(np.round(v), 0, len(ramp) - 1).astype(int)]


def main():
    from PIL import Image
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); a.add_argument('out', type=Path); a.add_argument('--palette', help='six to ten hex colours, dark to light'); a.add_argument('--name', default='custom'); a = a.parse_args()
    pal = {a.name: a.palette} if a.palette else PALETTES; a.out.mkdir(parents=True, exist_ok=True); big = []
    cols = 13; rows = -(-len(PATTERNS) // cols)
    for name, text in pal.items():
        ramp = np.array([[int(h[i:i + 2], 16) for i in (0, 2, 4)] for h in text.replace('#', '').split()], np.uint8); d = a.out / name; d.mkdir(exist_ok=True); sheet = np.zeros((rows * N, cols * N, 3), np.uint8)
        for i, f in enumerate(PATTERNS):
            t = tile(f, ramp); Image.fromarray(t).save(d / f'{f.__name__}.png', optimize=True); r, c = divmod(i, cols); sheet[r * N:r * N + N, c * N:c * N + N] = t
        Image.fromarray(sheet).save(a.out / f'{name}_sheet.png', optimize=True); big.append(sheet)
    (a.out / 'index.json').write_text(json.dumps(dict(tile=N, columns=cols, patterns=[f.__name__ for f in PATTERNS], palettes={k: v.split() for k, v in pal.items()}), indent=1))
    print(len(pal) * len(PATTERNS), 'tiles in', a.out)


if __name__ == '__main__': main()
