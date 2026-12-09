import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template2 import *


def dist(n):
    p = np.ones(6) / 6; d = np.array([1.0])
    for _ in range(n):
        d = np.convolve(d, p)
    return d          # totals n .. 6n


STAGES = [(1, 0.4), (2, 4.6), (10, 8.8)]     # (dice, start)
X0, X1, BASE, HMAX = -3.3, 3.3, -2.0, 3.9


class P114BellCurve(WonderLoop2):
    SUBJECT = "Maths"
    TOPIC = "Bell Curve"
    HOOK = ("Where does the bell curve come from? Roll one die and every number is equally likely. Add two dice and 7 "
            "wins. Add ten and the totals pile up into a perfect bell. That's why heights, test scores and errors all "
            "make the same shape.")
    CAPS = [("1 die: every number equally likely", CYAN, 0.4, 4.5),
            ("2 dice: totals near 7 are most common", AMBER, 4.6, 8.7),
            ("10 dice: the totals form a bell", GREEN, 8.8, 99)]
    FACTS = [("heights, exam scores, measuring errors: all bells", WHITE),
             ("adding up many small random things always gives a bell", GREEN),
             ("about 68% of results land within 1 'standard deviation'", AMBER)]

    def build(self):
        t = self.t
        self.reveal(Line([X0 - 0.1, BASE, 0], [X1 + 0.1, BASE, 0], stroke_color=WHITE, stroke_width=2, stroke_opacity=0.6), 0.2)
        cols = [CYAN, AMBER, GREEN]

        def bars():
            tt = t.get_value(); g = VGroup()
            for si, (n, st) in enumerate(STAGES):
                end = STAGES[si + 1][1] if si < 2 else 999
                fin = 1 - stage(tt, end - 0.1, 0.5)
                if tt < st or fin < 1e-3:
                    continue
                d = dist(n); h = d / d.max() * HMAX; k = len(d)
                w = (X1 - X0) / k
                for i, hi in enumerate(h):
                    grow = stage(tt, st + 0.25 + 2.2 * i / k, 0.9)
                    hh = max(hi * grow, 1e-3)
                    g.add(Rectangle(width=w * 0.86, height=hh, stroke_width=0).set_fill(cols[si], 0.85 * fin)
                          .move_to([X0 + w * (i + 0.5), BASE + hh / 2, 0]))
            return g
        self.add(fast_redraw(bars))

        def ticks():
            tt = t.get_value(); g = VGroup()
            for si, (n, st) in enumerate(STAGES):
                end = STAGES[si + 1][1] if si < 2 else 999
                f = stage(tt, st + 0.3, 0.5) * (1 - stage(tt, end - 0.1, 0.4))
                if f < 1e-3:
                    continue
                k = 5 * n + 1; w = (X1 - X0) / k
                lab = [n, (7 * n) // 2, 6 * n] if n > 1 else [1, 2, 3, 4, 5, 6]
                for v in lab:
                    i = v - n
                    g.add(fo(L(str(v), 18, WHITE).move_to([X0 + w * (i + 0.5), BASE - 0.3, 0]), f * 0.85))
                g.add(fo(L("total of the dice", 17, WHITE).move_to([0, BASE - 0.72, 0]), f * 0.6))
                g.add(fo(L(f"{n} {'die' if n == 1 else 'dice'}", 30, cols[si], BOLD).move_to([-2.45, 2.3, 0]), f))
            return g
        self.add(fast_redraw(ticks))

        # the smooth bell on top of the 10-dice histogram
        n = 10; d = dist(n); k = len(d); w = (X1 - X0) / k
        mu, sd = (k - 1) / 2, np.sqrt(n * 35 / 12)
        bell = FunctionGraph(lambda x: BASE + HMAX * np.exp(-0.5 * (((x - X0) / w - 0.5 - mu) / sd) ** 2),
                             x_range=[X0, X1], stroke_color=WHITE, stroke_width=5)
        self.draw(bell, 11.6, 1.6)
        self.reveal(M(r"f(x)=\frac{1}{\sqrt{2\pi}}\,e^{-x^{2}/2}", 34, WHITE).move_to([1.85, 2.1, 0]), 12.6)
