"""Riftback. Plant the fists first. Build the mantle around the shoulder pivots."""

from kit import diamond, eyeform, octa
from parts import blade, jewel, place, shield, skull, taper

NAME = "Riftback"
VIEW = (0.566, -1, 0.32)
POSE = {
    "Head": (9, -4, 12),
    "Jaw": (8, 0, 0),
    "L_Shoulder": (-21, 0, 1),
    "L_Elbow": (-26, 0, 0),
    "L_Wrist": (8, 6, 0),
}
# Silver fur, volcanic indigo and a cold seam of light against the amber gaze.
RAMPS = {
    "dusk": "1d1e39 262d55 363e70 464f81 6370a0",
    "moon": "313764 516299 7386bf a1b7ed d2e3ff",
    "navy": "272642 434564",
    "indigo": "201733 32315f 40426f 544c89",
    "wind": "3c5581 7395bb a4c9dd b2e0f7 dffaff",
    "steel": "34354e 5b6082 959dc4",
}


def build(m):
    m.body_pivot((0, 0.54, 1.48))
    m.loft(
        [
            (0, 0.72, 0.93, 0.75, 0.61),
            (0, 0.704, 1.26, 0.971, 0.784),
            (0, 0.536, 1.929, 1.047, 0.918),
            (0, 0.265, 2.501, 1.28, 1.084),
        ],
        ["night", "navy", "indigo"],
    )
    for side in m.twins():
        hindleg(m, side)
    with m.part("Chest", (0, 0.43, 1.947), tip=(0, -0.192, 3.73)):
        m.loft(
            [
                (0, 0.456, 1.755, 1.073, 0.872),
                (0, 0.161, 2.249, 1.281, 1.149),
                (0, -0.046, 2.856, 1.551, 1.347),
                (0, 0.012, 3.551, 1.893, 1.401),
                (0, 0.201, 4.036, 1.716, 1.254),
                (0, 0.322, 4.405, 1.194, 1.005),
                (0, 0.273, 4.572, 0.673, 0.57),
            ],
            ["navy", "indigo", "dusk", "moon", "wind", "frost"],
        )
        # Three shields follow the slope of the sternum.
        for j in range(3):
            m.plate(
                (0, -1.32 + 0.162 * j, 2.989 - 0.339 * j),
                (0.686 - 0.072 * j, 0, 0),
                (0, -0.106, 0.347),
                shield,
                0.231,
                "steel" if j else "frostPlate",
                "navy",
            )
        for side in m.twins():
            m.ball((0.756, -1.025, 3.011), (0.828, 0.41, 0.57), "navy", rot=(0, -12, 0), n=10)
            for i in range(4):
                x = 0.245 + i * 0.311
                m.leaf(
                    (x, 1.135, 4.278 - 0.085 * i),
                    (x + 0.118, 1.693, 2.439 + 0.172 * i),
                    0.358,
                    0.178,
                    "moonBlade" if i % 2 else "wind",
                    (0.23, 1, 0.28),
                    "dusk",
                )
            arm(m, side)
        with m.part("Head", (0, -0.879, 3.71), tip=(0, -1.94, 3.804)):
            with place(m, (0, -1.543, 3.799), (-3, -2, 12), 1.134):
                head(m)


def hindleg(m, side):
    hip = (0.702, 0.607, 1.584)
    knee = (1.002, 0.20, 0.882)
    ankle = (1.043, 0.815, 0.392)
    with m.part(side + "_Thigh", hip, tip=knee):
        m.sweep([hip, knee], [0.674, 0.502], "dusk", 10)
        with m.part(side + "_Shin", knee, tip=ankle):
            m.sweep([knee, (1.069, 0.599, 0.72), ankle], [0.472, 0.496, 0.358], ["indigo", "night"])
            with m.part(side + "_Foot", ankle, tip=(1.031, 0.046, 0.18)):
                m.loft(
                    [
                        (1.032, 0.489, 0, 0.54, 0.736),
                        (1.032, 0.449, 0.216, 0.56, 0.765),
                        (1.034, 0.631, 0.468, 0.426, 0.592),
                    ],
                    ["basalt", "navy"],
                )
                for i in range(4):
                    x = 0.631 + 0.274 * i
                    m.ball(
                        (x, -0.216 + 0.045 * abs(1.48 - i), 0.175),
                        (0.168, 0.33, 0.174),
                        "basalt",
                        n=8,
                        rings=4,
                    )
                    m.plate(
                        (x, -0.492 + 0.039 * abs(1.48 - i), 0.216),
                        (0.103, 0, 0),
                        (0, 0.074, 0.075),
                        octa,
                        0.031,
                        "steel",
                        "navy",
                    )


