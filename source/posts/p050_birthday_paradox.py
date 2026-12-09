import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template import *

COLS, ROWS, CS = 25, 15, 0.165
GX0, GY0 = -3.55, 2.85                 # top-left of the calendar grid
NMAX = 60
T_ADD, ADD = 2.4, 9.0
D = 19.0


def find_seed():
    for s in range(1000):
        b = np.random.default_rng(s).integers(0, 365, NMAX)
        seen = set()
        for i, d in enumerate(b):
            if d in seen:
                if 21 <= i + 1 <= 24: return b, i
                break
            seen.add(d)
    return np.random.default_rng(0).integers(0, 365, NMAX), 22


BDAYS, FIRST = find_seed()


def P(n):
    q = 1.0
    for k in range(int(n)): q *= (365 - k) / 365
    return 1 - q


def people(t):
    return int(NMAX * np.clip((t - T_ADD) / ADD, 0, 1))


def cell(d):
    return np.array([GX0 + (d % COLS + 0.5) * CS, GY0 - (d // COLS + 0.5) * CS, 0])


class P050BirthdayParadox(WonderLoop):
    SUBJECT = "Probability"
    TOPIC = "Birthday Paradox"
    DURATION = D
    HOOK = ("How many people do you need in a room for a 50% chance that two share a birthday? Not 183. Just 23. "
            "With 60 people it's a near certainty: 99.4%.")

    def build(self):
        t = self.t
        grid = VGroup(*[Square(CS * 0.86, stroke_color=WHITE, stroke_width=0.8, stroke_opacity=0.25).move_to(cell(d)) for d in range(365)])
        self.reveal(grid, 0.3, 1.0)
        self.reveal(T("365 days", size=15, opacity=0.6).move_to([GX0 + COLS * CS / 2, GY0 - ROWS * CS - 0.22, 0]), 1.0)

        marks = VGroup(*[Square(CS * 0.86, stroke_width=0, fill_color=AMBER, fill_opacity=0) for _ in range(NMAX)])
        for i, m in enumerate(marks): m.move_to(cell(BDAYS[i]))
        def upd(g):
            tt = t.get_value(); n = people(tt); fk = self.kf()
            for i, m in enumerate(g):
                dup = BDAYS[i] in BDAYS[:i]
                on = 1 if i < n else 0
                m.set_fill(PINK if dup else AMBER, opacity=0.95 * on * fk)
        marks.add_updater(upd); upd(marks); self.add(marks)

        def match():
            tt = t.get_value(); n = people(tt); fk = self.kf()
            if n <= FIRST: return VGroup()
            p = cell(BDAYS[FIRST]); a = stage(tt, T_ADD + ADD * (FIRST + 1) / NMAX, 0.3)
            return VGroup(Circle(radius=0.2, stroke_color=PINK, stroke_width=3).move_to(p),
                          T(f"first shared birthday: person #{FIRST + 1}", size=15, color=PINK, weight=MEDIUM).move_to([2.55, 0.1, 0])).set_opacity(a * fk)
        self.add(always_redraw(match))

        def ro():
            tt = t.get_value(); fk = self.k(T_ADD); n = people(tt)
            g = VGroup(VGroup(T("people in the room", size=15, color=AMBER), Integer(n, font_size=44, color=AMBER)).arrange(DOWN, buff=0.08),
                       VGroup(T("chance two share", size=15, color=GREEN), DecimalNumber(P(n) * 100, num_decimal_places=1, unit=r"\%", font_size=44, color=GREEN)).arrange(DOWN, buff=0.08)
                       ).arrange(DOWN, buff=0.35).move_to([2.55, 1.6, 0])
            return g.set_opacity(fk)
        self.add(always_redraw(ro))

        ax = Axes(x_range=[0, NMAX, 10], y_range=[0, 1, 0.5], x_length=6.4, y_length=1.9,
                  axis_config=dict(stroke_color=WHITE, stroke_width=1.8, stroke_opacity=0.5, include_tip=False, include_ticks=False)).move_to([0, -1.35, 0])
        self.draw(ax.copy(), 1.8, 0.8)
        def curve():
            tt = t.get_value(); fk = self.kf(); n = people(tt); g = VGroup()
            if n < 2: return g
            c = VMobject(stroke_color=GREEN, stroke_width=4).set_points_as_corners([ax.c2p(x, P(x)) for x in range(n + 1)])
            g.add(c.copy().set_stroke(GREEN, 11, opacity=0.15 * fk), c.set_stroke(opacity=fk), Dot(ax.c2p(n, P(n)), radius=0.07, color=WHITE).set_opacity(fk))
            if n >= 23:
                a = fk
                g.add(DashedLine(ax.c2p(23, 0), ax.c2p(23, P(23)), dash_length=0.05, stroke_color=AMBER, stroke_width=2, stroke_opacity=0.8 * a),
                      DashedLine(ax.c2p(0, P(23)), ax.c2p(23, P(23)), dash_length=0.05, stroke_color=AMBER, stroke_width=2, stroke_opacity=0.8 * a),
                      T("23 people → 50.7%", size=15, color=AMBER, weight=MEDIUM).move_to(ax.c2p(23, P(23)) + LEFT * 1.35 + UP * 0.25).set_opacity(a))
            return g
        self.add(always_redraw(curve))
        self.reveal(T("50%", size=13, opacity=0.5).next_to(ax.c2p(0, 0.5), LEFT, buff=0.1), 2.0)
        self.reveal(T("100%", size=13, opacity=0.5).next_to(ax.c2p(0, 1), LEFT, buff=0.1), 2.0)
        eq = MathTex(r"P(n)", "=", r"1 - \frac{365 \cdot 364 \cdots (365-n+1)}{365^{\,n}}", font_size=34, color=WHITE)
        eq[0].set_color(GREEN)
        eq.move_to([0, -3.1, 0])
        self.reveal(eq, T_ADD + ADD + 0.3)
