import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template2 import *

DT = 1 / 60; TT = np.arange(0, 26 + DT, DT); NT = len(TT)
M_PER = 10.0                                   # metres per screen unit


def truth(t):
    return np.array([-3.3 + 6.4 * t / 26, 1.75 * np.sin(0.32 * t) - 0.1])


P_TRUE = np.array([truth(t) for t in TT])
V_TRUE = np.gradient(P_TRUE, DT, axis=0)
rng = np.random.default_rng(21)
SIG = 0.4; MEAS_DT = 0.12
MEAS_T = np.arange(0.4, 26, MEAS_DT)
MEAS = np.array([truth(t) + rng.normal(0, SIG, 2) for t in MEAS_T])

# dead reckoning from t = 5 with a small speed and heading error
DR0 = 5.0
DR = np.full((NT, 2), np.nan)
i0 = int(DR0 / DT); DR[i0] = P_TRUE[i0]
c, s = np.cos(np.radians(7)), np.sin(np.radians(7))
for i in range(i0 + 1, NT):
    v = V_TRUE[i] * 1.07
    DR[i] = DR[i - 1] + np.array([c * v[0] - s * v[1], s * v[0] + c * v[1]]) * DT

# Kalman filter: predict with the same (slightly wrong) physics as dead reckoning, correct with GPS
U = np.zeros((NT, 2))
for i in range(NT):
    v = V_TRUE[i] * 1.07
    U[i] = np.array([c * v[0] - s * v[1], s * v[0] + c * v[1]])
X = MEAS[0].copy(); P = np.eye(2) * SIG ** 2
QQ = 0.01 * DT; RR = SIG ** 2
KF = np.zeros((NT, 2)); KS = np.zeros(NT); mi = 0
for i, t in enumerate(TT):
    X = X + U[i] * DT; P = P + np.eye(2) * QQ
    if mi < len(MEAS_T) and t >= MEAS_T[mi]:
        K = P[0, 0] / (P[0, 0] + RR)
        X = X + K * (MEAS[mi] - X); P = P * (1 - K); mi += 1
    KF[i] = X; KS[i] = np.sqrt(P[0, 0])


def idx(t):
    return int(np.clip(round(t / DT), 0, NT - 1))


def rms(est, t, win=3.0):
    a, b = idx(t - win), idx(t)
    e = est[a:b + 1] - P_TRUE[a:b + 1]
    e = e[~np.isnan(e[:, 0])]
    return float(np.sqrt(np.mean(np.sum(e ** 2, 1)))) * M_PER if len(e) else 0.0


def meas_rms(t, win=3.0):
    m = (MEAS_T <= t) & (MEAS_T > t - win)
    if not m.any():
        return 0.0
    e = MEAS[m] - np.array([truth(x) for x in MEAS_T[m]])
    return float(np.sqrt(np.mean(np.sum(e ** 2, 1)))) * M_PER


class P206Kalman(WonderLoop2):
    SUBJECT = "Maths"
    TOPIC = "Kalman Filter"
    HOOK = ("How does a car know exactly where it is when GPS is off by metres? It keeps two guesses: one from physics "
            "(where it should be, given its speed and steering) and one from the sensors. Physics drifts over time; "
            "sensors jitter. The Kalman filter blends them, trusting each in proportion to how reliable it is, and "
            "beats both.")
    CAPS = [("GPS alone is noisy: the fixes jump around", PINK, 0.3, 5.0),
            ("physics alone drifts: small errors add up", AMBER, 5.1, 10.9),
            ("blend both by how much you trust each: Kalman", GREEN, 11.0, 99)]
    FACTS = [("Apollo used a Kalman filter to navigate to the Moon", WHITE),
             ("phones blend GPS with motion sensors the same way", CYAN),
             ("rockets fuse gyros, GPS and radar like this to land", AMBER)]

    def build(self):
        t = self.t

        def scene():
            tt = t.get_value(); g = VGroup(); i = idx(tt); a = stage(tt, 0.1, 0.5)
            # true path so far and the car
            pts = P_TRUE[:i + 1:3]
            if len(pts) > 1:
                g.add(VMobject(stroke_color=WHITE, stroke_width=2, stroke_opacity=0.35).set_points_as_corners(np.c_[pts, np.zeros(len(pts))]))
            v = V_TRUE[i]; ang = np.arctan2(v[1], v[0])
            g.add(Triangle(stroke_width=0).set_fill(WHITE, a).scale(0.16).rotate(ang - np.pi / 2).move_to([*P_TRUE[i], 0]))
            # GPS fixes
            for k, (mt, m) in enumerate(zip(MEAS_T, MEAS)):
                age = tt - mt
                if 0 <= age < 2.5:
                    g.add(Dot([*m, 0], radius=0.085, color=PINK).set_opacity(a * (1 - age / 2.5) * (0.6 if age > 0.15 else 1)))
            # dead reckoning
            kd = stage(tt, DR0, 0.4)
            if kd > 1e-3 and i > i0 + 1:
                d = DR[i0:i + 1:3]
                g.add(VMobject(stroke_color=AMBER, stroke_width=4, stroke_opacity=kd).set_points_as_corners(np.c_[d, np.zeros(len(d))]))
                g.add(Dot([*DR[i], 0], radius=0.09, color=AMBER).set_opacity(kd))
            # Kalman estimate
            kk = stage(tt, 11.0, 0.5)
            if kk > 1e-3:
                k0 = idx(11.0)
                e = KF[k0:i + 1:3]
                if len(e) > 1:
                    g.add(VMobject(stroke_color=GREEN, stroke_width=5, stroke_opacity=kk).set_points_as_corners(np.c_[e, np.zeros(len(e))]))
                g.add(Circle(2 * KS[i], stroke_color=GREEN, stroke_width=2.5).set_fill(GREEN, 0.12 * kk).move_to([*KF[i], 0]).set_stroke(opacity=kk))
                g.add(Dot([*KF[i], 0], radius=0.09, color=GREEN).set_opacity(kk))
            # error readouts
            rows = [("GPS", PINK, meas_rms(tt), 0.6), ("physics", AMBER, rms(DR, tt), DR0 + 0.5), ("Kalman", GREEN, rms(KF, tt), 11.3)]
            items = VGroup()
            for name, col, err, t0 in rows:
                k = stage(tt, t0, 0.5)
                items.add(fo(VGroup(L(name, 16, col, BOLD), L(f"±{err:.1f} m" if tt > t0 else "", 20, col, BOLD)).arrange(DOWN, buff=0.06), k))
            items.arrange(RIGHT, buff=0.7).move_to([0.3, -2.7, 0])
            g.add(items)
            g.add(fo(L("error", 15, WHITE).move_to([-2.2, -2.7, 0]), a))
            g.add(fo(VGroup(Triangle(stroke_width=0).set_fill(WHITE, 1).scale(0.1).rotate(-np.pi / 2), L("true position", 14, WHITE)).arrange(RIGHT, buff=0.1)
                     .move_to([-3.0, 2.35, 0]), a))
            return g
        self.add(fast_redraw(scene))
