"""Cinder Skipper braces on four wide paws and fans out two independently pivoting fins while its forked tail curves up."""

from parts import blade, body, ember, feet, head, place

NAME = "CinderSkipper"
VIEW = (0.70, -1, 0.35)
POSE = {"L_Ear": (-5, 4, 31), "R_Ear": (2, 8, 24)}


def build(m):
    body(m, ember, h=1.44, r=1.00, sep=1.15)
    feet(m, ember, h=1.44, x=0.84, sep=1.15, size=1.04)
    m.sweep(
        [(0, -0.98, 1.50), (0, -1.33, 1.97), (0, -1.62, 2.38)],
        [0.85, 0.84, 0.69],
        ["rust", "ruby"],
        n=10,
    )

    with m.part("Tail", (0, 1.6, 1.51)):
        m.sweep(
            [(0, 1.6, 1.51), (0.18, 2.3, 1.39), (0.72, 2.9, 1.62), (0.95, 3.15, 2.1)],
            [0.40, 0.36, 0.29, 0.22],
            ["rust", "coral", "amber"],
            n=10,
        )
        for x in (-1, 1):
            blade(
                m,
                (0.91, 3.12, 1.99),
                (0.98 + x * 0.23, 3.35, 2.39),
                (0.98 + x * 0.57, 3.72 + x * 0.32, 3.10 - x * 0.17),
                0.26,
                0.20,
                ["ruby", "fire", "gold"],
            )

    pivot = (0, -1.75, 2.44)
    turn = (1, -3, 16)
    head(m, pivot, 0.99, turn, ember, "cat")
    with place(m, pivot, turn, 0.99):
        for side in m.twins():
            base = (0.68, 0.08, 0.42)
            with m.part(side + "_Ear", base):
                m.ball(base, (0.39, 0.29, 0.36), "rust", n=8, rings=4)
                for i, (x, z, tile) in enumerate(
                    [
                        (1.48, 2.14, "sunBlade"),
                        (2.09, 1.82, "phoenixFire"),
                        (2.44, 1.14, "cinderBlade"),
                        (2.32, 0.44, "phoenixSun"),
                    ]
                ):
                    m.leaf(
                        (0.66, 0.085 + i * 0.06, 0.40),
                        (x, 0.38 + i * 0.08, z),
                        0.35,
                        0.18,
                        tile,
                        (0.17, -1, 0.10),
                        "cherry",
                    )
                blade(
                    m,
                    base,
                    (1.04, -0.06, 1.22),
                    (1.48, 0.18, 2.22),
                    0.17,
                    0.14,
                    ["rust", "fire", "gold"],
                )
        blade(
            m,
            (0, -0.26, 0.42),
            (0, -0.15, 0.95),
            (0, 0.42, 1.32),
            0.20,
            0.17,
            ["ruby", "amber", "gold"],
        )
