"""Reusable skull, segmented limbs, torso, antlers, armor and trim."""

from contextlib import contextmanager

from kit import M, V, diamond, eyeform, octa, rot


@contextmanager
def place(m, o=(0, 0, 0), ang=(0, 0, 0), scale=(1, 1, 1)):
    z = m.xf.copy()
    if isinstance(scale, (int, float)):
        scale = (scale,) * 3
    m.xf = z @ M.Translation(V(o)) @ rot(ang).to_4x4() @ M.Diagonal((*scale, 1))
    try:
        yield
    finally:
        m.xf = z


sides = [(1, "L"), (-1, "R")]


def joint(m, name, p, parent="Body"):
    m.use(m.bone(name, p, parent))


# dark recess / lower / mid / highlight / crest / shoulder / rune / iris / belly
ember = "cherry rust ruby coral sun firePlate gem eye milk".split()
tide = "navy denim azure surf aether frostPlate azureGem eyeIce foam".split()
thorn = "forest pine scale_dark moss lime leafPlate leafGem eyeGreen cream".split()
kirin = "navy indigo iris amethyst wind stormPlate gem eye cloud".split()
moon = "navy night dusk moon snow moonPlate azureGem eyeIce frost".split()
solar = "root copper honey sand gold goldPlate gem eyeIce cream".split()
obs = "ink abyss coal slate lava nightPlate rubyGem eyeLava rust".split()
shield = [(0, -1), (0.86, -0.45), (0.99, 0.36), (0.58, 0.94), (-0.4, 0.94), (-1, 0.4), (-0.88, -0.34)]
skull = [(-0.4, -1), (0.4, -1), (1, -0.34), (1, 0.47), (0.57, 1), (-0.57, 1), (-1, 0.47), (-1, -0.34)]


def taper(m, a, b, c, r, colors, axis=(1, 0, 0), n=6):
    m.sweep([a, b, c], [r, r * 0.72, 0.013], colors, n, axis)


def blade(m, a, b, c, w, d, cols, axis=(1, 0, 0)):
    m.sweep(
        [a, b, V(b).lerp(V(c), 0.49), c],
        [(w * 0.48, d * 0.7), (w, d), (w * 0.66, d * 0.74), (0.014, 0.012)],
        cols,
        6,
        axis,
    )


def jewel(m, o, w, h, t, edge="gold", angle=0):
    with place(m, o, (angle, 0, 0)):
        m.plate((0, 0, 0), (w, 0, 0), (0, 0, h), diamond, 0.069, edge, "ink")
        m.plate((0, -0.055, 0), (w * 0.79, 0, 0), (0, 0, h * 0.79), diamond, 0.053, t, edge)