def arm(m, side):
    # The two hands are staggered. The long radius/ulna ends inside the palm.
    bias = 0.195 if side == "L" else -0.195
    shoulder = (1.639, -0.164, 3.322)
    elbow = (2.483, -0.517 + bias, 2.222)
    wrist = (2.64, -1.878 + bias, 0.994)
    with m.part(side + "_Shoulder", shoulder, tip=elbow):
        m.sweep(
            [shoulder, (2.041, -0.198, 3.11), (2.367, -0.368 + bias, 2.607), elbow],
            [0.887, 0.917, 0.749, 0.567],
            ["night", "dusk", "indigo"],
            10,
        )
        m.ball((1.968, -0.232, 3.481), (1.061, 1.004, 0.944), "moon", n=12)
        # Three offset rows of coarse guard hairs. Leave a dark separation under the ice ridges.
        for k in range(6):
            y = -0.991 + 0.32 * k
            x = 2.30 + 0.296 * (1 - abs(2.5 - k) / 2.5)
            blade(
                m,
                (1.623, y * 0.75, 3.676),
                (x, y, 3.919 - 0.071 * abs(k - 2)),
                (x + 0.731, y + 0.172, 3.246 - 0.086 * abs(k - 2)),
                0.385,
                0.326,
                ["dusk", "wind", "frost"] if k % 2 else ["indigo", "moon", "wind"],
                (0, 1, 0),
            )
        for k in range(3):
            blade(
                m,
                (1.688 + 0.196 * k, -0.338 + 0.392 * k, 3.928),
                (2.033 + 0.233 * k, -0.243 + 0.39 * k, 4.426 - 0.068 * k),
                (2.222 + 0.295 * k, -0.068 + 0.44 * k, 4.976 - 0.119 * k),
                0.26,
                0.234,
                ["ocean", "surf", "foam"],
                (1, 0.08, 0),
            )
        m.plate(
            (2.175, -1.107, 3.478),
            (0.598, 0.151, 0),
            (0.04, 0.03, 0.599),
            shield,
            0.152,
            "moonPlate",
            "navy",
        )
        jewel(m, (2.191, -1.24, 3.456), 0.251, 0.343, "azureGem", "ink")
        with m.part(side + "_Elbow", elbow, tip=wrist):
            m.sweep(
                [elbow, (2.658, -0.83 + bias, 1.986), (2.758, -1.293 + bias, 1.595), wrist],
                [0.596, 0.823, 0.886, 0.661],
                ["navy", "dusk", "indigo"],
                10,
            )
            m.sweep(
                [
                    (2.714, -1.342 + bias, 1.581),
                    (2.716, -1.495 + bias, 1.413),
                    (2.67, -1.611 + bias, 1.241),
                    (2.65, -1.782 + bias, 1.132),
                ],
                [0.896, 0.889, 0.817, 0.729],
                ["abyss", "aether", "navy"],
                10,
            )
            for i in range(3):
                y = -1.35 + bias + i * 0.266
                m.leaf(
                    (2.495, y - 0.075, 2.123 + 0.126 * i),
                    (3.848, y + 0.226, 1.928 + 0.268 * i),
                    0.298,
                    0.169,
                    "glacierBlade",
                    (0.099, -0.731, 1),
                    "navy",
                )
            with m.part(side + "_Wrist", wrist, tip=(2.623, -2.341 + bias, 0.429)):
                hand(m, side, bias)


def hand(m, side, bias):
    with place(m, (2.622, -2.066 + bias, 0)):
        m.loft(
            [
                (0, 0, 0.214, 0.687, 0.521),
                (0, -0.018, 0.651, 0.812, 0.66),
                (0, 0, 1.109, 0.764, 0.592),
                (0, 0.154, 1.339, 0.544, 0.456),
            ],
            ["basalt", "night", "navy"],
        )
        for i in range(4):
            x = (i - 1.5) * 0.435
            h = 1.053 - 0.069 * abs(i - 1.2)
            with m.part(side + "_Digit" + str(i + 1), (x, -0.334, 0.851), tip=(x, -0.513, 0.189)):
                m.loft(
                    [
                        (x, -0.477, 0, 0.196, 0.32),
                        (x, -0.567, 0.222, 0.221, 0.344),
                        (x, -0.526, 0.636, 0.224, 0.353),
                        (x, -0.394, h, 0.211, 0.241),
                    ],
                    ["ink", "basalt", "navy"],
                )
                m.plate(
                    (x, -0.859, 0.57), (0.165, 0, 0), (0, 0.09, 0.208), octa, 0.061, "steel", "ink"
                )
                m.plate(
                    (x, -0.653, h - 0.147),
                    (0.119, 0, 0),
                    (0, 0.083, 0.103),
                    diamond,
                    0.089,
                    "jadeite",
                    "navy",
                )
        with m.part(side + "_Thumb", (-0.62, -0.062, 0.841), tip=(-0.984, -0.41, 0.362)):
            m.sweep(
                [
                    (-0.532, 0.032, 0.778),
                    (-0.872, -0.049, 0.616),
                    (-0.989, -0.352, 0.401),
                    (-0.81, -0.546, 0.304),
                ],
                [0.297, 0.303, 0.239, 0.18],
                ["navy", "basalt", "ink"],
                8,
                axis=(0, 0, 1),
            )


