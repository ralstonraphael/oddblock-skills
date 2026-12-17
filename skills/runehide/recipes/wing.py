"""Crownkite. A sun bird with folded secondary feathers and open primaries."""

from mathutils import Vector
from parts import blade, jewel, mask, place

NAME = "Crownkite"
VIEW = (0.39, -1, 0.36)
POSE = {"L_Wing": (0, -12, 0), "R_Wing": (0, 12, 0), "Head": (0, 0, -15)}
COAT = "navy ocean teal aqua gold goldPlate gem eye cream".split()


def build(m):
    m.sweep(
        [(0, 0.22, 0.691), (0, 0.13, 1.172), (0, 0, 1.733), (0, -0.127, 2.18), (0, -0.305, 2.776)],
        [(0.526, 0.434), (0.887, 0.79), (1.063, 0.924), (0.983, 0.903), (0.566, 0.581)],
        ["navy", "denim", "azure", "teal"],
        n=12,
    )
    for j in range(3):
        m.plate(
            (0, -0.765 - j * 0.073, 1.182 + 0.357 * j),
            (0.465 + j * 0.109, 0, 0),
            (0, -0.13, 0.42),
            [(0, -1), (0.98, 0), (0.8, 0.84), (-0.8, 0.84), (-0.98, 0)],
            0.204,
            "sunBlade" if j == 1 else "goldPlate",
            "navy",
        )

    for side in m.twins():
        with m.part(side + "_Leg", (0.39, 0.154, 1.219)):
            m.sweep(
                [(0.365, 0.14, 1.347), (0.47, 0.063, 0.809), (0.483, -0.021, 0.335)],
                [0.368, 0.292, 0.22],
                ["denim", "amber"],
            )
            with m.part(side + "_Foot", (0.483, -0.021, 0.335)):
                m.ball((0.468, -0.144, 0.221), (0.391, 0.49, 0.221), "gold", n=10, rings=4)
                for i in (-1, 0, 1):
                    x = 0.478 + 0.229 * i
                    m.sweep(
                        [(x, -0.345, 0.207), (x, -0.598, 0.167), (x, -0.765 + 0.061 * abs(i), 0.04)],
                        [0.158, 0.141, 0.018],
                        ["amber", "navy"],
                        n=6,
                    )
        wing(m, side)
    with m.part("Tail", (0, 0.648, 1.375)):
        for i in range(-2, 3):
            m.leaf(
                (0, 0.58, 1.381),
                (i * 0.505, 2.615 - 0.351 * abs(i), 0.396 + 0.141 * abs(i)),
                0.367,
                0.123,
                "moonBlade" if i % 2 else "glacierBlade",
                (0, 0.56, 1),
                "navy",
            )

    with m.part("Head", (0, -0.375, 2.541)):
        with place(m, (0, -0.462, 2.795), (0, -3, 8), 0.831):
            mask(m, COAT, "eagle")
            for i in range(-2, 3):
                blade(
                    m,
                    (i * 0.231, -0.06, 0.514),
                    (i * 0.322, 0.097, 1.069),
                    (i * 0.579, 0.461, 1.925 - 0.287 * abs(i)),
                    0.241,
                    0.193,
                    ["copper", "amber", "gold"],
                )


def wing(m, side):
    wrist = Vector((1.912, -0.219, 2.511))
    with m.part(side + "_Wing", (0.707, 0.01, 1.87)):
        m.sweep(
            [(0.709, 0, 1.856), (1.381, -0.133, 2.249), wrist],
            [0.341, 0.369, 0.246],
            ["navy", "azure"],
            axis=(0, 1, 0),
        )
        for i in range(3):
            m.leaf(
                (0.805, -0.186, 1.739 + i * 0.174),
                (1.789 + 0.307 * i, 0.314, 0.823 + 0.222 * i),
                0.312,
                0.129,
                "sunBlade" if i == 1 else "glacierBlade",
                (0.41, -1, 0.076),
                "navy",
            )
        with m.part(side + "_Fan", wrist):
            for j in range(9):
                t = j / 8
                tip = Vector((2.751 + 1.339 * t, 0.52 - 0.596 * t, 0.554 + 3.286 * t))
                # Long primaries define the silhouette. Offset coverts toward the camera.
                m.leaf(
                    wrist,
                    tip,
                    0.354,
                    0.135,
                    "glacierBlade" if j < 6 else "sunBlade",
                    (0.213, -1, 0.12),
                    "navy",
                )
                m.leaf(
                    wrist - Vector((0.058, 0.103, 0)),
                    wrist.lerp(tip, 0.624) - Vector((0.09, 0.15, 0)),
                    0.322,
                    0.164,
                    "moonBlade",
                    (0.231, -1, 0.08),
                    "denim",
                )
            m.ball(wrist, (0.414, 0.284, 0.445), "teal", n=8, rings=4)
            jewel(m, wrist - Vector((0, 0.241, 0)), 0.314, 0.38, "gem", "gold")
