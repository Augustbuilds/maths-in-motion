import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template import *

f = lambda x: 1.2 + 0.7 * np.sin(1.1 * x - 0.4) + 0.12 * x
A, B = 0.3, 5.2
EXACT = float(np.trapezoid(f(np.linspace(A, B, 20001)), np.linspace(A, B, 20001)))
STEPS = [(3.6, 4), (6.0, 8), (8.0, 16), (10.0, 48)]
D = 19.0


def n_at(t):
    n = 0
    for st, k in STEPS:
        if t >= st: n = k
    return n


class P024Integral(WonderLoop):
    SUBJECT = "Maths"
    TOPIC = "Integral"
    DURATION = D
    HOOK = ("How do you measure the area under a curve? Fill it with rectangles. Make them thinner and thinner, "
            "and the error melts away. That's integration.")

    def build(self):
        t = self.t
        ax = Axes(x_range=[0, 5.6, 1], y_range=[0, 2.6, 1], x_length=6.6, y_length=3.9,
                  axis_config=dict(stroke_color=WHITE, stroke_width=2, stroke_opacity=0.6, include_tip=True, tip_length=0.14,
                                   tip_width=0.14, include_ticks=False)).move_to([0.05, 0.75, 0])
        self.draw(ax.copy(), 0.2, 0.8)
        curve = ax.plot(f, x_range=[0.05, 5.5], color=GREEN, stroke_width=5)
        self.draw(VGroup(curve.copy().set_stroke(GREEN, 13, opacity=0.18), curve), 0.9, 1.2)
        self.reveal(MathTex("f(x)", font_size=30, color=GREEN).move_to(ax.c2p(5.3, 2.35)), 1.6)
        for x, s in ((A, "a"), (B, "b")):
            self.reveal(VGroup(DashedLine(ax.c2p(x, 0), ax.c2p(x, f(x)), dash_length=0.06, stroke_color=WHITE, stroke_width=1.5, stroke_opacity=0.5),
                               MathTex(s, font_size=30, color=WHITE).move_to(ax.c2p(x, 0) + DOWN * 0.3)), 2.2)
        shade = ax.get_area(ax.plot(f, x_range=[0.05, 5.5]), x_range=[A, B], color=GREEN, opacity=0.14)
        self.reveal(shade, 2.8)

        def rects():
            tt = t.get_value(); fk = self.kf(); n = n_at(tt)
            g = VGroup()
            if n == 0: return g
            st = [s for s, k in STEPS if k == n][0]
            a = stage(tt, st, 0.6)
            w = (B - A) / n
            for i in range(n):
                x = A + i * w; h = f(x + w / 2)
                col = CYAN if i % 2 == 0 else PINK
                r = Rectangle(width=ax.c2p(w, 0)[0] - ax.c2p(0, 0)[0], height=(ax.c2p(0, h)[1] - ax.c2p(0, 0)[1]) * a,
                              stroke_color=BLACK, stroke_width=0.8 if n < 40 else 0.3, fill_color=col, fill_opacity=0.75 * fk)
                r.move_to(ax.c2p(x + w / 2, 0), aligned_edge=DOWN)
                g.add(r)
            return g
        self.add(always_redraw(rects))

        def readout():
            tt = t.get_value(); fk = self.k(STEPS[0][0])
            n = max(n_at(tt), 1); w = (B - A) / n
            s = sum(f(A + (i + 0.5) * w) * w for i in range(n))
            err = abs(s - EXACT)
            g = VGroup(
                VGroup(T("rectangles:", size=18, opacity=0.8), MathTex(str(n), font_size=34, color=WHITE)).arrange(RIGHT, buff=0.14),
                VGroup(T("sum of areas:", size=18, color=CYAN), DecimalNumber(s, num_decimal_places=4, font_size=34, color=CYAN)).arrange(RIGHT, buff=0.14),
                VGroup(T("error:", size=18, color=PINK), DecimalNumber(err, num_decimal_places=4, font_size=34, color=PINK)).arrange(RIGHT, buff=0.14),
            ).arrange(RIGHT, buff=0.5).move_to([0, -1.85, 0]).scale(0.92)
            return g.set_opacity(fk)
        self.add(always_redraw(readout))

        eq = MathTex(r"\text{Area}", "=", r"\int_a^b f(x)\,dx", "=", r"\lim_{n\to\infty}\sum_{i=1}^{n} f(x_i)\,\Delta x", font_size=36, color=WHITE)
        eq[0].set_color(GREEN); eq[2].set_color(GREEN)
        eq.move_to([0, -2.95, 0])
        self.reveal(eq, 12.0)
