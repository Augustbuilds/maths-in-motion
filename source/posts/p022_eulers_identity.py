import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template import *

O = np.array([0, 0.55, 0]); R = 1.9
T_ROT, ROT = 4.0, 4.0
D = 17.0


def th(t):
    return PI * smooth01((t - T_ROT) / ROT)


class P022EulersIdentity(WonderLoop):
    SUBJECT = "Maths"
    TOPIC = "Euler's Identity"
    DURATION = D
    HOOK = ("Five of the most important numbers in maths, e, i, π, 1 and 0, in one tiny equation. And it just "
            "means: turn halfway round a circle, then step back home.")

    def build(self):
        t = self.t
        axes = VGroup(Arrow(O + LEFT * 2.6, O + RIGHT * 2.7, buff=0, stroke_width=2.5, max_tip_length_to_length_ratio=0.03),
                      Arrow(O + DOWN * 2.3, O + UP * 2.45, buff=0, stroke_width=2.5, max_tip_length_to_length_ratio=0.03)
                      ).set_color(WHITE).set_opacity(0.55)
        self.draw(axes, 0.2, 0.8)
        self.reveal(T("real", size=15, opacity=0.6).move_to(O + RIGHT * 2.75 + DOWN * 0.25), 0.8)
        self.reveal(T("imaginary", size=15, opacity=0.6).move_to(O + UP * 2.45 + LEFT * 0.75), 0.8)
        circ = Circle(radius=R, stroke_color=WHITE, stroke_width=2, stroke_opacity=0.45).move_to(O)
        self.draw(circ, 1.2, 1.0)
        for p, s in ((RIGHT, "1"), (LEFT, "-1"), (UP, "i"), (DOWN, "-i")):
            self.reveal(MathTex(s, font_size=28, color=WHITE).set_opacity(0.7).move_to(O + p * (R + 0.3) + (UP * 0.22 if p[1] == 0 else RIGHT * 0.22)), 1.8)

        def live():
            tt = t.get_value(); f = self.kf(); a = th(tt)
            p = O + R * np.array([np.cos(a), np.sin(a), 0])
            g = VGroup()
            v = self.k(2.4)
            if v > 1e-3:
                g.add(Arrow(O, p, buff=0, stroke_width=6, color=AMBER, max_tip_length_to_length_ratio=0.1).set_opacity(v))
            if a > 0.01:
                g.add(Arc(radius=0.55, start_angle=0, angle=a, arc_center=O, stroke_color=PINK, stroke_width=4, stroke_opacity=f))
                trail = Arc(radius=R, start_angle=0, angle=a, arc_center=O, stroke_color=AMBER, stroke_width=5, stroke_opacity=0.9 * f)
                g.add(trail.copy().set_stroke(AMBER, 13, opacity=0.15 * f), trail)
            # +1 : step back home
            b = stage(tt, T_ROT + ROT + 1.2, 1.0)
            if b > 1e-3:
                s = O + LEFT * R
                g.add(Arrow(s, s + RIGHT * R * b, buff=0, stroke_width=7, color=GREEN, max_tip_length_to_length_ratio=0.12).set_opacity(f))
            g.add(Dot(p, radius=0.1, color=AMBER).set_opacity(v))
            return g
        self.add(always_redraw(live))

        def angle_ro():
            tt = t.get_value(); f = self.k(T_ROT - 0.2)
            num = DecimalNumber(th(tt) / PI, num_decimal_places=2, font_size=34, color=PINK)
            g = VGroup(MathTex(r"\theta =", font_size=34, color=PINK), num, MathTex(r"\pi", font_size=34, color=PINK)).arrange(RIGHT, buff=0.1)
            return g.move_to([2.55, 2.75, 0]).set_opacity(f)
        self.add(always_redraw(angle_ro))

        f1 = MathTex(r"e^{i\theta}", "=", r"\cos\theta", "+", r"i\sin\theta", font_size=38, color=WHITE)
        f1[0].set_color(AMBER); f1.move_to([0, -2.25, 0])
        self.reveal(f1, 2.8)
        self.reveal(T("turn by θ around the circle", size=16, color=AMBER).move_to([-2.35, 2.75, 0]), 3.0)
        f2 = MathTex(r"e^{i\pi}", "+", "1", "=", "0", font_size=60, color=WHITE)
        f2[0].set_color(AMBER); f2[2].set_color(GREEN); f2[4].set_color(GREEN)
        f2.move_to([0, -3.1, 0])
        self.reveal(f2, T_ROT + ROT + 2.4)
        self.reveal(T("half turn lands on −1 · add 1 · back to 0", size=16, opacity=0.65).move_to([0, -3.72, 0]), T_ROT + ROT + 2.9)
