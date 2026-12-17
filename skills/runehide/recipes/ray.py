"""Tideweaver carries a pair of constellations across a single flexible mantle."""

from kit import diamond, eyeform
from parts import place

NAME = "Tideweaver"
VIEW = (0.264, -1, 0.746)
POSE = {
    "L_Fin": (0, -24, 0),
    "R_Fin": (0, 24, 0),
    "L_Tip": (0, -12, 0),
    "R_Tip": (0, 12, 0),
    "L_Lobe": (16, 0, 0),
    "R_Lobe": (16, 0, 0),
    "Tail_01": (7, -8, -11),
    "Tail_03": (-12, 6, 4),
}

# Each section holds span, front and rear edges, midplane height and half-thickness.
# Adjust these to change the sweep of the whole disc without separating the fins.
SECTIONS = [
    (0, -2.25, 2.75, 1.5, 1.04),
    (0.64, -2.18, 2.16, 1.51, 0.97),
    (1.25, -2.00, 1.69, 1.54, 0.77),
    (1.69, -1.68, 1.42, 1.52, 0.637),
    (2.3, -1.39, 1.29, 1.53, 0.497),
    (3.04, -0.91, 1.20, 1.68, 0.396),
    (3.78, -0.36, 1.29, 2.01, 0.306),
    (4.42, 0.13, 1.39, 2.53, 0.215),
    (4.89, 0.644, 1.423, 3.15, 0.135),
    (5.26, 1.21, 1.48, 3.84, 0.065),
    (5.39, 1.64, 1.69, 4.27, 0.025),
]
# The upper surface rises near the leading edge and trails off in a fine hem.
PROFILE = [
    (0, -0.02),
    (0.02, 0.33),
    (0.058, 0.57),
    (0.113, 0.75),
    (0.19, 0.89),
    (0.33, 0.99),
    (0.52, 0.924),
    (0.71, 0.713),
    (0.86, 0.44),
    (0.93, 0.285),
    (0.975, 0.19),
    (1, 0.06),
    (0.982, -0.06),
    (0.905, -0.28),
    (0.74, -0.54),
    (0.55, -0.79),
    (0.35, -0.99),
    (0.19, -0.92),
    (0.085, -0.73),
    (0.024, -0.41),
]
RAMPS = {
    "cobalt": "16367c 1e498f 2558ab 2865d4",
    "night": "10254b 132c59",
    "denim": "111f50 172a64 1b3876 1d4086",
    "azure": "164d87 1b6499 227ba9 279cca",
    "wave": "087f9b 08a6ae 22d2c7 67f9d3",
    "foam": "249cbe 5addda 7ff6e7 e4ffdd",
}
PIXELS = {
    # A patch of night sky. Dots preserve the underlying ramp.
    "night": (
        {"a": "69d8d6", "b": "2e6f9e", "c": "a5fdec"},
        [
            "................",
            ".......b........",
            "................",
            "..b.............",
            "............b...",
            "................",
            "................",
            ".....b..........",
            "....bcb.........",
            ".....b..........",
            "..............b.",
            "................",
            ".........a......",
            "..b.............",
            "................",
            "................",
        ],
    ),
    "eye": (
        {
            "x": "070d29",
            "s": "0f2d51",
            "c": "137e8c",
            "m": "46fbcc",
            "w": "ffffec",
            "g": "ffc23a",
            "a": "ff8b1d",
        },
        [
            "xxxxxxxxxxxxxxxx",
            "xxxxssssssssxxxx",
            "xxssccccccccssxx",
            "xscmwwwxxxxxcsmx",
            "xcmwwwwwxxxxxcxx",
            "xcmwwwwwxxxxcmcx",
            "xmcmwwwxxxxxcmcx",
            "xmcxxxxxxxxxcmcx",
            "xmmcxxxxxxxcmwcx",
            "xcmmcxxxxxcmmmcx",
            "xsggmcxxxcmgggsx",
            "xxagggmmmggggaxx",
            "xxxagggwwgggaxxx",
            "xxxxaaggggaaxxxx",
            "xxxxxxaaaaxxxxxx",
            "xxxxxxxxxxxxxxxx",
        ],
    ),
}


def build(m):
    with place(m, scale=0.94):
        mantle(m)


def mantle(m):
    m.body_pivot((0, 0, 1.5))
    # The same center ring serves both sides. No hard seam at the spine.
    center = section(m, SECTIONS[0])
    for side in m.twins():
        inner = m.bone(side + "_Fin", pivot(2))
        tip = m.bone(side + "_Tip", pivot(5), inner)
        a = center
        for i, row in enumerate(SECTIONS[1:], 1):
            m.use("Body" if i <= 2 else inner if i <= 5 else tip)
            b = section(m, row)
            m.join(a, b, skin(i))
            a = b
        m.cap(a, "glint")
        m.use("Body")
        with m.bind(inner):
            # If you change span or camber, move the star centers with the skin.
            star(m, (2.26, -0.117, 1.969), 0.508, 0.745, 0.13, -0.07)
        with m.bind(tip):
            star(m, (3.52, 0.41, 2.173), 0.206, 0.368, 0.5, -0.06)
            star(m, (4.14, 0.83, 2.435), 0.112, 0.17, 0.76, -0.075)
        cheek(m, side)
    crown(m)
    streamer(m)


def pivot(index):
    # Keep each hinge halfway along its chord if the leading or trailing edge changes.
    x, front, back, z, _ = SECTIONS[index]
    return x, (front + back) * 0.5, z


def section(m, row):
    x, front, back, z, t = row
    return m.verts([(x, front + (back - front) * u, z + t * v) for u, v in PROFILE])


