"""Atollcrusher. Six feet brace a living reef between two interlocking pincers."""

from kit import diamond, eyeform, octa
from parts import jewel, place, taper

NAME = "Atollcrusher"
VIEW = (0.224, -1, 0.311)
POSE = {
    "L_Tong": (0, 17, 0),
    "R_Tong": (0, -14, 0),
    "L_Palm": (-14, -13, 0),
    "R_Palm": (0, 13, 0),
    "L_Stalk": (0, 0, -12),
    "R_Stalk": (-3, 7, 0),
    "L_Mandible": (0, -14, 0),
    "R_Mandible": (0, 17, 0),
}
RAMPS = {
    "coral": "a8233a d1333b f54d3b ff834c",
    "blaze": "ad2130 db2f3d f4473e ff7849",
    "wave": "0c6084 149dba 27cecf 52ede3",
    "scale_mid": "08636e 158b88 13a6a1 2ac9ad",
}

# Each row defines a hip, knee and toe. Widen the stride by moving the
# knee and toe together. The arms have separate anchors ahead of this fan.
LEGS = [
    ((1.29, -0.804, 1.197), (1.935, -1.413, 0.892), (2.184, -1.975, 0.02)),
    ((1.54, 0.01, 1.35), (2.617, -0.08, 1.304), (2.983, -0.313, 0.02)),
    ((1.23, 0.89, 1.39), (2.954, 1.71, 1.568), (3.426, 2.035, 0.02)),
]


def build(m):
    m.body_pivot((0, 0.14, 1.5))
    m.loft(
        [
            (0, 0.13, 0.58, 1, 0.84),
            (0, 0.1, 0.8, 1.58, 1.27),
            (0, 0.09, 1.37, 1.86, 1.36),
            (0, 0.13, 1.68, 1.71, 1.29),
        ],
        ["ocean", "scale_dark", "deep"],
    )
    m.loft(
        [
            (0, 0.14, 1.29, 1.71, 1.46),
            (0, 0.09, 1.54, 2.06, 1.61),
            (0, 0.11, 1.69, 2.13, 1.65),
            (0, 0.13, 1.85, 2.13, 1.68),
            (0, 0.17, 2.21, 1.88, 1.45),
            (0, 0.2, 2.57, 1.37, 1.12),
            (0, 0.23, 2.71, 0.9, 0.8),
        ],
        ["deep", "gold", "jadeite", "scale_mid", "scale_light", "aqua"],
    )
    for side in m.twins():
        for i, (hip, knee, toe) in enumerate(LEGS):
            leg(m, side + str(i + 1), hip, knee, toe)
        for i in range(3):
            # Flared shell teeth cast a shadow over each leg row.
            y = -0.62 + i * 0.72
            taper(
                m,
                (1.78, y, 1.77),
                (2.08, y + 0.15, 1.92),
                (2.41 - 0.11 * i, y + 0.29, 2.19),
                0.28,
                ["jade", "foam"],
                (0, 1, 0),
            )
        coral(m, side)
        face(m, side)
        arm(m, side)
    m.loft(
        [
            (0, -1.41, 1.01, 0.52, 0.28),
            (0, -1.49, 1.17, 0.71, 0.36),
            (0, -1.48, 1.34, 0.78, 0.36),
            (0, -1.45, 1.67, 0.68, 0.32),
        ],
        ["milk", "ink", "jade"],
    )
    with place(m, (0, -1.419, 2.022), (-30, 0, 0)):
        m.plate((0, 0, 0), (0.322, 0, 0), (0, 0, 0.413), diamond, 0.126, "deep", "ocean")
    jewel(m, (0, -1.517, 2.022), 0.29, 0.366, "gem", "gold", -29)


