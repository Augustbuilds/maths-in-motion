import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template import *

EC = np.array([0, -0.2, 0]); RE = 1.45; R0 = 1.85
PER = 6.0
VC = TAU * R0 / PER
GM = VC ** 2 * R0
SHOTS = [(0.5, AMBER, "too slow"), (0.7, PINK, "faster"), (0.85, CYAN, "faster still"), (1.0, GREEN, "orbit!")]
T_SHOT = [3.0, 5.2, 7.6, 10.2]
SPEEDUP = 1.6
D = 19.0


def traj(frac):
    p = np.array([0.0, R0]); v = np.array([VC * frac, 0.0]); dt = 0.004
    pts = [p.copy()]; tt = 0
    while tt < PER * 1.02:
        a = -GM * p / np.linalg.norm(p) ** 3
        v = v + a * dt; p = p + v * dt; tt += dt
        pts.append(p.copy())
        if np.linalg.norm(p) < RE: break
    return np.array(pts), dt


TR = [traj(f) for f, c, s in SHOTS]


class P048Cannonball(WonderLoop):
    SUBJECT = "Physics"
    TOPIC = "Newton's Cannonball"
    DURATION = D
    HOOK = ("Fire a cannonball sideways from a mountain. Faster and faster, it lands farther away, until the "
            "Earth curves away as fast as it falls. It never lands. That's what an orbit is: falling forever.")

    def build(self):
        t = self.t
        earth = VGroup(Circle(radius=RE, stroke_color=CYAN, stroke_width=3, fill_color=CYAN, fill_opacity=0.1).move_to(EC))
        self.reveal(earth, 0.3)
        self.reveal(T("Earth", size=16, color=CYAN).move_to(EC), 0.8)
        mtn = Polygon(EC + np.array([-0.3, RE - 0.05, 0]), EC + np.array([0, R0 - 0.02, 0]), EC + np.array([0.3, RE - 0.05, 0]),
                      stroke_color=WHITE, stroke_width=2.5, fill_color=WHITE, fill_opacity=0.15)
        self.reveal(mtn, 1.2)
        self.reveal(T("very tall mountain", size=14, opacity=0.6).move_to(EC + np.array([-1.2, R0 + 0.1, 0])), 1.6)

        def shots():
            tt = t.get_value(); fk = self.kf(); g = VGroup()
            for (frac, col, lab), st, (pts, dt) in zip(SHOTS, T_SHOT, TR):
                if tt < st: continue
                n = min(int((tt - st) * SPEEDUP / dt), len(pts) - 1)
                idx = np.linspace(0, n, max(min(n, 400), 2)).astype(int)
                P = [EC + np.array([pts[i][0], pts[i][1], 0]) for i in idx]
                c = VMobject(stroke_color=col, stroke_width=3.5).set_points_as_corners(P)
                g.add(c.copy().set_stroke(col, 10, opacity=0.14 * fk), c.set_stroke(opacity=fk))
                flying = n < len(pts) - 1 or frac == 1.0
                g.add(Dot(P[-1], radius=0.08, color=col).set_opacity(fk))
            return g
        self.add(always_redraw(shots))

        leg = VGroup(*[VGroup(Line(ORIGIN, RIGHT * 0.3, stroke_color=c, stroke_width=5), T(f"{int(f * 100)}% · {s}", size=15, color=c)).arrange(RIGHT, buff=0.1)
                       for f, c, s in SHOTS]).arrange_in_grid(2, 2, buff=(0.6, 0.15), col_alignments="ll").move_to([0, -2.45, 0])
        for l, st in zip(leg, T_SHOT): self.reveal(l, st)
        self.reveal(T("the ground curves away as fast as it falls", size=17, color=GREEN).move_to([0, 3.05, 0]), T_SHOT[-1] + 2.0)
        eq = MathTex(r"v_{\text{orbit}}", "=", r"\sqrt{\frac{GM}{r}}", r"\approx 7.9\ \text{km/s}", font_size=38, color=WHITE)
        eq[0].set_color(GREEN)
        eq.move_to([0, -3.3, 0])
        self.reveal(eq, T_SHOT[-1] + 2.6)
