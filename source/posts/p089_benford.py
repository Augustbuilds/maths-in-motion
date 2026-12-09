import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template import *

KMAX = 500
POW = [str(2 ** k) for k in range(1, KMAX + 1)]
LEAD = np.array([int(s[0]) for s in POW])
CUM = np.zeros((KMAX + 1, 10), int)
for k in range(KMAX):
    CUM[k + 1] = CUM[k]; CUM[k + 1, LEAD[k]] += 1
BEN = np.log10(1 + 1 / np.arange(1, 10))
T_RUN, RUN = 3.4, 10.0
D = 18.5
YMAX = 0.35


def kcount(t):
    u = np.clip((t - T_RUN) / RUN, 0, 1)
    return int(round(KMAX * u ** 2.2))


class P089Benford(WonderLoop):
    SUBJECT = "Maths"
    TOPIC = "Benford's Law"
    DURATION = D
    HOOK = ("In real-world numbers, about 30% start with a 1 and fewer than 5% start with a 9. Populations, "
            "prices, river lengths, powers of 2. Tax auditors use this odd pattern to catch faked accounts.")

    def build(self):
        t = self.t
        ax = Axes(x_range=[0.4, 9.6, 1], y_range=[0, YMAX, 0.1], x_length=6.4, y_length=3.3,
                  axis_config=dict(stroke_color=WHITE, stroke_width=1.8, stroke_opacity=0.5, include_tip=False, include_ticks=False)
                  ).move_to([0.2, -0.55, 0])
        self.draw(ax.copy(), 0.3, 0.8)
        digits = VGroup(*[T(str(d), size=18, weight=MEDIUM, opacity=0.85).move_to(ax.c2p(d, 0) + DOWN * 0.28) for d in range(1, 10)])
        self.reveal(digits, 0.8)
        self.reveal(T("first digit", size=13, opacity=0.5).move_to(ax.c2p(5, 0) + DOWN * 0.65), 1.0)
        for p in (0.1, 0.2, 0.3):
            self.reveal(VGroup(DashedLine(ax.c2p(0.4, p), ax.c2p(9.6, p), dash_length=0.05, stroke_color=WHITE, stroke_width=1, stroke_opacity=0.15),
                               T(f"{int(p * 100)}%", size=12, opacity=0.5).move_to(ax.c2p(0.4, p) + LEFT * 0.3)), 1.0)

        def bars():
            tt = t.get_value(); fk = self.kf(); k = kcount(tt); g = VGroup()
            if k == 0: return g
            fr = CUM[k, 1:] / k; cur = LEAD[k - 1]
            for d in range(1, 10):
                h = fr[d - 1]
                if h <= 0: continue
                c = AMBER if (d == cur and k < KMAX) else CYAN
                r = Rectangle(width=0.46, height=ax.c2p(0, h)[1] - ax.c2p(0, 0)[1], stroke_width=0).set_fill(c, 0.85 * fk)
                g.add(r.move_to(ax.c2p(d, 0), aligned_edge=DOWN))
            return g
        self.add(always_redraw(bars))

        def number():
            tt = t.get_value(); fk = self.k(T_RUN - 0.6); k = max(kcount(tt), 1)
            s = POW[k - 1]; shown = s if len(s) <= 12 else s[:12] + "…"
            head = MathTex(rf"2^{{{k}}}", "=", font_size=38, color=WHITE)
            num = T(shown, size=24, weight=MEDIUM)
            num[0].set_color(AMBER)
            row = VGroup(head, num).arrange(RIGHT, buff=0.18)
            extra = T(f"{len(s)} digits", size=14, opacity=0.55) if len(s) > 12 else T(" ", size=14)
            return VGroup(row, extra).arrange(DOWN, buff=0.12).move_to([0, 2.35, 0]).set_opacity(fk)
        self.add(always_redraw(number))
        self.reveal(T("the first digit of 2, 4, 8, 16, 32, 64, …", size=16, opacity=0.75).move_to([0, 3.1, 0]), 2.2)

        def cnt():
            tt = t.get_value(); fk = self.k(T_RUN)
            return VGroup(T("numbers counted", size=14, opacity=0.6), Integer(kcount(tt), font_size=30, color=WHITE)).arrange(RIGHT, buff=0.12).move_to([2.25, 1.3, 0]).set_opacity(fk)
        self.add(always_redraw(cnt))

        T_B = T_RUN + RUN * 0.55
        bpts = [ax.c2p(d, BEN[d - 1]) for d in range(1, 10)]
        bl = VMobject(stroke_color=GREEN, stroke_width=3).set_points_smoothly(bpts)
        self.draw(bl, T_B, 1.4)
        self.reveal(VGroup(*[Dot(p, radius=0.07, color=GREEN) for p in bpts]), T_B + 0.6)
        pct = VGroup(*[T(f"{BEN[d - 1] * 100:.0f}%", size=13, color=GREEN).move_to(bpts[d - 1] + UP * 0.25 + RIGHT * 0.12) for d in (1, 2, 3)])
        self.reveal(pct, T_B + 1.2)
        self.reveal(legend((CYAN, "counted"), (GREEN, "Benford's law"), size=14, buff=0.35).move_to([1.85, 0.78, 0]), T_B + 0.8)

        eq = MathTex(r"P(d)", "=", r"\log_{10}\!\left(1 + \frac{1}{d}\right)", font_size=38, color=WHITE)
        eq[0].set_color(GREEN)
        eq.move_to([0, -3.45, 0])
        self.reveal(eq, T_RUN + RUN + 0.2)
