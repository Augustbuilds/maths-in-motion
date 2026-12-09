import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template import *

C0 = np.array([0, 0.75, 0])
A, CF = 2.6, 1.7
B = np.sqrt(A ** 2 - CF ** 2)
F1, F2 = C0 + LEFT * CF, C0 + RIGHT * CF
T_DRAW, DRAW = 3.2, 6.0
D = 18.0


def theta(t):
    if t < T_DRAW: return 0.0
    return TAU * (t - T_DRAW) / DRAW


def P(th): return C0 + np.array([A * np.cos(th), B * np.sin(th), 0])


class P039Ellipse(WonderLoop):
    SUBJECT = "Maths"
    TOPIC = "Ellipse"
    DURATION = D
    HOOK = ("Two pins, one loop of string, one pencil: keep the string tight and you draw a perfect ellipse. "
            "Planets orbit in exactly this shape, with the Sun sitting at one pin.")

    def build(self):
        t = self.t
        for f, c, st in ((F1, CYAN, 0.4), (F2, PINK, 0.8)):
            self.reveal(VGroup(Dot(f, radius=0.2, color=c).set_opacity(0.2), Dot(f, radius=0.09, color=c)), st)
        self.reveal(T("pin 1 (focus)", size=15, color=CYAN).move_to(F1 + DOWN * 0.4), 0.6)
        self.reveal(T("pin 2 (focus)", size=15, color=PINK).move_to(F2 + DOWN * 0.4), 1.0)

        def trace():
            tt = t.get_value(); fk = self.kf(); th = theta(tt); g = VGroup()
            if th < 1e-3: return g
            full = min(th, TAU)
            c = ParametricFunction(P, t_range=[0, full], stroke_color=GREEN, stroke_width=4.5)
            g.add(c.copy().set_stroke(GREEN, 12, opacity=0.16 * fk), c.set_stroke(opacity=fk))
            return g

        def string():
            tt = t.get_value(); fk = self.k(1.6); p = P(theta(tt))
            return VGroup(Line(F1, p, stroke_color=CYAN, stroke_width=3), Line(F2, p, stroke_color=PINK, stroke_width=3),
                          Dot(p, radius=0.1, color=WHITE)).set_opacity(fk)
        self.add(always_redraw(trace), always_redraw(string))

        def ro():
            tt = t.get_value(); fk = self.k(2.4); p = P(theta(tt))
            d1 = np.linalg.norm(p - F1); d2 = np.linalg.norm(p - F2)
            def pair(lab, v, c):
                return VGroup(MathTex(lab, font_size=32, color=c), DecimalNumber(v, num_decimal_places=2, font_size=32, color=c)).arrange(RIGHT, buff=0.1)
            g = VGroup(pair("d_1 =", d1, CYAN), pair("d_2 =", d2, PINK), pair("d_1 + d_2 =", d1 + d2, GREEN)).arrange(RIGHT, buff=0.55).move_to([0, -2.1, 0])
            return g.set_opacity(fk)
        self.add(always_redraw(ro))
        self.reveal(T("the string's length never changes", size=17, opacity=0.75).move_to([0, 3.05, 0]), 2.2)
        eq = MathTex(r"d_1", "+", r"d_2", "=", r"\text{constant}", font_size=42, color=WHITE)
        eq[0].set_color(CYAN); eq[2].set_color(PINK); eq[4].set_color(GREEN)
        eq.move_to([0, -2.95, 0])
        self.reveal(eq, T_DRAW + DRAW + 0.2)
        self.reveal(T("planets orbit the Sun in ellipses", size=16, opacity=0.6).move_to([0, -3.55, 0]), T_DRAW + DRAW + 0.7)
