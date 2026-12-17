"""Sunstride, a desert boxer balanced over two long feet and a heavy tail."""

from kit import diamond, octa
from parts import blade, place, taper

NAME = "Sunstride"
VIEW = (0.93, -1, 0.365)
POSE = {
    "Head": (10, -5, -11),
    "L_Ear": (5, 26, 10),
    "R_Ear": (-2, -14, -7),
    "L_Arm": (31, 0, 3),
    "L_Forearm": (-3, 0, 22),
    "R_Forearm": (20, 0, -8),
    "Tail_04": (16, 0, 3),
}

RAMPS = {
    "rust": "762746 932945 b43541 d54636",
    "ruby": "ae3340 c94332 df512d f46d39",
    "honey": "e25132 f27142 f18b49 feaa54",
    "sand": "fa8345 ffaa53",
    "cherry": "481c44 693054",
    "plum": "321834 5b224a",
    "milk": "ffe9ae fff6d2",
    "phoenixSun": "562344 8c2848 c33850 ee514c ff7844 ffa43d ffc04d ffe784",
    "eyeIce": "130f26 1e1833 13425a 138984 17cdbf 70ffdf ebfffe ffffff",
}

# Sunset over three stepped dunes. One repeat on either hip.
PIXELS = {
    "firePlate": (
        {"p": "5f1c41", "r": "b53939", "o": "fc6b31", "y": "ffc346", "w": "fff1aa"},
        [
            "pppppppppppppppp",
            "ppprrrrrrrrrrppp",
            "pprrrroooorrrrpp",
            "prrrooyyyyooorrr",
            "prrooyyyyyyoorrp",
            "prroyywwwwyyorrp",
            "prooywwwwwwyoorp",
            "prroyywwwwyyorrp",
            "ppprrryyyyrrrppp",
            "pppppprrrrpppppp",
            "prrpppppppppprrp",
            "pprrrroooorrrrpp",
            "ppppprryyrrppppp",
            "pprpppppppppprpp",
            "ppprrroooorrrppp",
            "pppppppppppppppp",
        ],
    )
}


def build(m):
    m.body_pivot((0, 0.22, 1.95))
    m.loft(
        [
            (0, 0.22, 1.15, 0.51, 0.47),
            (0, 0.25, 1.52, 0.84, 0.79),
            (0, 0.16, 2.05, 1, 0.96),
            (0, 0.05, 2.47, 0.86, 0.85),
            (0, -0.14, 2.82, 0.72, 0.68),
            (0, -0.27, 3.11, 0.61, 0.61),
        ],
        ["cherry", "rust", "ruby", "honey", "ruby"],
    )
    m.loft(
        [
            (0, -0.27, 1.49, 0.36, 0.32),
            (0, -0.57, 2.12, 0.65, 0.46),
            (0, -0.61, 2.5, 0.61, 0.425),
            (0, -0.61, 2.9, 0.47, 0.35),
        ],
        ["sand", "cream", "milk"],
    )
    for side in m.twins():
        spring_leg(m, side)
    ballast(m)
    with m.part("Chest", (0, -0.23, 2.71), tip=(0, -0.82, 4.05)):
        m.loft(
            [
                (0, -0.18, 2.65, 0.63, 0.61),
                (0, -0.35, 3.15, 0.79, 0.77),
                (0, -0.51, 3.52, 0.78, 0.76),
                (0, -0.61, 3.82, 0.52, 0.57),
                (0, -0.83, 4.26, 0.5, 0.52),
            ],
            ["ruby", "honey", "sand", "honey"],
        )
        m.sweep(
            [(0, -0.78, 2.79), (0, -0.82, 3.22), (0, -0.91, 3.56), (0, -1.11, 4.06)],
            [(0.36, 0.26), (0.58, 0.42), (0.51, 0.44), (0.36, 0.32)],
            ["cream", "milk", "cream"],
        )
        for side in m.twins():
            glove(m, side)
            blade(
                m,
                (0.31, -0.61, 3.68),
                (0.72, -0.13, 3.72),
                (1.19, 0.49, 3.83),
                0.25,
                0.229,
                ["cherry", "rust", "sun"],
                (0.5, 0, 1),
            )
            blade(
                m,
                (0.24, -0.51, 3.58),
                (0.55, 0.114, 3.58),
                (0.897, 0.72, 3.37),
                0.236,
                0.147,
                ["plum", "cherry", "rose"],
                (0.4, 0, 1),
            )
        m.loft(
            [
                (0, -0.555, 3.6, 0.633, 0.733),
                (0, -0.578, 3.704, 0.729, 0.735),
                (0, -0.602, 3.798, 0.69, 0.732),
            ],
            ["cherry", "plum"],
        )
        m.plate(
            (0, -1.284, 3.631), (0.189, 0, 0), (0, 0, 0.229), diamond, 0.123, "azureGem", "cherry"
        )
        # Three fur locks splay across the back, clear of the shoulder pivots.
        for i in (-1, 0, 1):
            blade(
                m,
                (0.13 * i, 0.047, 3.64),
                (0.254 * i, 0.335, 3.462),
                (0.424 * i, 0.595, 3.004 + 0.17 * abs(i)),
                0.187,
                0.131,
                ["cherry", "rust", "gold"],
            )
        pivot = (0, -1.07, 4.33)
        with m.part("Head", pivot):
            with place(m, pivot, (0, -3, 19)):
                face(m)


