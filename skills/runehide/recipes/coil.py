"""Lunasilk Viper. A moon moth's eyespots spread across a cobra hood."""

from math import cos, pi, radians, sin

from kit import diamond, octa
from parts import mask, place, shield

NAME = "LunasilkViper"
VIEW = (0.36, -1, 0.32)
POSE = {
    "Neck_01": (5, 0, -3),
    "Head": (0, -6, 3),
    "Tail_09": (0, 8, 5),
    "Hood_L": (0, 0, -11),
    "Hood_R": (0, 0, 11),
}
FACE = "navy iris amethyst rose blush stormPlate gem eye milk".split()
RAMPS = {
    "vent": "250c38 381c47 73264c e74a89 ff7cb2",
    "amethyst": "a22478 ba2984 cc3c92 e7559f f668ad",
    "phoenixVane": "30113b 64195e 983090 d8408c f75990 ff8c9b ffd385 fff5bc",
}


def build(m):
    # Two chains branch from the coiled base. Lifting the head leaves the coil planted.
    m.ball((0, 0.24, 1.15), (0.72, 0.8, 0.66), "iris")
    neck = [
        (0, 0.24, 1.12),
        (0, 0.21, 1.67),
        (0, 0.16, 2.18),
        (0, 0.07, 2.7),
        (0, -0.08, 3.15),
        (0, -0.32, 3.5),
        (0, -0.64, 3.74),
    ]
    owners = m.chain("Neck", neck, [0.61, 0.67, 0.67, 0.61, 0.54, 0.5, 0.44], "iris", n=12)
    for i in range(1, 5):
        _, y, z = neck[i]
        with m.bind(owners[i]):
            m.plate((0, y - 0.49, z), (0.52, 0, 0), (0, -0.08, 0.36), shield, 0.22, "belly", "copper")
    # A plated spine follows the neck joints on the reverse side.
    for i in range(1, 6):
        _, y, z = neck[i]
        with m.bind(owners[i]):
            m.leaf(
                (0, y + 0.43, z + 0.1),
                (0, y + 0.93, z - 0.5),
                0.31,
                0.15,
                "phoenixVane",
                (0, 1, 1),
                "navy",
            )
    hood(m, owners[4])
    with m.part("Head", neck[-1], parent=owners[-1], tip=(0, -1.6, 3.74)):
        with place(m, neck[-1], (0, -3, 10)):
            mask(m, FACE, "sea")
            for side in m.twins():
                # The fork is fixed to the jaw. Each feathery antenna pivots independently.
                m.sweep(
                    [(0, -1.57, -0.54), (0.04, -1.9, -0.6), (0.18, -2.19, -0.69)],
                    [0.045, 0.04, 0.01],
                    "rose",
                )
                with m.part("Antenna_" + side, (0.4, 0.06, 0.5), tip=(0.79, 0.1, 1.61)):
                    m.sweep(
                        [
                            (0.4, 0.06, 0.5),
                            (0.54, 0.06, 1.03),
                            (0.77, 0.12, 1.61),
                            (1.11, 0.16, 1.94),
                        ],
                        [0.12, 0.085, 0.068, 0.05],
                        ["navy", "iris", "gold"],
                    )
                    for i in range(4):
                        x, z = 0.48 + 0.095 * i, 0.84 + 0.217 * i
                        m.leaf(
                            (x, 0.08, z),
                            (x + 0.43, 0.09, z + 0.1),
                            0.098,
                            0.08,
                            "blush",
                            edge="berry",
                        )
                    m.ball((1.11, 0.16, 1.94), (0.11, 0.12, 0.14), "gold", n=8, rings=4)
    tail(m)


