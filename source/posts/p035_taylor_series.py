import os, sys
from math import factorial
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template import *

ORDERS = [1, 3, 5, 7]
COLS = [CYAN, PINK, AMBER, GREEN]
T_TERMS = [3.2, 5.2, 7.2, 9.2]
D = 18.0


def P(x, n):
    return sum((-1) ** k * x ** (2 * k + 1) / factorial(2 * k + 1) for k in range((n + 1) // 2))


class P035TaylorSeries(WonderLoop):
    SUBJECT = "Maths"
    TOPIC = "Taylor Series"
    DURATION = D
    HOOK = ("How does a calculator know sin(x)? It adds simple powers of x. Each extra term hugs the true curve "
            "a little further out. That's a Taylor series.")

    def build(self):
        t = self.t
        ax = Axes(x_range=[-7, 7, PI], y_range=[-2.2, 2.2, 1], x_length=7.2, y_length=3.7,
                  axis_config=dict(stroke_color=WHITE, stroke_width=1.8, stroke_opacity=0.5, include_tip=False, include_ticks=False)).move_to([0, 0.75, 0])
        self.draw(ax.copy(), 0.2, 0.8)
        sinc = ax.plot(np.sin, x_range=[-7, 7], color=WHITE, stroke_width=4)
        self.draw(sinc, 0.9, 1.3)
        self.reveal(MathTex(r"\sin x", font_size=32, color=WHITE).move_to(ax.c2p(5.6, 1.55)), 1.8)

        for n, c, st in zip(ORDERS, COLS, T_TERMS):
            xs = np.linspace(-7, 7, 2000)
            ok = np.abs(P(xs, n)) < 2.15
            # largest symmetric interval around 0 where the polynomial stays on screen
            lim = 7.0
            for x in np.linspace(0, 7, 1400):
                if abs(P(x, n)) > 2.15: lim = x; break
            cur = ax.plot(lambda x, n=n: P(x, n), x_range=[-lim, lim], color=c, stroke_width=4)
            self.draw(VGroup(cur.copy().set_stroke(c, 11, opacity=0.14), cur), st, 1.3)

        eq = MathTex(r"\sin x", "=", "x", r"-\frac{x^3}{3!}", r"+\frac{x^5}{5!}", r"-\frac{x^7}{7!}", r"+\cdots", font_size=44, color=WHITE)
        for i, c in zip((2, 3, 4, 5), COLS): eq[i].set_color(c)
        eq.move_to([0, -2.1, 0])
        self.reveal(VGroup(eq[0], eq[1]), 2.4)
        for i, st in zip((2, 3, 4, 5), T_TERMS): self.reveal(eq[i], st - 0.2)
        self.reveal(eq[6], T_TERMS[-1] + 0.8)

        def cap():
            tt = t.get_value(); fk = self.kf(); g = VGroup()
            names = ["1 term", "2 terms", "3 terms", "4 terms"]
            for i, (st, nm, c) in enumerate(zip(T_TERMS, names, COLS)):
                end = T_TERMS[i + 1] if i < 3 else D
                o = stage(tt, st, 0.4) * (1 - stage(tt, end, 0.3))
                g.add(T(nm + (" : a straight line" if i == 0 else " : hugs the curve further"), size=17, color=c).move_to([0, 3.05, 0]).set_opacity(o * fk))
            return g
        self.add(always_redraw(cap))
        self.reveal(T("more terms → exact, for every x", size=17, opacity=0.65).move_to([0, -3.2, 0]), T_TERMS[-1] + 1.3)