def mask(m, p, style):
    dark, low, mid, lit, crest, plate, rune, eye, bib = p
    m.loft(
        [
            (0, 0.04, -0.67, 0.61, 0.55),
            (0, 0, -0.45, 1, 0.79),
            (0, 0, -0.27, 1.14, 0.9),
            (0, 0, 0.36, 1.14, 0.9),
            (0, 0.04, 0.60, 0.99, 0.75),
            (0, 0.08, 0.76, 0.66, 0.53),
        ],
        [
            low,
            [mid, mid, low, low, dark, low, low, mid],
            [mid, low, mid, mid, low, mid, mid, low],
            [lit, mid, lit, mid, mid, mid, lit, mid],
            [lit, lit, mid, lit, mid, lit, mid, lit],
        ],
        skull,
        (dark, lit),
    )
    for s, side in sides:
        with place(m, scale=(s, 1, 1)):
            m.plate(
                (0.799, -0.607, 0.013),
                (0.355, 0.308, 0.05),
                (0, 0, 0.39),
                eyeform,
                0.045,
                eye,
                dark,
                taper=1,
            )
            m.sweep(
                [
                    (0.39, -0.86, 0.25),
                    (0.696, -0.707, 0.423),
                    (1.041, -0.42, 0.53),
                    (1.23, -0.08, 0.59),
                    (1.41, 0.31, 0.83),
                ],
                [(0.096, 0.08), (0.16, 0.157), (0.175, 0.157), (0.116, 0.14), 0.011],
                [lit, lit, crest, lit],
                6,
                axis=(0, 0, 1),
            )
            m.sweep(
                [
                    (0.55, -0.79, -0.263),
                    (0.97, -0.49, -0.30),
                    (1.19, -0.19, -0.17),
                    (1.25, 0.32, 0.12),
                ],
                [0.074, 0.108, 0.087, 0.019],
                [lit, crest, lit],
                6,
                axis=(0, 0, 1),
            )
            for j in range(3):
                m.plate(
                    (1.117, -0.12 + 0.148 * j, 0.114 + 0.057 * (j % 2)),
                    (0, 0.055, 0),
                    (0, 0, 0.059 if j != 1 else 0.104),
                    diamond,
                    0.06,
                    crest if j != 1 else "glint",
                    dark,
                )
            for i in range(2 if style != "wolf" else 4):
                blade(
                    m,
                    (0.80, 0.13, -0.245 - 0.10 * i),
                    (1.19 + 0.065 * i, 0.205, -0.13 - 0.19 * i),
                    (1.52 + 0.05 * i, 0.76, 0.17 - i * 0.365),
                    0.25,
                    0.18,
                    [low, lit if not i else mid, crest if not i else bib],
                    (0, 0, 1),
                )
    jewel(m, (0, -0.825, 0.451), 0.279, 0.373, rune, lit, -32)
    if style == "eagle":
        m.sweep(
            [
                (0, -0.52, -0.09),
                (0, -0.95, -0.08),
                (0, -1.35, -0.083),
                (0, -1.68, -0.24),
                (0, -1.74, -0.47),
                (0, -1.65, -0.73),
            ],
            [(0.41, 0.25), (0.57, 0.342), (0.42, 0.27), (0.27, 0.23), (0.16, 0.179), 0.013],
            ["copper", "amber", "gold", "spinelight", "claw"],
        )
        m.sweep(
            [(0, -0.56, -0.39), (0, -1.08, -0.469), (0, -1.49, -0.47), (0, -1.59, -0.52)],
            [(0.49, 0.276), (0.476, 0.191), (0.297, 0.14), 0.02],
            ["copper", "hornroot", "amber"],
        )
        return
    wolf = style in ("wolf", "deer", "horse")
    width = {"wolf": 0.73, "horse": 0.68, "deer": 0.62, "cat": 0.86}.get(style, 1)
    with place(m, scale=(width, 1.07 if wolf else 0.91 if style == "cat" else 1, 1)):
        m.loft(
            [
                (0, -1.04, -0.51, 0.602, 0.592),
                (0, -1.02, -0.285, 0.71, 0.69),
                (0, -1.01, -0.073, 0.70, 0.68),
                (0, -0.916, 0.089, 0.554, 0.57),
            ],
            [bib if wolf or style == "cat" else low, bib if style in ("cat", "wolf") else mid, lit],
        )
        m.loft(
            [
                (0, -1.02, -0.60, 0.59, 0.61),
                (0, -1.018, -0.51, 0.622, 0.64),
                (0, -0.924, -0.37, 0.69, 0.551),
            ],
            "ink",
        )
        m.loft(
            [
                (0, -0.94, -0.78, 0.48, 0.48),
                (0, -0.97, -0.71, 0.588, 0.612),
                (0, -0.996, -0.588, 0.63, 0.65),
                (0, -0.956, -0.543, 0.59, 0.57),
            ],
            [bib, bib, low],
        )
        if wolf or style == "cat":
            m.loft(
                [
                    (0, -1.57, -0.331, 0.13, 0.12),
                    (0, -1.647, -0.14, 0.356, 0.165),
                    (0, -1.61, 0.038, 0.387, 0.157),
                    (0, -1.56, 0.079, 0.285, 0.133),
                ],
                ["ink", dark, "steel"],
            )
        for s, side in sides:
            with place(m, scale=(s, 1, 1)):
                if style == "wyrm":
                    m.plate(
                        (0.32, -1.576, 0.008),
                        (0.156, 0, 0),
                        (0, 0.084, 0.109),
                        octa,
                        0.029,
                        "lava",
                        "ink",
                    )
                    m.plate(
                        (0.32, -1.59, 0.024),
                        (0.109, 0, 0),
                        (0, 0.051, 0.062),
                        octa,
                        0.032,
                        "ink",
                        "ink",
                    )
                elif not (wolf or style == "cat"):
                    m.plate(
                        (0.32, -1.576, 0.008),
                        (0.162, 0, 0),
                        (0, 0.084, 0.104),
                        octa,
                        0.026,
                        "vent",
                        mid,
                    )
                if style not in ("deer", "horse"):
                    taper(
                        m,
                        (0.561, -1.525, -0.374),
                        (0.582, -1.546, -0.521),
                        (0.541, -1.499, -0.94 if style == "cat" else -0.785),
                        0.123,
                        ["milk", "glint"],
                    )
                if style in ("cat", "wolf"):
                    for j in range(3):
                        m.plate(
                            (0.544, -1.538, -0.265 + 0.066 * j),
                            (0.033, 0.032, 0),
                            (0, 0, 0.034),
                            diamond,
                            0.053,
                            low,
                            dark,
                        )