def hood(m, owner):
    # The moth pattern and the rigid hood share the same hinge, including the thin crescent.
    upper = [
        (-1, -0.7),
        (-0.32, -1),
        (0.43, -0.84),
        (0.87, -0.32),
        (1, 0.55),
        (0.86, 1),
        (0.24, 0.88),
        (-0.39, 0.52),
        (-0.91, -0.23),
    ]
    lower = [
        (-1, -0.1),
        (-0.7, -0.67),
        (0.2, -1),
        (0.73, -0.94),
        (1, -0.37),
        (0.89, 0.44),
        (0.15, 1),
        (-0.91, 0.66),
    ]
    for side in m.twins():
        with m.part("Hood_" + side, (0.4, 0.04, 3), parent=owner, tip=(2.5, 0.58, 4.1)):
            with place(m, (0.26, 0.2, 3), (0, 0, 12)):
                m.plate(
                    (1.6, 0.08, 0.77),
                    (1.73, 0, 0),
                    (0, 0, 1.46),
                    upper,
                    0.22,
                    "phoenixVane",
                    "navy",
                    "phoenixVane",
                )
                m.plate(
                    (1.04, 0.04, -0.45),
                    (1.37, 0, -0.17),
                    (0, 0, 0.94),
                    lower,
                    0.23,
                    "stormBlade",
                    "navy",
                    "stormBlade",
                )
                m.sweep(
                    [(1.59, 0, -0.51), (2.19, 0.03, -1.07), (2.45, 0.05, -1.56), (2.53, 0.13, -2.01)],
                    [0.24, 0.22, 0.13, 0.01],
                    ["navy", "berry", "gold"],
                )
                m.sweep(
                    [
                        (0.36, 0.06, 0.77),
                        (1.07, 0.06, 1.53),
                        (2.07, 0.06, 2.01),
                        (3.06, 0.06, 2.13),
                        (3.52, 0.06, 2.38),
                    ],
                    [0.113, 0.15, 0.149, 0.091, 0.01],
                    ["berry", "rose", "blush", "gold"],
                    axis=(0, 1, 0),
                )
                for i in range(3):
                    m.leaf(
                        (0.13, -0.15, -0.12),
                        (1.2 + i * 0.45, -0.21, -1.29 + i * 0.25),
                        0.22,
                        0.13,
                        "stormBlade",
                        edge="iris",
                    )
                m.plate(
                    (2.11, 0.07, 1.03),
                    (0.55, 0, 0),
                    (0, 0, -0.62),
                    diamond,
                    0.104,
                    "stormPlate",
                    "rose",
                )
                m.plate((2.11, -0.13, 1.03), (0.67, 0, 0), (0, 0, 0.67), octa, 0.114, "navy", "gold")
                curve = [radians(t) for t in range(65, 296, 23)]
                path = [(2.13 + 0.39 * cos(a), -0.257, 1.04 + 0.438 * sin(a)) for a in curve]
                radius = [0.017 + 0.13 * sin(i * pi / (len(path) - 1)) for i in range(len(path))]
                m.sweep(path, radius, "gold", axis=(0, 1, 0))
                m.plate(
                    (2.26, -0.238, 1.04), (0.173, 0, 0), (0, 0, 0.233), diamond, 0.04, "glint", "rose"
                )


def tail(m):
    # One and a half turns, easing down to a floor coil. Keep the tip out in front.
    path, radii = [], []
    for i in range(25):
        a, r = radians(90 + 22.5 * i), 0.61 + 0.077 * i
        path.append((r * cos(a), r * sin(a), max(0.53, 1.3 - 0.05 * i)))
        radii.append(0.57 - 0.006 * max(i - 15, 0))
    path += [(1, -2.34, 0.51), (2.19, -2.15, 0.52), (3.12, -1.92, 0.71), (3.9, -1.66, 1.1)]
    radii += [0.44, 0.36, 0.26, 0.143]
    colors = [["iris", "amethyst", "iris", "indigo"][i % 4] for i in range(len(path) - 1)]
    owners = m.chain("Tail", path, radii, colors, n=12, axis=(0, 0, 1), stride=3)
    # Bind trim to its ring. Otherwise the ornament stays in space when the tail curls.
    for i in range(6, 25, 3):
        x, y, z = path[i]
        with m.bind(owners[i]):
            m.ball((x, y, z + radii[i] * 0.92), (0.163, 0.164, 0.141), "gold", n=8, rings=4)
    with m.bind(owners[-1]):
        m.ball(path[-1], (0.26, 0.25, 0.34), "gilt", n=8, rings=6)
        m.sweep(
            [path[-1], (4.05, -1.6, 1.44), (4.1, -1.53, 1.76), (4.03, -1.44, 2.17)],
            [0.12, 0.22, 0.16, 0.015],
            ["amber", "milk", "gold"],
        )
        m.leaf((4.03, -1.69, 1.44), (3.8, -1.71, 1.96), 0.12, 0.11, "rose", edge="berry")
