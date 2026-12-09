import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template import *

O = np.array([-0.9, 0.7]); STEP = 0.06
NW = 600; NSTEP = 700
T_GO, GO = 2.4, 11.0
XR, YR = (-3.9, 2.1), (-2.0, 3.3)
rng = np.random.default_rng(6)
dirs = np.array([[1, 0], [-1, 0], [0, 1], [0, -1]]) * STEP
WALK = np.concatenate([np.zeros((NW, 1, 2)), np.cumsum(dirs[rng.integers(0, 4, (NW, NSTEP))], axis=1)], axis=1) + O
HL = [(0, CYAN), (1, PINK), (2, AMBER)]
D = 19.0


def nstep(t):
    return int(NSTEP * np.clip((t - T_GO) / GO, 0, 1))


class P065RandomWalk(WonderLoop):
    SUBJECT = "Maths"
    TOPIC = "Random Walk"
    DURATION = D
    HOOK = ("Flip a coin, step left or right, up or down. Each walker wanders aimlessly, but together they spread "
            "in a perfect circle, and the circle grows like √steps. It's how smells, heat and ink spread.")

    def build(self):
        t = self.t

        def cloud():
            tt = t.get_value(); fk = self.kf(); n = nstep(tt)
            P = WALK[:, n, :]
            op = int(200 * fk * stage(tt, 1.0, 0.8))
            cols = np.tile(rgba(WHITE, op), (NW, 1))
            return Group(raster(P, cols, XR, YR, dot=2))
        self.add(redraw_group(cloud))

        def paths():
            tt = t.get_value(); fk = self.kf(); n = nstep(tt); g = VGroup()
            if n < 2: return g
            for i, c in HL:
                pts = [[x, y, 0] for x, y in WALK[i, :n + 1:2]]
                g.add(VMobject(stroke_color=c, stroke_width=2.5, stroke_opacity=0.9 * fk).set_points_as_corners(pts),
                      Dot(pts[-1], radius=0.07, color=c).set_opacity(fk))
            r = STEP * np.sqrt(n) * 1.18
            g.add(Circle(radius=r, stroke_color=GREEN, stroke_width=3.5, stroke_opacity=0.9 * fk).move_to([O[0], O[1], 0]))
            return g
        self.add(always_redraw(paths))

        def ro():
            tt = t.get_value(); fk = self.k(T_GO); n = nstep(tt)
            g = VGroup(VGroup(T("steps", size=15, opacity=0.7), Integer(n, font_size=36, color=WHITE)).arrange(DOWN, buff=0.06),
                       VGroup(T("typical distance", size=15, color=GREEN), DecimalNumber(np.sqrt(n), num_decimal_places=1, font_size=36, color=GREEN), T("steps", size=13, opacity=0.6)).arrange(DOWN, buff=0.06))
            return g.arrange(DOWN, buff=0.5).move_to([3.05, 1.2, 0]).set_opacity(fk)
        self.add(always_redraw(ro))
        self.reveal(T("600 walkers, every step random", size=16, opacity=0.8).move_to([-0.9, 3.4, 0]).shift(DOWN * 0.3), 1.2)
        self.reveal(legend((CYAN, "3 of the walkers"), (GREEN, "spread ∝ √steps"), size=15).move_to([0, -2.45, 0]), T_GO + 0.5)
        eq = MathTex(r"\text{distance}", r"\approx", r"\sqrt{n}", font_size=42, color=WHITE)
        eq[2].set_color(GREEN)
        eq.move_to([0, -3.2, 0])
        self.reveal(eq, T_GO + 4.0)