def spring_leg(m, side):
    # Reach the knee forward, fold the shin back, then extend the foot past the knee.
    stagger = 0.15 if side == "L" else -0.15
    hip = (0.66, 0.34, 2.04)
    knee = (1.07, -0.56 + stagger, 1.31)
    heel = (0.99, 0.91 + stagger, 0.39)
    with m.part(side + "_Thigh", hip, tip=knee):
        m.sweep(
            [
                (0.75, 0.93, 2.27),
                (0.85, 0.54, 2.16),
                (0.94, 0.04, 1.86),
                knee,
                (1.08, -0.75 + stagger, 1.08),
            ],
            [(0.4, 0.37), (0.77, 0.73), (0.775, 0.94), (0.62, 0.6), (0.39, 0.37)],
            ["sand", "honey", "ruby", "rust"],
            n=12,
        )
        m.plate(
            (1.53, 0.07, 1.91),
            (0, 0.62, 0.17),
            (0.08, -0.17, 0.63),
            octa,
            0.204,
            "firePlate",
            "cherry",
            "cherry",
            0.84,
        )
        for i in range(2):
            blade(
                m,
                (1.22, 0.24, 2.23 - 0.22 * i),
                (1.46, 0.74, 2.48 - 0.22 * i),
                (1.44, 1.21 + 0.15 * i, 2.68 - 0.26 * i),
                0.17,
                0.12,
                ["rust", "sand", "milk"],
                (0, 0, 1),
            )
        with m.part(side + "_Shin", knee, tip=heel):
            m.sweep(
                [knee, (1.06, 0.08 + stagger, 0.86), (0.99, 0.67 + stagger, 0.55), heel],
                [0.45, 0.39, 0.27, 0.28],
                ["cherry", "rust", "plum"],
            )
            with m.part(side + "_Foot", heel, tip=(1.1, -1.83 + stagger, 0.21)):
                with place(m, heel, (0, 0, 5)):
                    m.loft(
                        [
                            (0, -0.86, -0.39, 0.39, 1.19),
                            (0, -0.85, -0.21, 0.47, 1.23),
                            (0, -0.83, -0.025, 0.45, 1.14),
                            (0, -0.19, 0.16, 0.34, 0.56),
                        ],
                        ["plum", "cherry", "rust"],
                    )
                    for i in (-1, 0, 1):
                        y = -2.28 - 0.19 * (1 - abs(i))
                        m.loft(
                            [
                                (0.31 * i, -1.91, -0.39, 0.145, 0.42 + 0.119 * (1 - abs(i))),
                                (0.31 * i, -1.93, -0.26, 0.19, 0.49 + 0.099 * (1 - abs(i))),
                                (0.295 * i, -1.79, -0.041, 0.167, 0.456 + 0.112 * (1 - abs(i))),
                                (0.285 * i, -1.76, 0.06, 0.092, 0.32 + 0.058 * (1 - abs(i))),
                            ],
                            ["plum", "cherry", "plum"],
                        )
                        taper(
                            m,
                            (0.31 * i, -2.1, -0.13),
                            (0.318 * i, y, -0.156),
                            (0.33 * i, y - 0.25, -0.31),
                            0.101,
                            ["horn", "milk"],
                        )


