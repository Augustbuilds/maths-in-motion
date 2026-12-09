import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template import *

U = 1.1                          # one diameter on screen
RR = U / 2
LY = -0.55                       # number line
X0 = -1.75
T_ROLL, ROLL = 3.6, 4.2
D = 18.0


def roll(t):
    return PI * smooth01((t - T_ROLL) / ROLL)     # distance rolled, in diameters (0 -> pi)


class P013Pi(WonderLoop):
    SUBJECT = "Maths"
    TOPIC = "Pi (π)"
    DURATION = D
    HOOK = ("Roll a circle exactly once and measure how far it went. It's always a little more than 3 times "
            "its width: 3.14159… and the digits never end. That number is π.")

    def build(self):
        t = self.t
        line = Line([-3.6, LY, 0], [3.6, LY, 0], stroke_color=WHITE, stroke_width=2.5, stroke_opacity=0.7)
        self.draw(line, 0.2, 0.9)
        for k in range(4):
            x = X0 + k * U
            tick = Line([x, LY - 0.1, 0], [x, LY + 0.1, 0], stroke_color=WHITE, stroke_width=2.5)
            self.reveal(VGroup(tick, MathTex(str(k), font_size=30, color=WHITE).next_to(tick, DOWN, buff=0.12)), 0.6 + 0.2 * k)

        def wheel():
            tt = t.get_value(); f = self.kf()
            d = roll(tt)
            cx = X0 + d * U
            c = np.array([cx, LY + RR, 0])
            phi = -d * 2                        # rotation angle (rad) : distance / radius
            g = VGroup()
            a = stage(tt, 1.4, 0.9)
            if a < 1e-3: return g
            # rim: unrolled part turns into the green line, the rest stays on the circle
            frac = d / PI
            start = -PI / 2 + phi
            if frac < 0.999:
                rim = Arc(radius=RR, start_angle=start, angle=-(TAU * (1 - frac)) * a, arc_center=c,
                          stroke_color=GREEN, stroke_width=5, stroke_opacity=f)
                g.add(rim.copy().set_stroke(GREEN, 13, opacity=0.18 * f), rim)
            # diameter
            b = self.k(2.2)
            dia = Line(c + RR * np.array([np.cos(phi + PI / 2), np.sin(phi + PI / 2), 0]),
                       c - RR * np.array([np.cos(phi + PI / 2), np.sin(phi + PI / 2), 0]),
                       stroke_color=CYAN, stroke_width=4, stroke_opacity=b)
            g.add(dia)
            # the marked point (starts touching the line)
            p = c + RR * np.array([np.cos(start), np.sin(start), 0])
            g.add(Dot(p, radius=0.08, color=AMBER).set_opacity(stage(tt, 2.8) * f))
            g.add(Dot(c, radius=0.035, color=WHITE).set_opacity(a * f))
            return g

        def unrolled():
            tt = t.get_value(); f = self.kf()
            d = roll(tt)
            if d < 1e-3: return VGroup()
            ln = Line([X0, LY, 0], [X0 + d * U, LY, 0], stroke_color=GREEN, stroke_width=6, stroke_opacity=f)
            return VGroup(ln.copy().set_stroke(GREEN, 15, opacity=0.2 * f), ln)

        def cycloid():
            tt = t.get_value(); f = self.k(T_ROLL)
            d = roll(tt)
            if d < 0.02: return VGroup()
            ss = np.linspace(0, d, 120)
            pts = [[X0 + s * U - RR * np.sin(2 * s), LY + RR - RR * np.cos(2 * s), 0] for s in ss]
            return VMobject(stroke_color=AMBER, stroke_width=2, stroke_opacity=0.45 * f).set_points_smoothly(pts)

        def ghost():
            tt = t.get_value(); d = roll(tt)
            return Circle(radius=RR, stroke_color=WHITE, stroke_width=1.5).move_to([X0 + d * U, LY + RR, 0]).set_stroke(opacity=0.3 * self.k(1.4))
        self.add(always_redraw(ghost), always_redraw(unrolled), always_redraw(cycloid), always_redraw(wheel))
        self.reveal(T("diameter = 1", size=17, color=CYAN).move_to([X0, LY + U + 0.35, 0]), 2.2)

        # pi mark
        xp = X0 + PI * U
        pm = VGroup(Line([xp, LY - 0.14, 0], [xp, LY + 0.14, 0], stroke_color=GREEN, stroke_width=4),
                    MathTex(r"\pi", font_size=44, color=GREEN).move_to([xp + 0.3, LY + 0.35, 0]))
        self.reveal(pm, T_ROLL + ROLL + 0.1)
        self.reveal(T("one full turn", size=17, color=GREEN).move_to([X0 + PI * U / 2, LY - 0.95, 0]), T_ROLL + ROLL + 0.4)

        # digits + formula
        digits = MathTex(r"\pi = 3.14159\,26535\,89793\ldots", font_size=46, color=WHITE)
        digits[0][0].set_color(GREEN)
        digits.move_to([0, 1.85, 0])
        self.reveal(digits, T_ROLL + ROLL + 0.9)
        form = MathTex(r"\text{circumference}", "=", r"\pi", r"\times", r"\text{diameter}", font_size=38, color=WHITE)
        form[0].set_color(GREEN); form[2].set_color(GREEN); form[4].set_color(CYAN)
        form.move_to([0, -2.6, 0])
        self.reveal(form, T_ROLL + ROLL + 1.5)
        self.reveal(T("amber = path of one point on the rim", size=16, opacity=0.6).move_to([0, -3.35, 0]), T_ROLL + 1.0)