def leg(m, key, hip, knee, toe):
    x, y, h = knee
    with m.part(key + "_Stride", hip, tip=knee):
        m.sweep(
            [hip, ((x + hip[0]) * 0.5, (y + hip[1]) * 0.5, h - 0.16), knee],
            [0.23, 0.275, 0.196],
            ["ocean", "teal"],
        )
        with m.part(key + "_Shin", knee, tip=toe):
            m.ball(knee, (0.31, 0.31, 0.29), "deep", n=8, rings=4)
            m.sweep(
                [
                    (x, y, h + 0.04),
                    (x + 0.21, y, h * 0.87),
                    (x + 0.374, (y + toe[1]) * 0.5, h * 0.55),
                    (toe[0] + 0.114, toe[1], h * 0.287),
                    # A vertical final span plants all six tips on the same plane.
                    (toe[0], toe[1], toe[2] + 0.081),
                    toe,
                ],
                [0.253, 0.373, 0.279, 0.196, 0.077, 0.038],
                ["aqua", "wave", "gold", "navy", "deep"],
            )


def arm(m, side):
    major = side == "L"
    shoulder = (1.38, -0.83, 1.61)
    elbow = (2.64, -1.12, 1.48)
    wrist = (3.583, -1.979, 2.166) if major else (3.14, -1.98, 1.558)
    with m.part(side + "_Arm", shoulder, tip=elbow):
        m.sweep([shoulder, (2.11, -1.23, 1.36), elbow], [0.38, 0.46, 0.34], ["deep", "teal"])
        with m.part(side + "_Elbow", elbow, tip=wrist):
            m.ball(elbow, (0.48, 0.53, 0.49), "ocean", n=10, rings=5)
            m.sweep([elbow, (2.95, -1.379, 1.635), wrist], [0.405, 0.49, 0.4], ["wave", "gold"])
            # The pivot is the wrist. The frame scales the entire palm, including
            # the cutting jaw and its hinge, without scaling the arm.
            with (
                m.part(side + "_Palm", wrist),
                place(m, wrist, (5, -5 if major else -15, 8), 1.23 if major else 0.895),
            ):
                pincer(m, side)


def pincer(m, side):
    # A long fixed hook faces a short moving tong.
    # Rotate the Tong joint around its local Y axis to close the gap.
    m.loft(
        [
            (0, 0, -0.54, 0.42, 0.36),
            (0.02, 0, -0.37, 0.74, 0.54),
            (0.04, 0, 0.2, 0.89, 0.66),
            (0.08, 0, 0.64, 0.77, 0.56),
            (0.17, 0, 0.87, 0.49, 0.36),
        ],
        ["cherry", "blaze", "coral", "fire"],
    )
    m.sweep(
        [
            (0.365, 0, 0.42),
            (0.545, 0, 0.91),
            (0.64, 0, 1.35),
            (0.55, 0, 1.79),
            (0.24, 0, 2.19),
            (-0.05, 0, 2.34),
        ],
        [(0.49, 0.47), (0.46, 0.47), (0.375, 0.396), (0.25, 0.285), (0.139, 0.14), 0.022],
        ["blaze", "coral", "fire", "scCoral", "milk"],
        n=9,
    )
    for i in range(2):
        z = 1.15 + i * 0.39
        taper(
            m,
            (0.46, -0.017, z),
            (0.31, -0.036, z + 0.02),
            (0.055, -0.053, z + 0.095),
            0.14,
            ["throat", "pearl"],
        )
    for i in range(3):
        z = -0.07 + i * 0.34
        taper(
            m,
            (0.71, 0.03, z),
            (0.95, 0.07, z + 0.14),
            (1.13 - 0.085 * i, 0.13, z + 0.33),
            0.18,
            ["ruby", "scCoral"],
        )
    m.plate((0, -0.581, 0.129), (0.434, 0, 0), (0, 0.009, 0.425), octa, 0.128, "firePlate", "cherry")
    for x, z, y in [(0.552, 0.222, -0.483), (0.402, 0.50, -0.526), (0.105, 0.647, -0.505)]:
        m.plate((x, y, z), (0.105, 0.038, 0), (0, 0.038, 0.091), diamond, 0.095, "pearl", "sun")
    hinge = (-0.458, 0, 0.488)
    with m.part(side + "_Tong", hinge, tip=(hinge[0], 0.61, hinge[2])):
        m.sweep(
            [hinge, (-0.6, 0, 0.89), (-0.77, 0, 1.27), (-0.865, 0, 1.64), (-0.78, 0, 1.995)],
            [0.334, 0.353, 0.29, 0.18, 0.018],
            ["cherry", "blaze", "scCoral", "milk"],
            n=9,
        )
        taper(m, (-0.65, 0, 1.24), (-0.466, 0, 1.29), (-0.27, 0, 1.374), 0.145, ["throat", "pearl"])