def glove(m, side):
    offset = 0.11 if side == "L" else -0.13
    shoulder = (0.58, -0.54, 3.43)
    elbow = (1, -0.68, 2.89 + offset)
    wrist = (0.96, -1.51, 3.08 + offset)
    with m.part(side + "_Arm", shoulder, tip=elbow):
        m.ball((0.72, -0.54, 3.39), (0.422, 0.381, 0.41), "honey", n=10, rings=5)
        m.sweep([shoulder, (0.9, -0.54, 3.19), elbow], [0.36, 0.32, 0.24], ["ruby", "rust"])
        with m.part(side + "_Forearm", elbow, tip=wrist):
            m.sweep(
                [elbow, (1.02, -0.95, 2.915 + offset), (1, -1.23, 2.98 + offset), wrist],
                [0.263, 0.27, 0.25, 0.21],
                ["rust", "cherry", "amber"],
            )
            with m.part(side + "_Paw", wrist):
                with place(m, wrist, (8, 0, -14)):
                    m.ball((0, -0.13, -0.004), (0.31, 0.309, 0.32), "plum", n=8, rings=4)
                    for j in (-1, 0, 1):
                        m.ball(
                            (0.161 * j, -0.33, -0.057), (0.115, 0.151, 0.182), "cherry", n=6, rings=4
                        )
                        m.rod(
                            (0.16 * j, -0.41, -0.12),
                            (0.167 * j, -0.444, -0.275),
                            0.069,
                            0.015,
                            "cream",
                            6,
                        )
                    m.ball((-0.25, -0.16, 0.072), (0.148, 0.152, 0.14), "cherry", n=6, rings=3)


def ballast(m):
    # Keep the middle of the tail low and level between its two bends.
    path = [
        (0, 0.67, 1.78),
        (0, 1.23, 1.32),
        (0.02, 1.88, 0.77),
        (0.11, 2.71, 0.394),
        (0.31, 3.43, 0.298),
        (0.58, 4.03, 0.298),
        (0.91, 4.62, 0.298),
        (1.3, 5.16, 0.63),
        (1.63, 5.48, 1.16),
    ]
    first = len(m.points)
    owners = m.chain(
        "Tail",
        path,
        [0.638, 0.66, 0.51, 0.37, 0.298, 0.298, 0.237, 0.173, 0.066],
        ["rust", "ruby", "honey", "sun", "cherry", "plum", "cherry", "rust"],
        n=10,
    )
    # Sweep roll lifts the two lowest vertices slightly. Flatten only the tail contact.
    for vertex in m.points[first:]:
        if vertex.z < 0.01:
            vertex.z = 0
    with m.bind(owners[-2]):
        m.rod((0.951, 4.677, 0.332), (1.082, 4.86, 0.444), 0.27, 0.263, "amber", 10)
    with m.bind(owners[-1]):
        for j in (-1, 0, 1):
            blade(
                m,
                (1.16, 4.97, 0.49),
                (1.65, 5.51 - 0.29 * j, 1.14 + 0.23 * j),
                (2.23 - 0.49 * j, 6.07 - 0.55 * j, 1.55 + 0.576 * j),
                0.262,
                0.203,
                ["cherry", "rose", "gold"],
                (0, 1, 0),
            )


