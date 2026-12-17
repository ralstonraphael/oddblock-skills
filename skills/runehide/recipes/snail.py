"""Morelune carries a small mushroom garden on a rolled shell."""

from math import cos, pi, sin, sqrt

from kit import octa
from parts import jewel, place

NAME = "Morelune"
VIEW = (1.18, -1, 0.39)
POSE = {
    "Neck": (10, 0, -11),
    "L_Feeler": (12, 5, -18),
    "R_Feeler": (-8, 0, 16),
    "Canopy": (-12, 0, 0),
    "Tail": (0, 0, 18),
}
RAMPS = {
    "copper": "9a4133 a34431 b75036 ba5132 c65c35",
    "honey": "ce5e25 e78226 f79c29 fdb448",
    "lime": "51a333 74c739 aced3e d5fa81",
    "jade": "089376 0da578 14b682 2eca98",
}
# Round pupils soften the face. A shared white glint ties it to the dragon.
PIXELS = {
    "eyeGreen": (
        {"x": "13122f", "v": "297569", "c": "42de9f", "g": "adff7e", "h": "fffff2"},
        [
            "xxxxxxxxxxxxxxxx",
            "xxxxxvvvvvvxxxxx",
            "xxxvvvvvvvvvvxxx",
            "xxvccxxxxxxccvxx",
            "xvcchhhhxxxxccvx",
            "xvcchhhhxxxxccvx",
            "xvcchhhhxxxxccvx",
            "xvcchhhhxxxxccvx",
            "xvccxxxxxxxxccvx",
            "xvccxxxxxxxxccvx",
            "xvcccxxxxxxgccvx",
            "xxvggggggggggvxx",
            "xxxvggggggggvxxx",
            "xxxxvvvvvvvvxxxx",
            "xxxxxxxxxxxxxxxx",
            "xxxxxxxxxxxxxxxx",
        ],
    )
}


def build(m):
    # The broad muscular foot stays planted. The tail swings level with the ground.
    m.body_pivot((0, 0.38, 0.4))
    m.loft(
        [
            (0, 0, 0.0, 0.85, 2.21),
            (0, 0, 0.17, 1.12, 2.43),
            (0, 0, 0.34, 1.15, 2.44),
            (0, 0, 0.59, 1, 2.22),
            (0, 0.21, 0.85, 0.85, 1.89),
        ],
        ["forest", "milk", "jade", "sea"],
    )
    with m.part("Tail", (0, 1.41, 0.4)):
        m.sweep(
            [
                (0, 1.4, 0.41),
                (0, 2.08, 0.39),
                (0.05, 2.71, 0.35),
                (0.22, 3.14, 0.44),
                (0.47, 3.53, 0.75),
            ],
            [(0.82, 0.4), (0.81, 0.37), (0.59, 0.33), (0.36, 0.26), 0.024],
            ["sea", "jade", "jade", "lime"],
            10,
        )
    for side in m.twins():
        for i in range(5):
            m.ball((1.025, -1.17 + 0.535 * i, 0.442), (0.125, 0.19, 0.117), "mint", n=7, rings=4)
    with m.part("Neck", (0, -1.55, 0.55)):
        m.sweep(
            [(0, -1.55, 0.45), (0, -1.82, 0.86), (0, -1.93, 1.41), (0, -2.06, 1.99)],
            [(0.78, 0.75), (0.91, 0.8), (0.77, 0.74), (0.75, 0.68)],
            ["sea", "jade", "aqua"],
            10,
        )
        for i in range(3):
            m.ball(
                (0, -2.39 - 0.087 * i, 0.705 + 0.29 * i),
                (0.541 - 0.036 * i, 0.23, 0.28),
                "cream",
                n=10,
                rings=4,
            )
        pivot = (0, -2.05, 1.953)
        with m.part("Head", pivot), place(m, pivot, (0, 0, 22)):
            face(m)
    with m.part("Shell", (0, 0.613, 0.8)):
        shell(m)
        # Grow the cap and its smaller sibling from the shell, never from the foot.
        with m.part("Canopy", (0.0, 0.655, 3.49)), place(m, (0, 0.655, 3.49), (-12, 7, 0)):
            mushroom(m)
        with place(m, (0.309, 1.509, 3.178), (-36, 13, 0), 0.58):
            mushroom(m)
        for side in m.twins():
            for j in range(3):
                m.leaf(
                    (0.29, 0.34 + 1.03 * j, 3.37 - 0.58 * j),
                    (0.86, 0.12 + 1.37 * j, 4.05 - 0.66 * j + (0.61 if j == 1 else 0)),
                    0.3,
                    0.165,
                    ["leaf", "bud", "lime"][j],
                    (0.67, -0.63, 0.4),
                    "forest",
                )


