import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template import *

SIG, RHO, BETA = 10.0, 28.0, 8 / 3
DT, NSTEP = 0.004, 9000
EPS = 1e-5


def lorenz(p):
    x, y, z = p
    return np.array([SIG * (y - x), x * (RHO - z) - y, x * y - BETA * z])


def run(p0):
    p = np.array(p0, float); out = np.zeros((NSTEP, 3))
    for i in range(NSTEP):
        out[i] = p
        k1 = lorenz(p); k2 = lorenz(p + DT / 2 * k1); k3 = lorenz(p + DT / 2 * k2); k4 = lorenz(p + DT * k3)
        p = p + DT / 6 * (k1 + 2 * k2 + 2 * k3 + k4)
    return out


TA = run([1.0, 1.0, 1.0])
TB = run([1.0 + EPS, 1.0, 1.0])
DIST = np.linalg.norm(TA - TB, axis=1)
SCALE = 0.07
CEN = np.array([0, 0.75, 0])
T_GO, RUN = 2.6, 13.0
D = 18.5
TAIL = 900


def idx(t):
    return int(np.clip((t - T_GO) / RUN, 0, 1) * (NSTEP - 1))


def proj(P, ang):
    x, y, z = P[:, 0], P[:, 1], P[:, 2] - 25
    c, s = np.cos(ang), np.sin(ang)
    X = c * x + s * y; Yd = -s * x + c * y
    el = np.deg2rad(12)
    Y = z * np.cos(el) + Yd * np.sin(el)
    return np.c_[X * SCALE, Y * SCALE, np.zeros(len(P))] + CEN


def view(t):
    return 0.35 + 0.18 * t


class P093Lorenz(WonderLoop):
    SUBJECT = "Maths"
    TOPIC = "Butterfly Effect"
    DURATION = D
    HOOK = ("Two starting points that differ by 0.00001. For a while they move together, then suddenly they go "
            "completely different ways. That's the butterfly effect, and it's why weather can't be forecast weeks ahead.")

    def build(self):
        t = self.t

        def ghost():
            tt = t.get_value(); fk = self.k(0.4, 1.2)
            pts = proj(TA[::6], view(tt))
            return VMobject(stroke_color=WHITE, stroke_width=1).set_points_as_corners(pts).set_stroke(opacity=0.08 * fk)
        self.add(always_redraw(ghost))

        def trails():
            tt = t.get_value(); fk = self.kf(); g = VGroup(); i = idx(tt)
            if tt < T_GO - 0.8: return g
            a = stage(tt, T_GO - 0.8, 0.6)
            for T_, c in ((TA, CYAN), (TB, PINK)):
                lo = max(0, i - TAIL)
                seg = T_[lo:i + 1:3]
                if len(seg) < 2: seg = T_[i:i + 1].repeat(2, 0)
                P = proj(seg, view(tt))
                n = len(P)
                for k0 in range(0, n - 1, max(1, n // 12)):
                    k1 = min(n, k0 + max(1, n // 12) + 1)
                    op = (0.15 + 0.85 * (k1 / n)) * fk * a
                    g.add(VMobject(stroke_color=c, stroke_width=3).set_points_as_corners(P[k0:k1]).set_stroke(opacity=op))
                head = proj(T_[i:i + 1], view(tt))[0]
                g.add(Dot(head, radius=0.17, color=c).set_opacity(0.2 * fk * a), Dot(head, radius=0.075, color=c).set_opacity(fk * a))
            return g
        self.add(always_redraw(trails))

        self.reveal(T("weather, simplified into 3 equations", size=16, opacity=0.75).move_to([0, 3.07, 0]), 0.6)
        lg = VGroup(VGroup(Dot(radius=0.07, color=CYAN), T("start  1.00000", size=15, opacity=0.9)).arrange(RIGHT, buff=0.12),
                    VGroup(Dot(radius=0.07, color=PINK), T("start  1.00001", size=15, opacity=0.9)).arrange(RIGHT, buff=0.12)
                    ).arrange(RIGHT, buff=0.7).move_to([0, -1.75, 0])
        self.reveal(lg[0], T_GO - 1.0); self.reveal(lg[1], T_GO - 0.6)

        def ro():
            tt = t.get_value(); fk = self.k(T_GO); d = DIST[idx(tt)]
            apart = d > 1.0
            txt = T("far apart: the future is unpredictable" if apart else "still moving together", size=16,
                    color=AMBER if apart else GREEN)
            num = VGroup(T("gap", size=15, opacity=0.7), DecimalNumber(d, num_decimal_places=5 if d < 0.01 else 2, font_size=32, color=WHITE)).arrange(RIGHT, buff=0.15)
            return VGroup(num, txt).arrange(DOWN, buff=0.15).move_to([0, -2.45, 0]).set_opacity(fk)
        self.add(always_redraw(ro))

        eq = MathTex(r"\dot x=\sigma(y-x)", r",\ \ \dot y=x(\rho-z)-y", r",\ \ \dot z=xy-\beta z", font_size=30, color=WHITE)
        eq.move_to([0, -3.35, 0]).set_opacity(0.85)
        self.reveal(eq, T_GO + 4.0)
