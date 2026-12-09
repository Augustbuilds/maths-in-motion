import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template import *

A = np.array([-3.2, 2.2]); B = np.array([3.2, -0.6])
G = 9.81
# cycloid through A and B
from math import sin, cos
lo, hi = 3.0, 5.5
ratio = (B[0] - A[0]) / (A[1] - B[1])
for _ in range(80):
    mid = (lo + hi) / 2
    if (mid - sin(mid)) / (1 - cos(mid)) > ratio: hi = mid
    else: lo = mid
TH = (lo + hi) / 2; RCY = (A[1] - B[1]) / (1 - cos(TH))
th = np.linspace(0, TH, 600)
CYC = np.c_[A[0] + RCY * (th - np.sin(th)), A[1] - RCY * (1 - np.cos(th))]
s = np.linspace(0, 1, 600)
STR = A + (B - A) * s[:, None]
bz = lambda u: ((1 - u) ** 3)[:, None] * A + (3 * (1 - u) ** 2 * u)[:, None] * np.array([-3.15, -1.55]) + (3 * (1 - u) * u ** 2)[:, None] * np.array([0.9, -1.75]) + (u ** 3)[:, None] * B
DEEP = bz(s)
PATHS = [(STR, CYAN, "shortest path"), (DEEP, PINK, "steepest drop"), (CYC, GREEN, "cycloid")]


def timing(P):
    seg = np.linalg.norm(np.diff(P, axis=0), axis=1)
    ymid = (P[1:, 1] + P[:-1, 1]) / 2
    v = np.sqrt(np.maximum(2 * G * (A[1] - ymid), 1e-9))
    tt = np.r_[0, np.cumsum(seg / v)]
    return tt


TIMES = [timing(P) for P, _, _ in PATHS]
TOT = [tt[-1] for tt in TIMES]
SLOW = [1.6, 3.2]          # screen seconds per physical second (race 1, race 2 slow-mo)
T_RACE = [4.2, 9.6]
D = 18.5


def pos(k, t):
    P, tt = PATHS[k][0], TIMES[k]
    for r in (1, 0):
        if t >= T_RACE[r]:
            tp = (t - T_RACE[r]) / SLOW[r]
            if r == 0 and t >= T_RACE[1] - 1.2: tp = 0 if t >= T_RACE[1] - 0.6 else TOT[k]
            i = np.searchsorted(tt, min(tp, tt[-1]))
            i = min(max(i, 1), len(tt) - 1); a = (min(tp, tt[-1]) - tt[i - 1]) / max(tt[i] - tt[i - 1], 1e-9)
            p = P[i - 1] + (P[i] - P[i - 1]) * a
            return np.array([p[0], p[1], 0])
    return np.array([*P[0], 0])


class P096Brachistochrone(WonderLoop):
    SUBJECT = "Maths"
    TOPIC = "Brachistochrone"
    DURATION = D
    HOOK = ("Which slide gets a ball down fastest? Not the straight one. In 1696 Johann Bernoulli challenged the world's "
            "best minds; Newton solved it in a single night. The answer is a curve called the cycloid.")

    def build(self):
        t = self.t
        for k, (P, c, lab) in enumerate(PATHS):
            ln = VMobject(stroke_color=c, stroke_width=4).set_points_as_corners([[x, y, 0] for x, y in P])
            self.draw(ln, 0.5 + 0.7 * k, 0.9)
        self.reveal(VGroup(Dot([*A, 0], radius=0.08, color=WHITE), T("start", size=14, opacity=0.75).move_to([A[0] + 0.2, A[1] + 0.3, 0])), 0.3)
        self.reveal(VGroup(Dot([*B, 0], radius=0.08, color=WHITE), T("finish", size=14, opacity=0.75).move_to([B[0] - 0.05, B[1] + 0.3, 0])), 0.4)
        self.reveal(T("shortest path", size=14, color=CYAN).move_to([0.75, 1.0, 0]), 1.0)
        self.reveal(T("steepest drop", size=14, color=PINK).move_to([-3.25, -1.45, 0]), 1.7)
        self.reveal(T("cycloid", size=14, color=GREEN).move_to([1.15, -1.15, 0]), 2.4)
        self.reveal(T("three slides, same start, same finish", size=17, opacity=0.75).move_to([0, 3.07, 0]), 0.8)

        def balls():
            tt = t.get_value(); fk = self.k(3.0); g = VGroup()
            for k, (P, c, _) in enumerate(PATHS):
                p = pos(k, tt)
                g.add(Dot(p, radius=0.2, color=c).set_opacity(0.2 * fk), Dot(p, radius=0.11, color=c).set_opacity(fk))
            return g
        self.add(always_redraw(balls))

        def ro():
            tt = t.get_value(); fk = self.k(T_RACE[0] + 0.5); g = VGroup()
            order = np.argsort(TOT)
            for rank, k in enumerate(order):
                done = tt >= T_RACE[0] + TOT[k] * SLOW[0]
                row = VGroup(T(f"{rank + 1}.", size=16, opacity=0.7), T(PATHS[k][2], size=16, color=PATHS[k][1]),
                             DecimalNumber(TOT[k], num_decimal_places=2, font_size=30, color=WHITE), T("s", size=14, opacity=0.6)
                             ).arrange(RIGHT, buff=0.15)
                row.set_opacity(fk * (1 if done else 0))
                g.add(row)
            return g.arrange(DOWN, aligned_edge=LEFT, buff=0.12).move_to([0, -2.6, 0])
        self.add(always_redraw(ro))
        self.reveal(T("again, in slow motion", size=15, opacity=0.65).move_to([2.4, 1.9, 0]), T_RACE[1] - 0.6)

        eq = MathTex(r"x=r(\theta-\sin\theta)", r",\quad", r"y=r(1-\cos\theta)", font_size=32, color=GREEN)
        eq.move_to([0, -3.55, 0])
        self.reveal(eq, T_RACE[1] + 3.0)
