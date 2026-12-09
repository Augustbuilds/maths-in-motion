import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template2 import *

A = 0.78                      # O..O distance in the ice lattice
CY = 0.3
rng = np.random.default_rng(7)

# honeycomb (2-D picture of ice's hexagonal rings)
pts, sub = [], []
for i in range(-4, 5):
    for j in range(-3, 4):
        for s, off in ((0, 0.0), (1, A)):
            x = np.sqrt(3) * A * (i + 0.5 * j); y = 1.5 * A * j + off
            if abs(x) <= 2.75 and abs(y) <= 1.75:
                pts.append((x, y + CY)); sub.append(s)
ICE = np.array(pts); SUB = np.array(sub); N = len(ICE)
NB = [(i, j) for i in range(N) for j in range(i + 1, N) if abs(np.hypot(*(ICE[i] - ICE[j])) - A) < 0.05]
ICE_ANG = np.where(SUB == 0, -np.pi / 2, np.pi / 2)        # H atoms point towards two neighbours

SQ = 1 / np.sqrt(1.09)                                     # liquid packs ~9% tighter
LIQ = (ICE - [0, CY]) * SQ + [0, CY] + rng.normal(0, 0.16, (N, 2))
LIQ = LIQ[rng.permutation(N)]
LIQ[:, 0] = np.clip(LIQ[:, 0], -2.45, 2.45); LIQ[:, 1] = np.clip(LIQ[:, 1], CY - 1.5, CY + 1.5)
PH = rng.uniform(0, 2 * np.pi, (N, 4)); FR = rng.uniform(0.6, 1.3, (N, 3)); SPIN = rng.uniform(-2.5, 2.5, N)

F0, F1 = 5.2, 9.6             # freezing window


def mol(p, ang, a=1.0):
    g = VGroup()
    for s in (-1, 1):
        h = p + 0.2 * np.array([np.cos(ang + s * 0.91), np.sin(ang + s * 0.91)])
        g.add(Line([*p, 0], [*h, 0], stroke_color=WHITE, stroke_width=3, stroke_opacity=0.7 * a))
        g.add(Circle(0.085, stroke_width=0).set_fill(WHITE, a).move_to([*h, 0]))
    g.add(Circle(0.15, stroke_width=0).set_fill(PINK, a).move_to([*p, 0]))
    return g


class P144IceFloats(WonderLoop2):
    SUBJECT = "Chemistry"
    TOPIC = "Why Ice Floats"
    HOOK = ("Why does ice float? Almost every solid sinks in its own liquid, but when water freezes, hydrogen bonds lock "
            "its molecules into open hexagons. The same molecules take up about 9% more room, so ice is lighter than water.")
    CAPS = [("liquid water: molecules tumble and pack close", CYAN, 0.3, 5.1),
            ("freezing: hydrogen bonds lock them into hexagons", AMBER, 5.2, 10.0),
            ("open hexagons take more room, so ice floats", GREEN, 10.1, 99)]
    FACTS = [("ice is about 9% lighter than the same volume of water", WHITE),
             ("lakes freeze from the top down, so fish survive winter", CYAN),
             ("that's why ~90% of an iceberg hides below the surface", AMBER)]

    def build(self):
        t = self.t

        def scene():
            tt = t.get_value(); g = VGroup()
            a = stage(tt, 0.2, 0.8)
            m = smooth01((tt - F0) / (F1 - F0))
            wob = 0.13 * (1 - m) + 0.018 * m
            # outline of the space the molecules fill
            s = SQ + (1 - SQ) * m
            g.add(RoundedRectangle(corner_radius=0.15, width=6.2 * s, height=4.25 * s, stroke_color=[CYAN, GREEN][int(m > 0.5)],
                                   stroke_width=2.5, stroke_opacity=0.55 * a).move_to([0, CY, 0]))
            P = np.empty((N, 2)); ANG = np.empty(N)
            for i in range(N):
                j = np.array([np.sin(FR[i, 0] * 2.1 * tt + PH[i, 0]) + 0.5 * np.sin(FR[i, 1] * 3.3 * tt + PH[i, 1]),
                              np.cos(FR[i, 2] * 2.4 * tt + PH[i, 2]) + 0.5 * np.sin(FR[i, 0] * 2.9 * tt + PH[i, 3])])
                P[i] = LIQ[i] * (1 - m) + ICE[i] * m + wob * j
                ANG[i] = (SPIN[i] * tt + PH[i, 0]) * (1 - m) + ICE_ANG[i] * m + 0.1 * np.sin(3 * tt + PH[i, 1]) * m
            kb = stage(tt, F1 - 0.6, 1.0)
            if kb > 1e-3:
                for i, j in NB:
                    p, q = P[i], P[j]
                    for f0 in (0.3, 0.46, 0.62):
                        g.add(Line([*(p + (q - p) * f0), 0], [*(p + (q - p) * (f0 + 0.09)), 0], stroke_color=CYAN,
                                   stroke_width=4, stroke_opacity=0.9 * kb))
            for i in range(N):
                g.add(mol(P[i], ANG[i], a))
            return g
        self.add(fast_redraw(scene))

        def tag():
            tt = t.get_value(); f = stage(tt, 10.6, 0.6)
            return fo(VGroup(L("same molecules,", 20, WHITE), L("+9% volume", 26, GREEN, BOLD)).arrange(RIGHT, buff=0.2)
                      .move_to([0, -2.25, 0]), f)
        self.add(fast_redraw(tag))
        leg = VGroup(VGroup(Circle(0.12, stroke_width=0).set_fill(PINK, 1), L("oxygen", 17)).arrange(RIGHT, buff=0.12),
                     VGroup(Circle(0.08, stroke_width=0).set_fill(WHITE, 1), L("hydrogen", 17)).arrange(RIGHT, buff=0.12),
                     VGroup(VGroup(*[Line([k * 0.14, 0, 0], [k * 0.14 + 0.08, 0, 0], stroke_color=CYAN, stroke_width=4) for k in range(3)]),
                            L("hydrogen bond", 17)).arrange(RIGHT, buff=0.12)).arrange(RIGHT, buff=0.5).move_to([0, -2.82, 0])
        self.reveal(leg, 0.6)
