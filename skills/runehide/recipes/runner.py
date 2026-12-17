"""Briarjack, a forest hare with a pair of sail-shaped ears and a tufted tail."""

from parts import blade, body, feet, head, place, thorn

NAME = "Briarjack"
VIEW = (0.73, -1, 0.32)
POSE = {"Head": (4, 5, -12), "L_Ear": (8, 18, 6), "R_Ear": (-15, 7, 0)}
SWAP = {"eyeGreen": "eye", "leafGem": "gem"}


def build(m):
    # Shared parts make a load-bearing quadruped. Keep the centers of the limbs
    # inside the shoulder and hip when adjusting stride or torso thickness.
    body(m, thorn, h=1.61, r=0.92, sep=1)
    feet(m, thorn, h=1.61, x=0.74, sep=1, size=0.87)
    m.sweep(
        [(0, -0.85, 1.73), (0, -1.16, 2.13), (0, -1.46, 2.65)],
        [0.78, 0.82, 0.66],
        ["pine", "moss"],
        n=10,
    )

    with m.part("Tail", (0, 1.38, 1.72)):
        m.ball((0, 1.84, 2.08), (0.55, 0.52, 0.59), "cream", power=0.88)
        for i in (-1, 0, 1):
            blade(
                m,
                (0, 1.8, 2),
                (0.19 * i, 2.1, 2.35),
                (0.42 * i, 2.26, 2.86 - 0.15 * abs(i)),
                0.21,
                0.19,
                ["leaf", "bud", "pearl"],
            )

    pivot = (0, -1.62, 2.76)
    turn = (1, -4, 16)
    head(m, pivot, 0.94, turn, thorn, "deer")
    # head() leaves Head active. Match its frame to put detail on the skull.
    with place(m, pivot, turn, 0.94):
        for side in m.twins():
            with m.part(side + "_Ear", (0.49, 0.04, 0.49)):
                tip = (1.54 if side == "L" else 1.23, 0.69, 2.81)
                blade(
                    m,
                    (0.48, 0.03, 0.47),
                    (0.92, 0.172, 1.55),
                    tip,
                    0.441,
                    0.259,
                    ["forest", "pine", "leaf"],
                )
                m.leaf(
                    (0.599, -0.134, 0.721),
                    (tip[0] - 0.131, 0.248, 2.404),
                    0.246,
                    0.154,
                    "sunBlade",
                    (0.24, -1, 0.08),
                    "forest",
                )
            for i in range(3):
                m.leaf(
                    (0.912, -0.009, -0.096 - i * 0.129),
                    (1.683, 0.321, 0.351 - 0.373 * i),
                    0.205,
                    0.12,
                    "leafBlade",
                    (0.613, -1, 0.05),
                    "pine",
                )
        for i in (-1, 0, 1):
            blade(
                m,
                (0.183 * i, -0.426, 0.503),
                (0.244 * i, -0.34, 0.853),
                (0.457 * i, 0.036, 1.244 - 0.22 * abs(i)),
                0.174,
                0.12,
                ["pine", "leaf", "bud"],
            )