def face(m, side):
    pivot = (0.76, -1.11, 1.98)
    with m.part(side + "_Stalk", pivot):
        m.sweep(
            [pivot, (0.86, -1.39, 2.24), (0.98, -1.43, 2.58)], [0.32, 0.38, 0.32], ["ocean", "jade"]
        )
        with place(m, (0.96, -1.51, 2.51), (0, 0, 10)):
            m.ball((0, 0, 0), (0.707, 0.51, 0.643), "deep", n=10, rings=6)
            m.plate(
                (0, -0.37, 0.016),
                (0.607, 0, 0),
                (0, 0.08, 0.555),
                eyeform,
                0.212,
                "eye",
                "ink",
                taper=0.964,
            )
            m.sweep(
                [
                    (-0.596, -0.409, 0.19),
                    (-0.34, -0.545, 0.34),
                    (0.32, -0.423, 0.528),
                    (0.69, -0.11, 0.55),
                    (0.795, 0.074, 0.664),
                ],
                [0.11, 0.169, 0.184, 0.12, 0.016],
                ["teal", "aqua", "jadeite", "foam"],
                7,
                (0, 1, 0),
            )
    with m.part(side + "_Mandible", (0.695, -1.34, 1.5)):
        m.sweep(
            [
                (0.92, -1.313, 1.649),
                (0.745, -1.629, 1.419),
                (0.604, -1.847, 1.135),
                (0.277, -1.965, 0.864),
            ],
            [0.27, 0.238, 0.151, 0.015],
            ["sea", "throat", "pearl"],
        )


def coral(m, side):
    # Give the living reef a different branch height on each side of the shell.
    h = 0.94 if side == "L" else 1.13
    with place(m, (0.479, 0.612, 2.42), (-7, -3, 0), (0.721 if side == "L" else 0.894, 1, h)):
        m.sweep(
            [
                (0, 0, 0),
                (0.106, 0.051, 0.476),
                (0.18, 0.15, 0.884),
                (0.04, 0.175, 1.243),
                (0.073, 0.175, 1.575),
            ],
            [0.32, 0.249, 0.201, 0.145, 0.084],
            ["cherry", "ruby", "scCoral", "blush"],
            7,
        )
        m.sweep(
            [(0.122, 0.09, 0.53), (0.53, 0.033, 0.733), (0.79, 0.08, 0.945), (0.82, 0.12, 1.3)],
            [0.166, 0.157, 0.137, 0.064],
            ["blaze", "scCoral", "blush"],
            7,
        )
        m.sweep(
            [(0.58, 0.066, 0.76), (0.955, 0.195, 0.81), (1.15, 0.221, 1.07)],
            [0.143, 0.125, 0.061],
            ["scCoral", "blush"],
            7,
        )
        m.sweep(
            [(0.096, 0.153, 1.055), (-0.214, 0.218, 1.152), (-0.313, 0.257, 1.43)],
            [0.129, 0.11, 0.06],
            ["scCoral", "blush"],
            7,
        )
    for j in range(3):
        m.leaf(
            (0.43, 0.811, 2.38),
            (0.59 + j * 0.386, 1.33 + j * 0.26, 3.087 - j * 0.298),
            0.298,
            0.141,
            "glacierBlade",
            (0, 1, 0.2),
            "ocean",
        )