def face(m):
    # A wide cheek line and two tapered stalks replace the usual predatory brow.
    m.loft(
        [
            (0, 0, -0.63, 0.57, 0.56),
            (0, -0.05, -0.41, 0.99, 0.705),
            (0, 0, -0.071, 1.119, 0.887),
            (0, 0.012, 0.391, 1.015, 0.84),
            (0, 0.05, 0.612, 0.791, 0.72),
            (0, 0.061, 0.782, 0.424, 0.419),
        ],
        ["milk", "mint", "jade", "aqua", "mint"],
    )
    m.ball((0, -0.75, -0.24), (0.45, 0.215, 0.21), "cream", n=10, rings=5)
    m.sweep(
        [
            (-0.21, -0.941, -0.19),
            (-0.095, -0.962, -0.252),
            (0, -0.968, -0.272),
            (0.095, -0.962, -0.252),
            (0.21, -0.941, -0.19),
        ],
        [0.026, 0.034, 0.032, 0.034, 0.026],
        "ink",
        6,
        axis=(0, 0, 1),
    )
    for side in m.twins():
        m.plate(
            (0.694, -0.703, 0.070),
            (0.381, 0.271, 0),
            (0, 0, 0.399),
            octa,
            0.176,
            "eyeGreen",
            "deep",
            taper=1,
        )
        m.ball((0.991, -0.513, -0.241), (0.142, 0.106, 0.066), "blush", (0, 0, 34), n=8, rings=4)
        for j in range(2):
            m.leaf(
                (0.79, 0.12, -0.26 + 0.36 * j),
                (1.41, 0.64, 0.11 + 0.58 * j),
                0.312,
                0.151,
                ["leaf", "lime"][j],
                (0.42, -1, 0.22),
                "forest",
            )
        base = (0.512, 0.02, 0.49)
        with m.part(side + "_Feeler", base, tip=(0.912, -0.247, 1.556)):
            m.sweep(
                [base, (0.718, 0.074, 0.945), (0.914, -0.07, 1.356), (0.935, -0.26, 1.573)],
                [0.155, 0.103, 0.101, 0.139],
                ["jade", "forest", "fern"],
            )
            m.ball((0.935, -0.26, 1.599), (0.221, 0.233, 0.27), "gold", n=9, rings=5)
            m.ball((0.996, -0.439, 1.715), (0.067, 0.056, 0.079), "glint", n=6, rings=4)
    jewel(m, (0, -0.738, 0.396), 0.182, 0.238, "gem", "forest", -19)


def shell(m):
    # Build a round cross-section, then project a raised spiral onto both side walls.
    y, z = 0.78, 2.166
    m.sweep(
        [(-1.02, y, z), (-0.799, y, z), (0, y, z), (0.799, y, z), (1.02, y, z)],
        [1.26, 1.513, 1.673, 1.513, 1.26],
        ["copper", "honey", "honey", "copper"],
        16,
        axis=(0, 1, 0),
        caps=("root", "root"),
    )
    for side in m.twins():
        m.ball((0.98, y, z), (0.247, 1.251, 1.251), "copper", power=1, n=16, rings=10)
        # A dark edge separates the gold inlay from the warm shell.
        for trim in (False, True):
            path = []
            radii = []
            for i in range(36):
                t = i / 35
                a = t * 2.98 * pi + 0.44
                r = 0.177 + 1.069 * t
                x = 0.959 + 0.222 * sqrt(max(0, 1 - (r / 1.269) ** 2))
                path.append((x + (0.071 if trim else 0), y + r * cos(a), z + r * sin(a)))
                radii.append((0.07 + 0.072 * t) if trim else (0.112 + 0.098 * t))
            m.sweep(path, radii, "belly" if trim else "rust", 7)
        with place(m, (1.215, y, z), (0, 0, 90)):
            jewel(m, (0, 0, 0), 0.206, 0.238, "leafGem", "gold")


def mushroom(m):
    m.loft(
        [
            (0, 0, 0, 0.263, 0.26),
            (0, 0, 0.41, 0.238, 0.239),
            (0, 0, 0.704, 0.164, 0.16),
            (0, 0, 1.037, 0.24, 0.24),
        ],
        ["sand", "cream", "milk"],
    )
    m.loft(
        [
            (0, 0, 0.83, 0.26, 0.26),
            (0, 0, 0.904, 0.736, 0.72),
            (0, 0, 1.035, 0.793, 0.779),
            (0, 0, 1.36, 0.506, 0.5),
            (0, 0, 1.495, 0.219, 0.215),
        ],
        ["cream", "cherry", "coral", "rose"],
        cap=("milk", "coral"),
    )
    for j in range(7):
        with place(m, (0, 0, 0), (0, 0, 360 * j / 7)):
            m.ball((0, -0.665, 1.18), (0.153, 0.107, 0.13), "milk", (-39, 0, 0), n=8, rings=4)
    m.ball((0.027, -0.097, 1.482), (0.16, 0.132, 0.067), "cream", n=9, rings=4)