def ear(m, style, inner, base):
    if style == "cat":
        m.loft(
            [
                (0.73, 0.14, 0.30, 0.39, 0.23),
                (0.955, 0.18, 0.63, 0.42, 0.22),
                (1.121, 0.224, 0.95, 0.32, 0.168),
                (1.245, 0.21, 1.135, 0.145, 0.098),
            ],
            [base, inner, base],
        )
    else:
        m.sweep(
            [
                (0.712, 0.15, 0.32),
                (0.99, 0.254, 0.69),
                (1.22, 0.324, 1.066),
                (1.33, 0.47, 1.582 if style == "wolf" else 1.25),
            ],
            [(0.314, 0.25), (0.398, 0.265), (0.252, 0.206), (0.021, 0.024)],
            [base, inner, base],
            7,
        )
        blade(
            m,
            (0.834, -0.011, 0.49),
            (1.016, -0.02, 0.813),
            (1.298, 0.293, 1.36 if style == "wolf" else 1.19),
            0.262,
            0.082,
            [base, "gold" if style == "deer" else "ice", inner],
        )


def feet(m, p, h=1.65, sep=1.08, x=0.81, size=1, hoof=False, bird=False):
    dark, low, mid, lit, crest, plate, rune, eye, bib = p
    for s, side in sides:
        for hind in (0, 1):
            y = (-1 if not hind else 1) * sep + s * (0.17 if hind else 0.16)
            with place(m, (s * x, y, 0), scale=(size * s, size, 1)):
                nm = side + ("_Hind" if hind else "_Fore")
                joint(m, nm, (0, 0, h))
                knee = 0.34 if hind else 0.115
                ankle = 0.08 if hind else -0.28
                m.loft(
                    [
                        (0.14, ankle, 0.26, 0.249, 0.23),
                        (0.155, ankle, 0.465, 0.203 if hoof else 0.297, 0.239 if hoof else 0.32),
                        (0.13, knee, 0.48 * h, 0.191 if hoof else 0.32, 0.237 if hoof else 0.331),
                        (0.09, knee * 0.8, 0.62 * h, 0.323, 0.35),
                        (
                            0.081,
                            -0.093,
                            0.818 * h,
                            0.512 if hind else 0.397,
                            0.553 if hind else 0.461,
                        ),
                        (-0.054, -0.015, 1.04 * h, 0.535 if hind else 0.444, 0.59 if hind else 0.449),
                        (-0.14, 0.007, 1.238 * h, 0.294, 0.345),
                        (-0.19, 0.03, 1.29 * h, 0.17, 0.181),
                    ],
                    [dark, "hornroot" if bird and not hind else low, mid, low, mid, lit, mid],
                )
                m.plate(
                    (0.392, -0.037, 0.99 * h),
                    (0.07, 0.261, 0.021),
                    (-0.084, -0.04, 0.339),
                    shield,
                    0.154,
                    plate,
                    dark,
                )
                m.loft(
                    [
                        (0.146, ankle, 0.36, 0.261, 0.27),
                        (0.16, ankle, 0.422, 0.299, 0.321),
                        (0.145, ankle + 0.055, 0.56, 0.293, 0.326),
                        (0.14, ankle + 0.09, 0.625, 0.23, 0.269),
                    ],
                    [dark, "hornroot" if hoof else mid, "spinelight" if hoof else lit],
                )
                joint(m, nm + "Paw", (0.156, ankle, 0.386), nm)
                if hoof:
                    for j in [-1, 1]:
                        m.loft(
                            [
                                (0.147 + 0.17 * j, ankle - 0.122, 0, 0.168, 0.393),
                                (0.147 + 0.178 * j, ankle - 0.109, 0.103, 0.18, 0.387),
                                (0.147 + 0.108 * j, ankle, 0.33, 0.15, 0.271),
                                (0.147 + 0.1 * j, ankle, 0.4, 0.14, 0.23),
                            ],
                            [dark, "basalt", dark],
                        )
                else:
                    m.loft(
                        [
                            (0.15, ankle - 0.08, 0.044, 0.455, 0.46),
                            (0.15, ankle - 0.09, 0.171, 0.465, 0.495),
                            (0.15, ankle - 0.047, 0.344, 0.427, 0.46),
                            (0.15, ankle, 0.46, 0.3, 0.31),
                        ],
                        [dark, low, mid],
                    )
                    for j in [-1, 0, 1]:
                        xx = 0.153 + 0.282 * j
                        yy = ankle - 0.412 + 0.075 * abs(j)
                        m.loft(
                            [
                                (xx, yy, 0, 0.147, 0.22),
                                (xx, yy - 0.029, 0.165, 0.164, 0.256),
                                (xx, yy + 0.027, 0.275, 0.151, 0.205),
                                (xx, yy + 0.101, 0.341, 0.113, 0.153),
                            ],
                            [dark, mid if not bird or hind else "amber", lit if j else crest],
                        )
                        taper(
                            m,
                            (xx, yy - 0.135, 0.156),
                            (xx + j * 0.018, yy - 0.309, 0.168),
                            (xx + j * 0.041, yy - 0.5, 0.031),
                            0.131,
                            [
                                "hornroot" if bird and not hind else "milk",
                                "ink" if bird and not hind else "claw",
                            ],
                        )
    m.use("Body")


