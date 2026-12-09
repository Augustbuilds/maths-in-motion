import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template import *

G0 = np.array([-3.2, -1.35, 0])     # launch point
TF = 4.0                             # flight time
RANGE, HMAX = 6.3, 3.0
VX = RANGE / TF
VY0 = 4 * HMAX / TF
GR = 2 * VY0 / TF
ANG = np.arctan2(VY0, VX)
FLIGHTS = [(2.6, 1.0), (9.6, 1.0)]  # (start, show vectors)
D = 17.5


def flight_t(t):
    """time since the current flight started (None if no ball in the air / resting)."""
    for st, _ in FLIGHTS[::-1]:
        if t >= st:
            return min(t - st, TF)
    return None


def pos(tau):
    return G0 + np.array([VX * tau, VY0 * tau - 0.5 * GR * tau ** 2, 0])


class P008Projectile(WonderLoop):
    SUBJECT = "Physics"
    TOPIC = "Projectile Motion"
    DURATION = D
    HOOK = ("Throw a ball and it moves in two worlds at once: sideways at a steady speed, and up and down "
            "under gravity. Put them together and you get a perfect parabola.")

    def build(self):
        t = self.t

        # 1 ground
        ground = Line([-3.8, G0[1], 0], [3.8, G0[1], 0], stroke_color=WHITE, stroke_width=3, stroke_opacity=0.8)
        self.draw(ground, 0.2, 0.9)

        # 2 launch angle
        aim = Arrow(G0, G0 + 1.3 * np.array([np.cos(ANG), np.sin(ANG), 0]), buff=0, stroke_width=4,
                    color=WHITE, max_tip_length_to_length_ratio=0.18)
        self.draw(aim, 1.0, 0.6)
        ang = Arc(radius=0.55, start_angle=0, angle=ANG, arc_center=G0, stroke_color=AMBER, stroke_width=3)
        self.draw(ang, 1.5, 0.5)
        self.reveal(MathTex(r"\theta", font_size=30, color=AMBER).move_to(G0 + 0.8 * np.array([np.cos(ANG / 2), np.sin(ANG / 2), 0])), 1.7)

        # 3 path trace (first flight draws it, it stays)
        path = ParametricFunction(lambda s: pos(s * TF), t_range=[0, 1], stroke_color=GREEN, stroke_width=4)
        def trace():
            tt = t.get_value(); f = self.kf()
            st = FLIGHTS[0][0]
            a = np.clip((tt - st) / TF, 0, 1)
            if a < 1e-3: return VGroup()
            p = path.copy().pointwise_become_partial(path, 0, a)
            return VGroup(p.copy().set_stroke(GREEN, 12, opacity=0.15 * f), p.set_stroke(opacity=f))
        self.add(always_redraw(trace))

        # ghost positions at equal time steps (equal sideways spacing)
        def ghosts():
            tt = t.get_value(); f = self.k(7.0)
            g = VGroup()
            for i in range(9):
                tau = i * TF / 8
                g.add(Dot(pos(tau), radius=0.07, color=WHITE).set_opacity(0.45 * f))
                g.add(DashedLine(pos(tau), [pos(tau)[0], G0[1], 0], dash_length=0.05, stroke_color=CYAN,
                                 stroke_width=1.2, stroke_opacity=0.35 * f))
            return g
        self.add(always_redraw(ghosts))

        # 4 ball + velocity vectors
        def ball():
            tt = t.get_value(); f = self.kf()
            tau = flight_t(tt)
            g = VGroup()
            if tau is None:
                if tt > 2.0:
                    g.add(Dot(G0, radius=0.13, color=AMBER).set_opacity(stage(tt, 2.0, 0.5) * f))
                return g
            p = pos(tau)
            vy = VY0 - GR * tau
            vf = stage(tt, 3.0, 0.5) * f * (0 if tau >= TF else 1)
            sc = 0.42
            if vf > 1e-3:
                g.add(Arrow(p, p + RIGHT * VX * sc, buff=0, stroke_width=5, color=CYAN,
                            max_tip_length_to_length_ratio=0.3).set_opacity(vf))
                if abs(vy) > 0.05:
                    g.add(Arrow(p, p + UP * vy * sc, buff=0, stroke_width=5, color=PINK,
                                max_tip_length_to_length_ratio=0.3).set_opacity(vf))
            g.add(Dot(p, radius=0.24, color=AMBER).set_opacity(0.15 * f), Dot(p, radius=0.13, color=AMBER).set_opacity(f))
            return g
        self.add(always_redraw(ball))

        # apex note
        apex = pos(TF / 2)
        self.reveal(T("top: vertical speed = 0", size=16, color=PINK).move_to(apex + UP * 0.45), 5.0)

        # 5 legend + equations
        leg = VGroup(
            VGroup(Arrow(ORIGIN, RIGHT * 0.45, buff=0, stroke_width=5, color=CYAN, max_tip_length_to_length_ratio=0.35),
                   T("sideways speed: never changes", size=17, color=CYAN)).arrange(RIGHT, buff=0.12),
            VGroup(Arrow(ORIGIN, RIGHT * 0.45, buff=0, stroke_width=5, color=PINK, max_tip_length_to_length_ratio=0.35),
                   T("vertical speed: gravity changes it", size=17, color=PINK)).arrange(RIGHT, buff=0.12),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.16).move_to([0, -2.1, 0])
        self.reveal(leg[0], 3.2); self.reveal(leg[1], 3.6)
        eq = MathTex(r"x = v_x\,t", r"\qquad", r"y = v_y\,t - \tfrac{1}{2} g t^2", font_size=36, color=WHITE)
        eq[0].set_color(CYAN); eq[2].set_color(PINK)
        eq.move_to([0, -3.2, 0])
        self.reveal(eq, 7.8)
        self.reveal(T("path = parabola", size=17, color=GREEN).move_to(pos(TF * 0.82) + RIGHT * 0.95 + UP * 0.25), 6.6)
