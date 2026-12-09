import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template import *

G = 0.62                               # screen units per grid unit
O = np.array([-2.5, -1.35, 0])
AV = np.array([4.0, 1.5])
BLEN = 3.2
B_ANG0 = np.deg2rad(62)
T_SLIDE, SLIDE = 4.2, 1.4
T_RES = 6.2
T_TURN = 9.0
D = 18.0


def bvec(t):
    a = B_ANG0 + (0 if t < T_TURN else 0.55 * np.sin(TAU * (t - T_TURN) / 7.0) * smooth01((t - T_TURN) / 0.8))
    return BLEN * np.array([np.cos(a), np.sin(a)])


def S(v): return O + np.array([v[0] * G, v[1] * G, 0])


class P037Vectors(WonderLoop):
    SUBJECT = "Maths"
    TOPIC = "Vector Addition"
    DURATION = D
    HOOK = ("A plane flies east, the wind blows north-east. Where does it actually go? Put the arrows tip to "
            "tail and draw one arrow from start to finish. That's vector addition.")

    def build(self):
        t = self.t
        grid = VGroup(*[Line(S((x, -0.5)), S((x, 7.4)), stroke_color=WHITE, stroke_width=1, stroke_opacity=0.1) for x in range(0, 10)],
                      *[Line(S((-0.5, y)), S((9.4, y)), stroke_color=WHITE, stroke_width=1, stroke_opacity=0.1) for y in range(0, 8)])
        self.reveal(grid, 0.2, 0.8)
        self.reveal(Dot(O, radius=0.07, color=WHITE), 0.5)

        def arrows():
            tt = t.get_value(); fk = self.kf(); g = VGroup()
            b = bvec(tt)
            ka = stage(tt, 1.0, 0.7); kb = stage(tt, 2.2, 0.7)
            sl = smooth01((tt - T_SLIDE) / SLIDE)
            if ka > 1e-3:
                g.add(Arrow(S((0, 0)), S(AV * ka), buff=0, stroke_width=6, color=CYAN, max_tip_length_to_length_ratio=0.12).set_opacity(fk))
            if kb > 1e-3:
                start = AV * sl
                # ghost of b at the origin once it has moved
                if sl > 0:
                    g.add(DashedLine(S((0, 0)), S(b), dash_length=0.07, stroke_color=PINK, stroke_width=2, stroke_opacity=0.35 * fk * sl))
                    g.add(DashedLine(S(b), S(AV + b), dash_length=0.07, stroke_color=CYAN, stroke_width=2, stroke_opacity=0.35 * fk * self.k(T_RES + 0.6)))
                g.add(Arrow(S(start), S(start + b * kb), buff=0, stroke_width=6, color=PINK, max_tip_length_to_length_ratio=0.12).set_opacity(fk))
            kr = stage(tt, T_RES, 0.9)
            if kr > 1e-3:
                r = AV + b
                ar = Arrow(S((0, 0)), S(r * kr), buff=0, stroke_width=7, color=GREEN, max_tip_length_to_length_ratio=0.1)
                g.add(ar.copy().set_stroke(GREEN, 16, opacity=0.15 * fk), ar.set_opacity(fk))
            return g
        self.add(always_redraw(arrows))

        def labels():
            tt = t.get_value(); fk = self.kf(); b = bvec(tt); sl = smooth01((tt - T_SLIDE) / SLIDE)
            g = VGroup(MathTex(r"\vec a", font_size=36, color=CYAN).move_to(S(AV / 2) + DOWN * 0.3 + RIGHT * 0.1).set_opacity(self.k(1.5)),
                       MathTex(r"\vec b", font_size=36, color=PINK).move_to(S(AV * sl + b / 2) + RIGHT * 0.3).set_opacity(self.k(2.7)),
                       MathTex(r"\vec a + \vec b", font_size=36, color=GREEN).move_to(S((AV + b) / 2) + UP * 0.3 + LEFT * 0.55).set_opacity(self.k(T_RES + 0.6)))
            return g
        self.add(always_redraw(labels))
        self.reveal(T("tip to tail", size=17, opacity=0.75).move_to([0, 3.05, 0]), T_SLIDE)

        def ro():
            tt = t.get_value(); fk = self.k(T_RES + 0.8); b = bvec(tt); r = AV + b
            def v(sym, vec, c):
                return MathTex(sym + rf" = ({vec[0]:.1f},\ {vec[1]:.1f})", font_size=30, color=c)
            g = VGroup(v(r"\vec a", AV, CYAN), v(r"\vec b", b, PINK), v(r"\vec a+\vec b", r, GREEN)).arrange(RIGHT, buff=0.45)
            if g.width > 7.4: g.scale_to_fit_width(7.4)
            return g.move_to([0, -2.4, 0]).set_opacity(fk)
        self.add(always_redraw(ro))
        eq = MathTex(r"\vec a + \vec b", "=", r"(a_x + b_x,\ a_y + b_y)", font_size=38, color=WHITE)
        eq[0].set_color(GREEN)
        eq.move_to([0, -3.2, 0])
        self.reveal(eq, T_RES + 1.4)
