import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template import *

X0, X1 = -3.3, 3.3
LAM = 1.65
LANES = [2.3, 1.05, -0.55]
AMP = 0.36
W = 2.2
T_SWITCH, SWITCH = 10.0, 1.5
D = 19.0


def ratio(t):
    return 1.5 + (16 / 15 - 1.5) * smooth01((t - T_SWITCH) / SWITCH)


def wa(x, t): return AMP * np.sin(TAU * x / LAM - W * t)
def wb(x, t, r): return AMP * np.sin(TAU * r * x / LAM - r * W * t)


class P047Harmony(WonderLoop):
    SUBJECT = "Music"
    TOPIC = "Why Harmony Works"
    DURATION = D
    HOOK = ("Why do some notes sound beautiful together? Their waves fit. A perfect fifth vibrates 3 times for "
            "every 2, so the pattern repeats fast and your brain hears order. Mismatched notes never line up.")

    def build(self):
        t = self.t
        xs = np.linspace(X0, X1, 300)
        for y, st in zip(LANES, (0.3, 1.6, 4.0)):
            self.draw(Line([X0, y, 0], [X1, y, 0], stroke_color=WHITE, stroke_width=1, stroke_opacity=0.18), st, 0.6)

        def lane(fn, y, col, width, st, glow=False):
            def mk():
                tt = t.get_value(); f = self.k(st); g = VGroup()
                if f < 1e-3: return g
                c = VMobject(stroke_color=col, stroke_width=width).set_points_smoothly([[x, y + fn(x, tt), 0] for x in xs])
                if glow: g.add(c.copy().set_stroke(col, width + 9, opacity=0.16 * f))
                return g.add(c.set_stroke(opacity=f))
            return always_redraw(mk)
        self.add(lane(wa, LANES[0], CYAN, 4, 0.8))
        self.add(lane(lambda x, tt: wb(x, tt, ratio(tt)), LANES[1], PINK, 4, 2.0))
        self.add(lane(lambda x, tt: (wa(x, tt) + wb(x, tt, ratio(tt))) * 0.85, LANES[2], GREEN, 5, 4.4, glow=True))

        self.reveal(T("note A · 220 Hz", size=16, color=CYAN).move_to([-2.4, LANES[0] + 0.62, 0]), 0.9)
        def label_b():
            tt = t.get_value(); fk = self.k(2.1); a = stage(tt, T_SWITCH, 0.6)
            g = VGroup(T("note E · 330 Hz", size=16, color=PINK).set_opacity((1 - a) * fk),
                       T("note A♯ · 235 Hz", size=16, color=PINK).set_opacity(a * fk))
            for m in g: m.move_to([-2.4, LANES[1] + 0.62, 0])
            return g
        self.add(always_redraw(label_b))
        self.reveal(T("played together", size=16, color=GREEN).move_to([-2.4, LANES[2] + 0.72, 0]), 4.5)

        def repeats():
            tt = t.get_value(); f = self.k(6.0) * (1 - stage(tt, T_SWITCH - 0.4, 0.4))
            g = VGroup()
            if f < 1e-3: return g
            per = 2 * LAM
            off = (W * tt / TAU * LAM) % per
            for k in range(-1, 5):
                x = X0 + off + k * per
                if X0 <= x <= X1:
                    g.add(DashedLine([x, LANES[2] - 0.6, 0], [x, LANES[2] + 0.55, 0], dash_length=0.06, stroke_color=AMBER, stroke_width=2, stroke_opacity=0.8 * f))
            return g
        self.add(always_redraw(repeats))

        def verdict():
            tt = t.get_value(); fk = self.kf()
            a = self.k(6.2) * (1 - stage(tt, T_SWITCH, 0.4)); b = stage(tt, T_SWITCH + SWITCH, 0.5) * fk
            g = VGroup(
                VGroup(MathTex(r"3 : 2", font_size=40, color=GREEN), T("perfect fifth · the pattern repeats every 2 waves: sounds sweet", size=15, color=AMBER)).arrange(DOWN, buff=0.12).set_opacity(a),
                VGroup(MathTex(r"16 : 15", font_size=40, color=PINK), T("a semitone apart · barely ever lines up: sounds harsh", size=15, color=PINK)).arrange(DOWN, buff=0.12).set_opacity(b),
            )
            for m in g: m.move_to([0, -1.95, 0])
            return g
        self.add(always_redraw(verdict))
        eq = MathTex(r"\frac{f_2}{f_1}", "=", r"\text{simple ratio}", r"\;\Rightarrow\;", r"\text{harmony}", font_size=36, color=WHITE)
        eq[4].set_color(GREEN)
        eq.move_to([0, -3.1, 0])
        self.reveal(eq, 7.2)