def head(m):
    # No long dragon snout. The central saddle, paired nostrils and low ears sell the ape.
    m.loft(
        [
            (0, 0.065, -0.632, 0.691, 0.593),
            (0, 0.018, -0.304, 1.132, 0.91),
            (0, 0, 0.342, 1.17, 0.917),
            (0, 0.054, 0.748, 0.947, 0.81),
            (0, 0.112, 1.013, 0.521, 0.514),
        ],
        ["indigo", "navy", "dusk", "moon"],
        skull,
    )
    for side in m.twins():
        m.ball((1.142, 0.018, -0.064), (0.33, 0.336, 0.371), "dusk", n=8, rings=4)
        m.plate(
            (1.318, -0.18, -0.07), (0.148, 0.15, 0), (0, 0, 0.241), octa, 0.037, "basalt", "indigo"
        )
        m.plate(
            (0.773, -0.654, 0.116),
            (0.388, 0.314, 0.025),
            (0, 0, 0.351),
            eyeform,
            0.066,
            "eye",
            "ink",
            "ink",
            1,
        )
        m.sweep(
            [
                (0.072, -0.927, 0.284),
                (0.374, -0.974, 0.391),
                (0.755, -0.778, 0.539),
                (1.115, -0.413, 0.598),
                (1.321, -0.051, 0.559),
            ],
            [0.169, 0.205, 0.197, 0.15, 0.018],
            ["dusk", "moon", "wind", "moon"],
            7,
            axis=(0, 0, 1),
        )
        for i in range(3):
            blade(
                m,
                (0.865, -0.245, -0.006 - 0.134 * i),
                (1.149, -0.156, -0.265 - 0.132 * i),
                (1.398 - 0.123 * i, 0.018, -0.464 - 0.212 * i),
                0.252,
                0.177,
                ["night", "dusk", "moon"] if i % 2 else ["navy", "moon", "wind"],
                (0.06, 0, 1),
            )
    m.loft(
        [
            (0, -1.05, -0.563, 0.629, 0.452),
            (0, -1.088, -0.424, 0.821, 0.481),
            (0, -1.025, -0.239, 0.792, 0.533),
            (0, -0.908, -0.044, 0.565, 0.408),
        ],
        ["navy", "steel", "dusk"],
    )
    m.loft(
        [
            (0, -1.271, -0.328, 0.391, 0.281),
            (0, -1.252, -0.146, 0.582, 0.344),
            (0, -1.136, 0.112, 0.506, 0.347),
            (0, -1.07, 0.197, 0.284, 0.237),
        ],
        ["basalt", "dusk", "steel"],
    )
    for side in m.twins():
        m.plate(
            (0.237, -1.531, -0.103),
            (0.167, 0.012, 0.039),
            (-0.039, 0.051, 0.099),
            octa,
            0.056,
            "ink",
            "indigo",
        )
    with m.part("Jaw", (0, -0.598, -0.386), tip=(0, -1.432, -0.658)):
        m.loft(
            [
                (0, -0.873, -0.868, 0.496, 0.372),
                (0, -0.94, -0.795, 0.698, 0.529),
                (0, -1.009, -0.615, 0.747, 0.551),
                (0, -1.008, -0.466, 0.777, 0.546),
            ],
            ["night", "dusk", "ink"],
        )
        for side in m.twins():
            taper(
                m,
                (0.549, -1.419, -0.691),
                (0.609, -1.541, -0.516),
                (0.657, -1.562, -0.193),
                0.127,
                ["horn", "glint"],
            )
    for j in range(4):
        blade(
            m,
            (0, -0.453 + j * 0.257, 0.703),
            (0, -0.333 + j * 0.292, 1.066),
            (0, 0.069 + j * 0.334, 1.404 - 0.049 * j),
            0.291,
            0.211,
            ["ocean", "aqua", "aether"],
        )
    jewel(m, (0, -0.799, 0.619), 0.209, 0.276, "azureGem", "navy", -31)
