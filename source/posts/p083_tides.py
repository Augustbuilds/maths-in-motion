import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template import *

E = np.array([-0.85, 0.95, 0])          # Earth centre
R = 0.95
MOON = np.array([2.95, 0.95, 0])
T_ARR, T_DIFF, T_BULGE = 2.6, 4.4, 6.0
T_SPIN, SPIN = 7.6, 8.0                 # two full days
D = 18.5
BUL = 0.33


def spin_angle(t):
    return PI / 2 + TAU * 2 * np.clip((t - T_SPIN) / SPIN, 0, 1)


def water_r(ang, g):
    return R + 0.1 + BUL * g * np.cos(ang) ** 2 - 0.06 * g


class P083Tides(WonderLoop):
    SUBJECT = "Earth Science"
    TOPIC = "Tides"
    DURATION = D
    HOOK = ("The Moon pulls the near side of Earth harder than the far side, stretching the oceans into two "
            "bulges. Earth spins through both every day, which is why most beaches get two high tides.")

    def build(self):
        t = self.t

        def water():
            tt = t.get_value(); fk = self.k(0.5); g = stage(tt, T_BULGE, 1.4)
            pts = [E + water_r(a, g) * np.array([np.cos(a), np.sin(a), 0]) for a in np.linspace(0, TAU, 160)]
            w = VMobject().set_points_smoothly(pts + [pts[0]])
            return w.set_fill(CYAN, opacity=0.22 * fk).set_stroke(CYAN, 2.5, opacity=0.9 * fk)
        self.add(always_redraw(water))
        earth = Circle(radius=R, stroke_color=GREEN, stroke_width=3).set_fill(BLACK, 1).move_to(E)
        self.reveal(earth, 0.3)
        self.reveal(T("Earth", size=16, color=GREEN).move_to(E + DOWN * 0.5), 0.8)
        self.reveal(T("ocean", size=14, color=CYAN, opacity=0.85).move_to(E + UP * (R + 0.35) + LEFT * 0.9), 1.0)

        moon = VGroup(Dot(MOON, radius=0.42, color=WHITE).set_opacity(0.12), Circle(radius=0.28, stroke_color=WHITE, stroke_width=2).set_fill(WHITE, 0.85).move_to(MOON))
        self.reveal(moon, 1.4)
        self.reveal(T("Moon", size=16, opacity=0.85).move_to(MOON + DOWN * 0.55), 1.7)

        near, mid, far = E + RIGHT * R, E, E + LEFT * R
        pulls = [(near, 1.25), (mid, 0.85), (far, 0.55)]

        def gravity():
            tt = t.get_value(); fk = self.k(T_ARR) * (1 - stage(tt, T_BULGE + 0.2, 0.8)); g = VGroup()
            if fk < 1e-3: return g
            for i, (p, L) in enumerate(pulls):
                a = stage(tt, T_ARR + i * 0.3, 0.6)
                if a < 1e-3: continue
                g.add(Arrow(p + UP * 0.02, p + RIGHT * L * a, buff=0, stroke_width=5, color=AMBER, max_tip_length_to_length_ratio=0.25).set_opacity(fk))
            return g
        self.add(always_redraw(gravity))

        def stretch():
            tt = t.get_value(); fk = self.k(T_DIFF) * (1 - stage(tt, T_BULGE + 0.2, 0.8)); g = VGroup()
            if fk < 1e-3: return g
            for p, dirn in ((near, RIGHT), (far, LEFT)):
                g.add(Arrow(p + dirn * 0.05 + DOWN * 0.3, p + dirn * 0.65 + DOWN * 0.3, buff=0, stroke_width=5, color=PINK, max_tip_length_to_length_ratio=0.3).set_opacity(fk))
            return g
        self.add(always_redraw(stretch))

        def cap():
            tt = t.get_value(); g = VGroup()
            c1 = self.k(T_ARR) * (1 - stage(tt, T_DIFF, 0.6))
            c2 = self.k(T_DIFF + 0.2) * (1 - stage(tt, T_BULGE + 0.2, 0.8))
            c3 = self.k(T_BULGE + 0.4)
            g.add(T("Moon's pull: strongest on the near side", size=16, color=AMBER).move_to([0, 3.05, 0]).set_opacity(c1),
                  T("the difference stretches Earth both ways", size=16, color=PINK).move_to([0, 3.05, 0]).set_opacity(c2),
                  T("two bulges of water: high tide on both sides", size=16, color=CYAN).move_to([0, 3.05, 0]).set_opacity(c3))
            return g
        self.add(always_redraw(cap))

        def you():
            tt = t.get_value(); fk = self.k(T_SPIN - 0.6); a = spin_angle(tt); g = stage(tt, T_BULGE, 1.4)
            p = E + (R) * np.array([np.cos(a), np.sin(a), 0])
            q = E + water_r(a, g) * np.array([np.cos(a), np.sin(a), 0])
            return VGroup(Line(p, q, stroke_color=WHITE, stroke_width=4), Dot(p, radius=0.09, color=WHITE),
                          T("you", size=13).move_to(E + (R - 0.3) * np.array([np.cos(a), np.sin(a), 0]))).set_opacity(fk)
        self.add(always_redraw(you))

        ax = Axes(x_range=[0, 2, 0.5], y_range=[-1, 1, 1], x_length=5.4, y_length=1.0,
                  axis_config=dict(stroke_color=WHITE, stroke_width=1.5, stroke_opacity=0.45, include_tip=False, include_ticks=False)
                  ).move_to([0.35, -1.75, 0])
        self.draw(ax.copy(), T_SPIN - 0.8, 0.7)
        self.reveal(T("sea level where you are", size=13, opacity=0.6).move_to(ax.c2p(0, 1) + UP * 0.12 + RIGHT * 1.0), T_SPIN - 0.5)
        for d in (1, 2):
            self.reveal(T(f"day {d}", size=12, opacity=0.5).move_to(ax.c2p(d - 0.5, -1) + DOWN * 0.22), T_SPIN + (d - 0.6) * SPIN / 2)

        def level():
            tt = t.get_value(); fk = self.kf(); g = VGroup()
            if tt <= T_SPIN: return g
            u = np.clip((tt - T_SPIN) / SPIN, 0, 1) * 2
            xs = np.linspace(0, u, max(int(u * 120), 2))
            ln = VMobject(stroke_color=CYAN, stroke_width=3).set_points_as_corners([ax.c2p(x, np.cos(2 * (PI / 2 + TAU * x))) for x in xs])
            g.add(ln.set_stroke(opacity=fk), Dot(ax.c2p(u, np.cos(2 * (PI / 2 + TAU * u))), radius=0.07, color=WHITE).set_opacity(fk))
            return g
        self.add(always_redraw(level))

        def tide_word():
            tt = t.get_value(); fk = self.k(T_SPIN)
            c = np.cos(2 * spin_angle(tt))
            word, colr = ("high tide", CYAN) if c > 0.3 else (("low tide", PINK) if c < -0.3 else ("", WHITE))
            return T(word or " ", size=17, color=colr, weight=MEDIUM).move_to([-3.05, -1.75, 0]).set_opacity(fk)
        self.add(always_redraw(tide_word))

        eq = MathTex(r"F_{\text{tide}}", r"\propto", r"\frac{M}{d^{3}}", font_size=40, color=WHITE)
        eq[0].set_color(PINK)
        eq.move_to([-1.25, -3.1, 0])
        self.reveal(eq, T_SPIN + 1.0)
        self.reveal(T("M = Moon's mass,  d = distance", size=15, opacity=0.65).move_to([1.55, -3.1, 0]), T_SPIN + 1.4)
