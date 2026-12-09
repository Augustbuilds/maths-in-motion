import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template import *

N = 15
N0 = 8                                  # slowest pendulum: 8 swings per cycle
TC = 12.0                               # all realign after TC seconds
YS = np.linspace(2.55, -1.55, N)        # row i: longest (top) -> shortest (bottom)
A = 2.35                                # swing amplitude on screen
T_PULL, T_GO = 1.9, 3.0
D = 18.5
COLS = [CYAN, GREEN, AMBER]


def col(i):
    a = i / (N - 1) * 2
    j = min(int(a), 1)
    return interpolate_color(ManimColor(COLS[j]), ManimColor(COLS[j + 1]), a - j)


def xpos(i, t):
    if t < T_GO:
        return A * smooth01((t - T_PULL) / 0.9)
    s = min(t - T_GO, TC)
    return A * np.cos(TAU * (N0 + i) * s / TC)


class P081PendulumWave(WonderLoop):
    SUBJECT = "Physics"
    TOPIC = "Pendulum Wave"
    DURATION = D
    HOOK = ("15 pendulums, each string a tiny bit shorter than the last. Let go together and they drift into "
            "snakes, waves and chaos, then after 12 seconds snap back into perfect step.")

    def build(self):
        t = self.t
        self.draw(DashedLine([0, 2.85, 0], [0, -1.85, 0], dash_length=0.08, stroke_color=WHITE, stroke_width=1.5, stroke_opacity=0.35), 0.3, 0.8)
        rails = VGroup(*[Line([-A, y, 0], [A, y, 0], stroke_color=WHITE, stroke_width=1, stroke_opacity=0.1) for y in YS])
        self.reveal(rails, 0.5, 0.8)
        self.reveal(T("rest", size=13, opacity=0.5).move_to([0, -2.05, 0]), 0.9)

        def bobs():
            tt = t.get_value(); fk = self.kf(); g = VGroup()
            pts = []
            for i, y in enumerate(YS):
                a = stage(tt, 0.6 + i * 0.06, 0.5)
                if a < 1e-3: continue
                p = np.array([xpos(i, tt), y, 0]); pts.append(p)
                c = col(i)
                g.add(Dot(p, radius=0.2, color=c).set_opacity(0.18 * a * fk), Dot(p, radius=0.1, color=c).set_opacity(a * fk))
            if tt > T_GO + 0.3 and len(pts) == N:
                w = VMobject(stroke_color=WHITE, stroke_width=1.6).set_points_smoothly(pts)
                g.add_to_back(w.set_stroke(opacity=0.28 * stage(tt, T_GO + 0.3, 1.0) * fk))
            return g
        self.add(always_redraw(bobs))

        self.reveal(T("longest string", size=14, color=CYAN, opacity=0.9).move_to([-3.2, YS[0] + 0.32, 0]), 1.3)
        self.reveal(T("shortest string", size=14, color=AMBER, opacity=0.9).move_to([-3.2, YS[-1] - 0.32, 0]), 1.5)
        self.reveal(T("15 pendulums, seen from above", size=17, opacity=0.75).move_to([0, 3.07, 0]), 1.0)

        def ro():
            tt = t.get_value(); fk = self.k(T_GO)
            s = np.clip(tt - T_GO, 0, TC)
            return VGroup(T("time", size=15, opacity=0.7), DecimalNumber(s, num_decimal_places=1, font_size=34, color=WHITE),
                          T("s", size=15, opacity=0.7)).arrange(RIGHT, buff=0.12, aligned_edge=DOWN).move_to([-2.4, -2.5, 0]).set_opacity(fk)
        self.add(always_redraw(ro))
        self.reveal(T("back in step", size=18, color=GREEN, weight=MEDIUM).move_to([2.4, -2.5, 0]), T_GO + TC - 0.1, 0.5)

        eq = MathTex(r"T", "=", r"2\pi", r"\sqrt{\frac{L}{g}}", font_size=40, color=WHITE)
        eq[0].set_color(GREEN)
        eq.move_to([-1.3, -3.3, 0])
        self.reveal(eq, T_GO + 1.0)
        self.reveal(T("shorter string L → faster swing", size=15, opacity=0.65).move_to([1.5, -3.3, 0]), T_GO + 1.4)