def body(m, p, h=1.65, r=1, sep=1.08):
    m.use("Body")
    m.body_pivot((0, 0, h))
    dark, low, mid, lit, crest, plate, rune, eye, bib = p
    path = [
        (0, y * sep, h + z * r)
        for y, z in [
            (-1.53, 0.09),
            (-1.14, 0.05),
            (-0.64, 0),
            (-0.09, -0.06),
            (0.49, -0.07),
            (1.05, 0),
            (1.49, -0.029),
            (1.727, -0.073),
        ]
    ]
    rad = [
        (x * r, y * r)
        for x, y in [
            (0.61, 0.658),
            (0.922, 1.019),
            (0.994, 1.014),
            (0.944, 0.909),
            (0.793, 0.821),
            (0.854, 0.872),
            (0.649, 0.679),
            (0.32, 0.436),
        ]
    ]
    m.sweep(
        path,
        rad,
        [
            [mid, low, lit if i % 2 else mid, mid, low, mid, low, bib, bib, bib, low, mid]
            for i in range(7)
        ],
        12,
    )
    for j in range(4):
        w = 0.65 - 0.078 * j
        m.plate(
            (0, -1.493 * sep + 0.032 * j, h + 0.488 - j * 0.27),
            (w, 0, 0),
            (0, -0.021, 0.246),
            shield,
            0.241,
            bib
            if p in (thorn, moon)
            else "belly"
            if p in (ember, solar, kirin)
            else "cinderBlade"
            if p == obs
            else lit,
            low,
        )


def head(m, loc, scale, ang, p, style):
    joint(m, "Head", loc)
    with place(m, loc, ang, scale):
        mask(m, p, style)


def arc(m, path, r, cols, base="Body", parent="Tail", n=10, axis=(1, 0, 0)):
    last = base
    ws = []
    for j, v in enumerate(path):
        if j % 3 == 0 and j < len(path) - 1:
            cur = parent + str(j // 3 + 1)
            m.bone(cur, v, last)
            last = cur
        ws.append(last)
    m.use(last)
    m.sweep(path, r, cols, n, axis, weights=ws)
    return ws


def greatneck(m, p, h, y, z, top):
    dark, low, mid, lit, crest, plate, rune, eye, bib = p
    m.sweep(
        [
            (0, -0.89, h),
            (0, -1.04, h + 0.48),
            (0, (y - 1.13) / 2, (h + z) / 2 + 0.25),
            (0, y + 0.17, z - 0.277),
            (0, y, z + 0.16),
        ],
        [(0.813, 0.803), (0.901, 0.802), (0.762, 0.686), (0.67, 0.588), (0.58, 0.487)],
        [low, mid, lit, mid],
        12,
    )
    for j in range(3):
        m.plate(
            (0, y - 0.392 + 0.067 * j, z - 0.414 - 0.299 * j),
            (0.455 + 0.055 * j, 0, 0),
            (0, -0.055, 0.273),
            shield,
            0.223,
            bib if j else top,
            low,
        )
    for s, side in sides:
        with place(m, scale=(s, 1, 1)):
            for j in range(5):
                m.leaf(
                    (0.44, y + 0.20 + j * 0.132, z - 0.159 - j * 0.236),
                    (1.12 - 0.032 * j, y + 0.853 + j * 0.235, z - 0.467 - j * 0.363),
                    0.306,
                    0.15,
                    top,
                    (0.85, -1, 0.08),
                    dark,
                )