def face(m):
    # Use a narrow bridge and a long tapered muzzle. The rear cheek is wider than the brow.
    m.loft(
        [
            (0, -0.04, -0.46, 0.54, 0.51),
            (0, -0.12, -0.22, 0.89, 0.81),
            (0, -0.078, 0.19, 0.98, 0.853),
            (0, 0.03, 0.51, 0.797, 0.73),
            (0, 0.04, 0.704, 0.484, 0.539),
        ],
        ["cherry", "ruby", "honey", "sand"],
    )
    m.loft(
        [
            (0, -0.996, -0.553, 0.286, 0.426),
            (0, -1, -0.433, 0.42, 0.555),
            (0, -0.96, -0.341, 0.457, 0.584),
            (0, -0.91, -0.222, 0.476, 0.52),
        ],
        ["cream", "plum", "milk"],
    )
    m.sweep(
        [(0, -0.55, 0.056), (0, -0.9, -0.033), (0, -1.356, -0.14), (0, -1.59, -0.193)],
        [(0.434, 0.411), (0.427, 0.36), (0.401, 0.27), (0.306, 0.164)],
        ["sand", "cream", "milk"],
        n=10,
    )
    m.loft(
        [
            (0, -1.56, -0.25, 0.159, 0.113),
            (0, -1.56, -0.096, 0.308, 0.186),
            (0, -1.54, -0.035, 0.277, 0.166),
            (0, -1.522, 0.041, 0.188, 0.085),
        ],
        ["ink", "plum", "cherry"],
    )
    for side in m.twins():
        m.plate(
            (0.701, -0.723, 0.089),
            (0.343, 0.232, 0),
            (0, 0, 0.39),
            octa,
            0.139,
            "eyeIce",
            "plum",
            "plum",
            0.948,
        )
        m.sweep(
            [(0.351, -0.883, 0.32), (0.783, -0.736, 0.52), (1.06, -0.16, 0.596)],
            [0.072, 0.125, 0.029],
            ["plum", "cherry"],
            n=7,
        )
        for j in range(2):
            blade(
                m,
                (0.59, -0.52, -0.163 - 0.095 * j),
                (0.953, -0.137, -0.132 - 0.134 * j),
                (1.238 - 0.12 * j, 0.285, -0.093 - 0.24 * j),
                0.179,
                0.154,
                ["cream", "milk", "pearl"],
                (0, 0, 1),
            )
        ear = (0.514, 0.1, 0.477)
        with m.part(side + "_Ear", ear):
            with place(m, ear, (-21, 32, 10) if side == "L" else (-14, 27, 18)):
                m.loft(
                    [
                        (0, 0, -0.192, 0.175, 0.132),
                        (0, 0, 0.33, 0.393, 0.227),
                        (0, 0, 0.969, 0.402, 0.205),
                        (0, 0.038, 1.403, 0.248, 0.152),
                        (0, 0.031, 1.724, 0.048, 0.043),
                    ],
                    ["ruby", "honey", "cherry", "plum"],
                )
                m.leaf(
                    (0, -0.153, 0.093),
                    (0, -0.113, 1.518),
                    0.32,
                    0.13,
                    "phoenixSun",
                    (0, -1, 0),
                    "plum",
                )
    for j in (-1, 0, 1):
        blade(
            m,
            (0.148 * j, -0.359, 0.475),
            (0.224 * j, -0.101, 0.784),
            (0.379 * j, 0.379, 0.951 - 0.207 * abs(j)),
            0.18,
            0.19,
            ["ruby", "sand", "gold"],
        )
    m.plate(
        (0, -0.685, 0.406), (0.182, 0, 0), (0, 0.129, 0.235), diamond, 0.112, "azureGem", "cherry"
    )
