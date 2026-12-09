import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template import *

V0 = np.array([0, -1.75, 0])
PF = 0.8                                   # focal length
F = V0 + UP * PF
XS = np.linspace(-2.8, 2.8, 9)
YTOP = 2.85
T_RAYS, GAP, TRAVEL = 3.0, 0.45, 1.3
D = 17.0


def py(x): return V0[1] + x ** 2 / (4 * PF)


class P038Parabola(WonderLoop):
    SUBJECT = "Maths"
    TOPIC = "Parabola's Focus"
    DURATION = D
    HOOK = ("Every ray that falls straight into a parabola bounces to the same single point: the focus. That's "
            "why satellite dishes, telescopes and car headlights are shaped like this.")

    def build(self):
        t = self.t
        par = ParametricFunction(lambda s: np.array([s, py(s), 0]), t_range=[-3.25, 3.25], stroke_color=WHITE, stroke_width=4)
        self.draw(par, 0.3, 1.2)
        self.reveal(T("parabola", size=16, opacity=0.6).move_to([2.35, py(3.2) + 0.1, 0]), 1.2)

        def rays():
            tt = t.get_value(); fk = self.kf(); g = VGroup()
            for i, x in enumerate(XS):
                st = T_RAYS + i * GAP
                a = np.clip((tt - st) / TRAVEL, 0, 1)
                if a <= 0: continue
                hit = np.array([x, py(x), 0]); top = np.array([x, YTOP, 0])
                L1 = YTOP - hit[1]; L2 = np.linalg.norm(F - hit); s = a * (L1 + L2)
                if s <= L1:
                    g.add(Line(top, top + DOWN * s, stroke_color=AMBER, stroke_width=3, stroke_opacity=0.9 * fk))
                else:
                    g.add(Line(top, hit, stroke_color=AMBER, stroke_width=3, stroke_opacity=0.9 * fk))
                    e = hit + (F - hit) * (s - L1) / L2
                    g.add(Line(hit, e, stroke_color=CYAN, stroke_width=3, stroke_opacity=0.9 * fk))
                    g.add(Dot(hit, radius=0.045, color=WHITE).set_opacity(fk))
            return g
        self.add(always_redraw(rays))

        def focus():
            tt = t.get_value(); fk = self.k(2.0)
            first = T_RAYS + TRAVEL
            pulse = 1 + 0.35 * stage(tt, first, 0.2) * (1 - stage(tt, first + 0.3, 0.8))
            return VGroup(Dot(F, radius=0.3 * pulse, color=GREEN).set_opacity(0.18 * fk), Dot(F, radius=0.11, color=GREEN).set_opacity(fk))
        self.add(always_redraw(focus))
        self.reveal(T("focus", size=18, color=GREEN, weight=MEDIUM).move_to(F + RIGHT * 0.6 + DOWN * 0.02), 2.2)

        self.reveal(legend((AMBER, "incoming rays"), (CYAN, "reflected rays"), size=16).move_to([0, -2.45, 0]), T_RAYS + 0.4)
        eq = MathTex(r"y", "=", r"\frac{x^2}{4p}", font_size=40, color=WHITE)
        eq.move_to([-2.0, -3.2, 0])
        self.reveal(eq, T_RAYS + 9 * GAP + TRAVEL)
        self.reveal(T("p = distance from the bottom to the focus", size=15, opacity=0.6).move_to([1.3, -3.2, 0]), T_RAYS + 9 * GAP + TRAVEL + 0.3)
        self.reveal(T("dishes · telescopes · headlights", size=17, opacity=0.8).move_to([0, 3.15, 0]), T_RAYS + 9 * GAP + TRAVEL + 0.8)
