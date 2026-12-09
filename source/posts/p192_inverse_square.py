import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template2 import *

SRC = np.array([-3.5, -0.05])
D1 = 1.65                                  # distance step on screen
H1 = 0.4                                  # half-size of the first square
SK = 0.35                                  # perspective skew of the squares
rng = np.random.default_rng(2)
NPH = 260
PU = rng.uniform(-1, 1, (NPH, 2)); PPH = rng.uniform(0, 1, NPH)


def panel_pts(n):
    x = SRC[0] + n * D1; h = H1 * n
    # a square seen at an angle: a parallelogram
    return [np.array([x - SK * h, SRC[1] - h]), np.array([x + SK * h, SRC[1] - h * 0.55]),
            np.array([x + SK * h, SRC[1] + h * 1.45]), np.array([x - SK * h, SRC[1] + h])]


class P192InverseSquare(WonderLoop2):
    SUBJECT = "Physics"
    TOPIC = "Inverse-Square Law"
    HOOK = ("The inverse-square law: light, radio, gravity, anything spreading out from a point, gets weaker with the "
            "square of the distance. Twice as far, the same energy is spread over 4 times the area, so it's a quarter as "
            "strong; three times as far, a ninth. It's why satellite signals are so faint by the time they reach you.")
    CAPS = [("light spreads out from a source", WHITE, 0.3, 4.6),
            ("twice as far: 4 times the area. 3 times: 9 times", AMBER, 4.7, 9.6),
            ("so the strength falls as 1 / distance²", GREEN, 9.7, 99)]
    FACTS = [("gravity and radio signals follow the same rule", WHITE),
             ("sunlight at Mars is under half as bright as at Earth", AMBER),
             ("a lamp twice as far away looks a quarter as bright", CYAN)]

    def build(self):
        t = self.t
        self.reveal(VGroup(Circle(0.16, stroke_width=0).set_fill(AMBER, 1).move_to([*SRC, 0]), Circle(0.3, stroke_width=0).set_fill(AMBER, 0.25).move_to([*SRC, 0])), 0.1)

        def scene():
            tt = t.get_value(); g = VGroup(); a = stage(tt, 0.2, 0.5)
            far = panel_pts(3)
            for c in far:
                g.add(Line([*SRC, 0], [*c, 0], stroke_color=AMBER, stroke_width=1.5, stroke_opacity=0.35 * a))
            # photons streaming out
            for i in range(NPH):
                f = (tt * 0.5 + PPH[i]) % 1.0
                n = 3.3 * f
                P = panel_pts(max(n, 0.01))
                u, v = (PU[i] + 1) / 2
                p = P[0] + (P[1] - P[0]) * u + (P[3] - P[0]) * v
                g.add(Dot([*p, 0], radius=0.025, color=AMBER).set_opacity(0.8 * a * min(1, f * 5)))
            # the three squares, each split into n x n cells
            for n, st in ((1, 1.0), (2, 4.9), (3, 6.6)):
                k = stage(tt, st, 0.6)
                if k < 1e-3:
                    continue
                P = panel_pts(n)
                g.add(Polygon(*[[*p, 0] for p in P], stroke_color=WHITE, stroke_width=3).set_fill(AMBER, 0.55 / n ** 2).set_stroke(opacity=k).set_fill(opacity=0.55 / n ** 2 * k))
                for j in range(1, n):
                    f = j / n
                    g.add(Line([*(P[0] + (P[1] - P[0]) * f), 0], [*(P[3] + (P[2] - P[3]) * f), 0], stroke_color=WHITE, stroke_width=1.5).set_stroke(opacity=0.7 * k))
                    g.add(Line([*(P[0] + (P[3] - P[0]) * f), 0], [*(P[1] + (P[2] - P[1]) * f), 0], stroke_color=WHITE, stroke_width=1.5).set_stroke(opacity=0.7 * k))
                g.add(fo(VGroup(L(f"distance {n}", 18, WHITE), L(f"{n * n} square{'s' if n > 1 else ''}", 20, AMBER, BOLD),
                                L({1: "1", 2: "¼", 3: "1/9"}[n], 26, GREEN, BOLD)).arrange(DOWN, buff=0.06)
                         .move_to([P[0][0] + (P[1][0] - P[0][0]) / 2, -2.0, 0]), k))
            g.add(fo(L("brightness", 18, GREEN, BOLD).move_to([-3.25, -2.38, 0]), stage(tt, 1.0, 0.6)))
            # 1/r^2 curve
            kg = stage(tt, 10.0, 0.6)
            if kg > 1e-3:
                x0, y0 = 2.45, -2.5
                g.add(fo(VGroup(Arrow([x0, y0, 0], [3.9, y0, 0], buff=0, stroke_width=3, color=WHITE, max_tip_length_to_length_ratio=0.06),
                                Arrow([x0, y0, 0], [x0, y0 + 1.6, 0], buff=0, stroke_width=3, color=WHITE, max_tip_length_to_length_ratio=0.08),
                                L("distance", 14, WHITE).move_to([3.45, y0 - 0.2, 0]), L("strength", 14, GREEN).move_to([x0 + 0.45, y0 + 1.72, 0])), kg))
                rs = np.linspace(0.6, 3.3, 80)
                pts = [[x0 + (r - 0.6) / 2.7 * 1.35, y0 + 1.4 * (0.6 / r) ** 2 + 0.03, 0] for r in rs]
                n = max(2, int(len(pts) * stage(tt, 10.2, 1.2)))
                g.add(VMobject(stroke_color=GREEN, stroke_width=4).set_points_smoothly(pts[:n]))
                g.add(fo(M(r"\propto \frac{1}{d^2}", 32, GREEN).move_to([3.35, y0 + 1.05, 0]), stage(tt, 11.0, 0.5)))
            return g
        self.add(fast_redraw(scene))
