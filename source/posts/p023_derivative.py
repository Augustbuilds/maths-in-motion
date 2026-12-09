import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template import *

f = lambda x: 0.32 * x ** 3 - 1.1 * x
df = lambda x: 0.96 * x ** 2 - 1.1
XR = (-2.3, 2.3)
T_MOVE, MOVE = 3.8, 8.0
D = 18.0


def xpos(t):
    a = smooth01((t - T_MOVE) / MOVE)
    return XR[0] + 0.1 + (XR[1] - XR[0] - 0.2) * a


class P023Derivative(WonderLoop):
    SUBJECT = "Maths"
    TOPIC = "Derivative"
    DURATION = D
    HOOK = ("A derivative is just the steepness of a curve at one point. Slide along the curve, record the "
            "slope, and you draw a brand new graph: the derivative.")

    def build(self):
        t = self.t
        top = Axes(x_range=[-2.5, 2.5, 1], y_range=[-2, 2, 1], x_length=6.4, y_length=2.6,
                   axis_config=dict(stroke_color=WHITE, stroke_width=1.8, stroke_opacity=0.5, include_tip=False, include_ticks=False)
                   ).move_to([0, 1.55, 0])
        bot = Axes(x_range=[-2.5, 2.5, 1], y_range=[-1.5, 4, 1], x_length=6.4, y_length=2.1,
                   axis_config=dict(stroke_color=WHITE, stroke_width=1.8, stroke_opacity=0.5, include_tip=False, include_ticks=False)
                   ).move_to([0, -1.55, 0])
        self.draw(top.copy(), 0.2, 0.8)
        curve = top.plot(f, x_range=XR, color=CYAN, stroke_width=4)
        self.draw(curve, 0.9, 1.2)
        self.reveal(MathTex("f(x)", font_size=30, color=CYAN).move_to(top.c2p(2.35, 1.75)), 1.6)

        def tangent():
            tt = t.get_value(); fk = self.k(2.4)
            x = xpos(tt); y = f(x); m = df(x)
            g = VGroup()
            if fk < 1e-3: return g
            dx = 0.9 / np.sqrt(1 + (m * 2.6 / 4 / (6.4 / 5)) ** 2)
            ln = Line(top.c2p(x - dx, y - m * dx), top.c2p(x + dx, y + m * dx), stroke_color=AMBER, stroke_width=4)
            g.add(ln.set_stroke(opacity=fk), Dot(top.c2p(x, y), radius=0.08, color=WHITE).set_opacity(fk))
            return g
        self.add(always_redraw(tangent))
        self.reveal(T("tangent line", size=16, color=AMBER).move_to([-2.6, 2.95, 0]), 2.6)

        def slope_ro():
            tt = t.get_value(); fk = self.k(3.0)
            num = DecimalNumber(df(xpos(tt)), num_decimal_places=2, include_sign=True, font_size=32, color=AMBER)
            g = VGroup(T("slope =", size=18, color=AMBER), num).arrange(RIGHT, buff=0.12)
            return g.move_to([2.3, -0.3, 0]).set_opacity(fk)
        self.add(always_redraw(slope_ro))

        self.draw(bot.copy(), 3.2, 0.8)
        def dtrace():
            tt = t.get_value(); fk = self.kf()
            x = xpos(tt); g = VGroup()
            if tt < T_MOVE: return g
            xs = np.linspace(XR[0] + 0.1, x, max(int((x - XR[0]) * 60), 2))
            c = VMobject(stroke_color=PINK, stroke_width=4).set_points_as_corners([bot.c2p(a, df(a)) for a in xs])
            g.add(c.copy().set_stroke(PINK, 12, opacity=0.15 * fk), c.set_stroke(opacity=fk))
            g.add(DashedLine(top.c2p(x, f(x)), bot.c2p(x, df(x)), dash_length=0.06, stroke_color=WHITE, stroke_width=1.2, stroke_opacity=0.35 * fk),
                  Dot(bot.c2p(x, df(x)), radius=0.08, color=PINK).set_opacity(fk))
            return g
        self.add(always_redraw(dtrace))
        self.reveal(MathTex("f'(x)", font_size=30, color=PINK).move_to(bot.c2p(-2.25, -1.05)), T_MOVE + 0.5)
        self.reveal(T("slope, plotted point by point", size=16, color=PINK).move_to([-2.2, -0.35, 0]), T_MOVE + 0.5)

        eq = MathTex(r"f'(x)", "=", r"\lim_{h\to 0}", r"\frac{f(x+h)-f(x)}{h}", font_size=34, color=WHITE)
        eq[0].set_color(PINK); eq.move_to([0, -3.2, 0])
        self.reveal(eq, T_MOVE + MOVE + 0.3)