def skin(i):
    if i > 9:
        return "glint"
    if i == 9:
        return "gold"
    sky = "night" if i > 2 else "denim"
    return [
        "navy",
        "wave",
        "aether" if i < 7 else "gold",
        "ocean",
        "gold" if 6 <= i <= 7 else "cobalt",
        sky,
        sky,
        sky,
        "denim",
        "azure",
        "wave",
        "aether",
        "navy",
        "ocean",
        "teal",
        "foam",
        "foam",
        "aether",
        "wave",
        "ocean",
    ]


def star(m, p, w, h, dx, dy):
    # Cross two narrow diamonds to preserve the four points in profile.
    for width, height, depth, tile in [
        (w, h * 0.22, 0.13, "gold"),
        (w * 0.29, h, 0.14, "gold"),
        (w * 0.24, h * 0.32, 0.165, "glint"),
    ]:
        m.plate(p, (width, 0, dx * width), (0, height, dy * height), diamond, depth, tile, "amber")


def cheek(m, side):
    # Recessed bright eyes straddle a wide curved lip. The orbital planes face upward.
    m.ball((0.964, -1.76, 1.836), (0.68, 0.57, 0.619), "ocean", rot=(-12, 0, 10), power=0.74)
    m.plate(
        (0.951, -2.099, 1.981),
        (0.573, 0.117, 0.096),
        (-0.094, 0.23, 0.416),
        eyeform,
        0.27,
        "eye",
        "ink",
        taper=0.96,
    )
    m.sweep(
        [
            (0.344, -2.039, 2.182),
            (0.774, -1.993, 2.435),
            (1.222, -1.843, 2.483),
            (1.62, -1.42, 2.331),
        ],
        [0.11, 0.165, 0.144, 0.04],
        ["cobalt", "azure", "wave"],
        axis=(0, 0, 1),
    )
    # An independently curled cephalic lobe scoops plankton into the mouth.
    base = (1.23, -1.66, 1.364)
    with m.part(side + "_Lobe", base):
        m.sweep(
            [
                base,
                (1.535, -2.02, 1.265),
                (1.84, -2.489, 1.244),
                (1.87, -3.04, 1.274),
                (1.75, -3.426, 1.381),
                (1.453, -3.659, 1.544),
                (1.016, -3.629, 1.677),
            ],
            [
                (0.4, 0.321),
                (0.348, 0.26),
                (0.314, 0.24),
                (0.286, 0.224),
                (0.216, 0.167),
                (0.126, 0.118),
                0.021,
            ],
            ["navy", "cobalt", "wave", "aether", "gold", "glint"],
            n=8,
        )


def crown(m):
    m.ball((0, -1.993, 1.53), (0.895, 0.311, 0.371), "foam", power=0.72)
    m.sweep(
        [
            (-0.84, -2.139, 1.714),
            (-0.617, -2.204, 1.581),
            (-0.363, -2.267, 1.531),
            (0, -2.267, 1.52),
            (0.363, -2.267, 1.531),
            (0.617, -2.204, 1.581),
            (0.84, -2.139, 1.714),
        ],
        [0.022, 0.049, 0.067, 0.066, 0.067, 0.049, 0.022],
        "ink",
        axis=(0, 0, 1),
    )
    star(m, (0, -1.628, 2.293), 0.348, 0.393, 0, 0.605)
    m.sweep(
        [
            (0, -1.445, 2.282),
            (0, -0.968, 2.566),
            (0, -0.13, 2.792),
            (0, 0.698, 2.93),
            (0, 1.281, 3.133),
        ],
        [(0.307, 0.179), (0.238, 0.232), (0.181, 0.237), (0.119, 0.147), 0.019],
        ["cobalt", "wave", "aether", "gold"],
    )
    for side in m.twins():
        for i in range(3):
            m.leaf(
                (0.169, -0.621 + 0.544 * i, 2.388 - 0.09 * i),
                (0.644, 0.524 + 0.598 * i, 2.927 - 0.233 * i),
                0.273,
                0.111,
                "glacierBlade",
                (0.18, -0.35, 1),
                "navy",
            )


def streamer(m):
    path = [
        (0, 2.04, 1.56),
        (0.15, 2.694, 1.546),
        (0.386, 3.227, 1.694),
        (0.793, 3.657, 1.95),
        (1.22, 4.068, 2.39),
        (1.441, 4.501, 2.771),
        (1.391, 4.954, 3.156),
        (1.11, 5.353, 3.37),
        (0.574, 5.65, 3.488),
        (-0.153, 5.784, 3.595),
        (-0.961, 5.779, 3.87),
    ]
    owners = m.chain(
        "Tail",
        path,
        [0.333, 0.236, 0.175, 0.138, 0.109, 0.094, 0.09, 0.089, 0.099, 0.07, 0.026],
        ["ocean", "cobalt", "wave", "wave", "aether", "aether", "wave", "wave", "aether", "glint"],
    )
    for side in m.twins():
        with m.bind(owners[0]):
            m.leaf(
                (0.284, 1.289, 1.835),
                (0.943, 3.074, 1.495),
                0.253,
                0.217,
                "glacierBlade",
                (0, -0.14, 1),
                "ocean",
            )
    with m.bind(owners[-1]):
        m.leaf(path[-3], (-1.864, 5.78, 4.397), 0.411, 0.12, "sunBlade", (0, -1, 0.6), "gold")
        m.leaf(path[-2], (-1.832, 5.679, 3.125), 0.231, 0.103, "glacierBlade", (0, -1, 0.6), "wave")
