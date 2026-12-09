import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template import *

C0 = np.array([0.45, 0.25, 0]); AX, AY = 2.3, 2.0
FA, FB = 3, 2                    # x-frequency : y-frequency
SPD = 0.32                       # cycles of the slow wave per second
T_DRAW, DRAW = 3.0, 1 / SPD      # one full closed curve
T_MORPH = T_DRAW + DRAW + 0.8
D = 18.0


def delta(t):
    return PI / 2 + (0 if t < T_MORPH else 0.35 * (t - T_MORPH))


def xy(s, t):
    """s = time along the curve (seconds of drawing)."""
    w = TAU * SPD
    return C0 + np.array([AX * np.sin(FA * w * s + delta(t)), AY * np.sin(FB * w * s), 0])


class P029Lissajous(WonderLoop):
    SUBJECT = "Maths"
    TOPIC = "Lissajous Curves"
    DURATION = D
    HOOK = ("Shake a pen side to side 3 times while moving it up and down 2 times. The two simple rhythms weave "
            "one knot-like curve. Old oscilloscopes used these to compare musical notes.")

    def build(self):
        t = self.t
        top_track = Line(C0 + np.array([-AX, AY + 0.55, 0]), C0 + np.array([AX, AY + 0.55, 0]), stroke_color=CYAN, stroke_width=2, stroke_opacity=0.4)
        left_track = Line(C0 + np.array([-AX - 0.55, -AY, 0]), C0 + np.array([-AX - 0.55, AY, 0]), stroke_color=PINK, stroke_width=2, stroke_opacity=0.4)
        self.draw(top_track, 0.3, 0.6); self.draw(left_track, 0.7, 0.6)
        self.reveal(MathTex(r"x = \sin(3t + \delta)", font_size=28, color=CYAN).move_to(C0 + np.array([0, AY + 0.95, 0])), 1.0)
        self.reveal(MathTex(r"y = \sin(2t)", font_size=28, color=PINK).rotate(PI / 2).move_to(C0 + np.array([-AX - 1.0, 0, 0])), 1.4)

        def pens():
            tt = t.get_value(); fk = self.k(1.8)
            s = max(tt - T_DRAW, 0) if tt < T_MORPH else (tt - T_DRAW)
            p = xy(s, tt)
            g = VGroup(Dot([p[0], C0[1] + AY + 0.55, 0], radius=0.1, color=CYAN), Dot([C0[0] - AX - 0.55, p[1], 0], radius=0.1, color=PINK))
            b = self.k(T_DRAW - 0.4)
            g.add(DashedLine([p[0], C0[1] + AY + 0.55, 0], p, dash_length=0.06, stroke_color=CYAN, stroke_width=1.2, stroke_opacity=0.45 * b),
                  DashedLine([C0[0] - AX - 0.55, p[1], 0], p, dash_length=0.06, stroke_color=PINK, stroke_width=1.2, stroke_opacity=0.45 * b),
                  Dot(p, radius=0.09, color=WHITE).set_opacity(b))
            return g.set_opacity(fk) if fk < 1 else g
        def curve():
            tt = t.get_value(); fk = self.kf(); g = VGroup()
            if tt < T_DRAW: return g
            s_end = min(tt - T_DRAW, DRAW)
            ss = np.linspace(0, s_end, max(int(s_end * 160), 2))
            if tt >= T_MORPH:
                ss = np.linspace(0, DRAW, 500)
            c = VMobject(stroke_color=GREEN, stroke_width=4).set_points_smoothly([xy(s, tt) for s in ss])
            g.add(c.copy().set_stroke(GREEN, 12, opacity=0.16 * fk), c.set_stroke(opacity=fk))
            return g
        self.add(always_redraw(curve), always_redraw(pens))

        self.reveal(T("ratio 3 : 2", size=18, color=GREEN, weight=MEDIUM).move_to([2.9, -2.35, 0]), T_DRAW + DRAW)
        self.reveal(T("now shift the timing (δ)", size=16, opacity=0.65).move_to([-1.9, -2.35, 0]), T_MORPH)
        self.reveal(legend((CYAN, "side to side"), (PINK, "up and down"), (GREEN, "the path"), size=16).move_to([0, -3.1, 0]), 2.0)
