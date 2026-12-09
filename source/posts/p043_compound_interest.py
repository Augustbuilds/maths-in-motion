import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template import *

P0, R = 1000, 0.10
YEARS = 30
T_GROW, GROW = 3.4, 9.0
D = 19.0


def year(t):
    return YEARS * smooth01((t - T_GROW) / GROW)


def simple(n): return P0 * (1 + R * n)
def compound(n): return P0 * (1 + R) ** n


def money(v):
    s = f"{int(round(v)):,}"
    return "₹" + s


class P043CompoundInterest(WonderLoop):
    SUBJECT = "Finance"
    TOPIC = "Compound Interest"
    DURATION = D
    HOOK = ("₹1,000 at 10% a year. Earn interest only on what you put in and after 30 years you have ₹4,000. "
            "Let the interest earn interest too and you have ₹17,449. Time is the secret ingredient.")

    def build(self):
        t = self.t
        ax = Axes(x_range=[0, 31, 5], y_range=[0, 18500, 5000], x_length=5.6, y_length=3.9,
                  axis_config=dict(stroke_color=WHITE, stroke_width=2, stroke_opacity=0.6, include_tip=False, include_ticks=False)).move_to([0.55, 0.85, 0])
        self.draw(ax.copy(), 0.2, 0.8)
        for yv in (5000, 10000, 15000):
            self.reveal(VGroup(DashedLine(ax.c2p(0, yv), ax.c2p(31, yv), dash_length=0.06, stroke_color=WHITE, stroke_width=1, stroke_opacity=0.18),
                               T(money(yv), size=13, opacity=0.5).next_to(ax.c2p(0, yv), LEFT, buff=0.1)), 0.9)
        for xv in (10, 20, 30):
            self.reveal(T(f"{xv} yrs", size=13, opacity=0.5).next_to(ax.c2p(xv, 0), DOWN, buff=0.12), 0.9)

        def curves():
            tt = t.get_value(); fk = self.kf(); n = year(tt); g = VGroup()
            if n < 0.01: return g
            xs = np.linspace(0, n, max(int(n * 12), 2))
            s = VMobject(stroke_color=CYAN, stroke_width=4).set_points_as_corners([ax.c2p(x, simple(x)) for x in xs])
            c = VMobject(stroke_color=GREEN, stroke_width=5).set_points_as_corners([ax.c2p(x, compound(x)) for x in xs])
            g.add(s.set_stroke(opacity=fk), c.copy().set_stroke(GREEN, 13, opacity=0.16 * fk), c.set_stroke(opacity=fk))
            g.add(Dot(ax.c2p(n, simple(n)), radius=0.07, color=CYAN).set_opacity(fk), Dot(ax.c2p(n, compound(n)), radius=0.08, color=GREEN).set_opacity(fk))
            # doubling marks (rule of 72)
            for k in range(1, 5):
                yd = np.log(2 ** k) / np.log(1 + R)
                if yd <= n:
                    g.add(Dot(ax.c2p(yd, compound(yd)), radius=0.06, color=AMBER).set_opacity(fk))
            return g
        self.add(always_redraw(curves))

        def ro():
            tt = t.get_value(); fk = self.k(T_GROW); n = year(tt)
            g = VGroup(VGroup(T("year", size=15, opacity=0.6), Integer(int(n), font_size=36, color=WHITE)).arrange(DOWN, buff=0.06),
                       VGroup(T("simple", size=15, color=CYAN), T(money(simple(int(n))), size=22, color=CYAN, weight=MEDIUM)).arrange(DOWN, buff=0.08),
                       VGroup(T("compound", size=15, color=GREEN), T(money(compound(int(n))), size=22, color=GREEN, weight=MEDIUM)).arrange(DOWN, buff=0.08)
                       ).arrange(RIGHT, buff=0.7).move_to([0.2, -1.95, 0])
            return g.set_opacity(fk)
        self.add(always_redraw(ro))
        self.reveal(legend((CYAN, "interest on the start only"), (GREEN, "interest on interest"), size=15).move_to([0.1, 3.05, 0]), 2.4)
        self.reveal(VGroup(Dot(radius=0.06, color=AMBER), T("money doubles about every 7 years (72 ÷ 10)", size=15, color=AMBER)).arrange(RIGHT, buff=0.1)
                    .move_to([0, -2.75, 0]), T_GROW + 3.5)
        eq = MathTex(r"A", "=", r"P", r"(1 + r)^{n}", font_size=40, color=WHITE)
        eq[0].set_color(GREEN)
        eq.move_to([0, -3.4, 0])
        self.reveal(eq, T_GROW + GROW + 0.3)
