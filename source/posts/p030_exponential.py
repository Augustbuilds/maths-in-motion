import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template import *

LOGMIN, LOGMAX = -4.2, 9.0           # metres, log10
Y0, Y1 = -2.0, 2.95
BX = -1.2
T_FOLD, FOLD = 3.0, 10.0
NF = 42
D = 19.0
MARKS = [(10, "10 cm · a phone"), (17, "13 m · a house"), (23, "839 m · tallest building"),
         (30, "107 km · edge of space"), (42, "439,805 km · past the Moon")]


def ymap(logm):
    return Y0 + (logm - LOGMIN) / (LOGMAX - LOGMIN) * (Y1 - Y0)


def folds(t):
    return NF * smooth01((t - T_FOLD) / FOLD)


def thick_m(n):
    return 1e-4 * 2 ** n


def fmt(m):
    if m < 0.01: return f"{m * 1000:.2f} mm"
    if m < 1: return f"{m * 100:.1f} cm"
    if m < 1000: return f"{m:.1f} m"
    return f"{m / 1000:,.0f} km"


class P030Exponential(WonderLoop):
    SUBJECT = "Maths"
    TOPIC = "Exponential Growth"
    DURATION = D
    HOOK = ("A sheet of paper is 0.1 mm thick. Fold it in half 42 times and it would reach past the Moon. "
            "Doubling looks slow, and then suddenly it isn't.")

    def build(self):
        t = self.t
        ax = Line([BX - 0.35, Y0, 0], [BX - 0.35, Y1, 0], stroke_color=WHITE, stroke_width=2, stroke_opacity=0.5)
        self.draw(ax, 0.3, 0.7)
        for lg, s in [(-4, "0.1 mm"), (-2, "1 cm"), (0, "1 m"), (3, "1 km"), (6, "1,000 km"), (9, "")]:
            if not s: continue
            y = ymap(lg)
            self.reveal(VGroup(Line([BX - 0.45, y, 0], [BX - 0.25, y, 0], stroke_color=WHITE, stroke_width=2, stroke_opacity=0.5),
                               T(s, size=14, opacity=0.55).move_to([BX - 1.25, y, 0])), 0.8)
        self.reveal(T("log scale: each tick 10× more", size=14, opacity=0.45).move_to([-2.5, 3.1, 0]), 1.2)

        def bar():
            tt = t.get_value(); fk = self.k(2.0)
            n = folds(tt); top = ymap(np.log10(thick_m(n)))
            g = VGroup()
            b = Rectangle(width=0.5, height=max(top - Y0, 0.02), stroke_width=0, fill_color=GREEN, fill_opacity=0.9)
            b.move_to([BX, Y0, 0], aligned_edge=DOWN)
            g.add(b.copy().set_fill(GREEN, 0.18).stretch(1.6, 0), b)
            return g.set_opacity(fk)
        self.add(always_redraw(bar))

        for n, lab in MARKS:
            y = ymap(np.log10(thick_m(n)))
            tn = T_FOLD + FOLD * 0  # placeholder
            # time when the bar reaches this fold count
            a = n / NF
            s = 0.5; lo, hi = 0, 1
            for _ in range(40):
                mid = (lo + hi) / 2
                if smooth01(mid) < a: lo = mid
                else: hi = mid
            st = T_FOLD + FOLD * lo
            col = AMBER if n < 42 else PINK
            g = VGroup(Line([BX + 0.35, y, 0], [BX + 0.6, y, 0], stroke_color=col, stroke_width=2.5),
                       T(f"fold {n}:", size=15, color=col, weight=MEDIUM), T(lab, size=15, color=WHITE, opacity=0.85))
            g[1].next_to(g[0], RIGHT, buff=0.12); g[2].next_to(g[1], RIGHT, buff=0.1)
            self.reveal(g, st, 0.4)

        def ro():
            tt = t.get_value(); fk = self.k(2.0); n = folds(tt)
            g = VGroup(VGroup(T("folds", size=16, opacity=0.7), Integer(int(n), font_size=44, color=GREEN)).arrange(DOWN, buff=0.06),
                       VGroup(T("thickness", size=16, opacity=0.7), T(fmt(thick_m(int(n))), size=26, color=WHITE, weight=MEDIUM)).arrange(DOWN, buff=0.08)
                       ).arrange(RIGHT, buff=0.6).move_to([1.55, -2.55, 0])
            return g.set_opacity(fk)
        self.add(always_redraw(ro))
        eq = MathTex(r"\text{thickness}", "=", r"0.1\,\text{mm}", r"\times", r"2^{\,n}", font_size=36, color=WHITE)
        eq[4].set_color(GREEN)
        eq.move_to([0, -3.35, 0])
        self.reveal(eq, T_FOLD + 0.5)
