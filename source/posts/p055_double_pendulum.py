import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template import *

PIV = np.array([0, 1.45, 0]); L1 = L2 = 1.25; G = 9.8
T_GO = 3.0
D = 19.0
FPS_SIM = 240


def deriv(s):
    th1, th2, w1, w2 = s
    d = th1 - th2; den = 3 - np.cos(2 * d)
    a1 = (-G * 3 * np.sin(th1) - G * np.sin(th1 - 2 * th2) - 2 * np.sin(d) * (w2 ** 2 * L2 + w1 ** 2 * L1 * np.cos(d))) / (L1 * den)
    a2 = (2 * np.sin(d) * (w1 ** 2 * L1 * 2 + G * 2 * np.cos(th1) + w2 ** 2 * L2 * np.cos(d))) / (L2 * den)
    return np.array([w1, w2, a1, a2])


def simulate(s0):
    n = int((D - T_GO) * FPS_SIM) + 2; out = np.zeros((n, 4)); s = np.array(s0, float); h = 1 / FPS_SIM * 0.55
    for i in range(n):
        out[i] = s
        k1 = deriv(s); k2 = deriv(s + h / 2 * k1); k3 = deriv(s + h / 2 * k2); k4 = deriv(s + h * k3)
        s = s + h / 6 * (k1 + 2 * k2 + 2 * k3 + k4)
    return out


S0 = [np.deg2rad(125), np.deg2rad(150), 0, 0]
SA = simulate(S0)
SB = simulate([S0[0] + np.deg2rad(0.001), S0[1], 0, 0])


def pts(S, t):
    i = int(np.clip((t - T_GO) * FPS_SIM, 0, len(S) - 1))
    th1, th2 = S[i, 0], S[i, 1]
    p1 = PIV + L1 * np.array([np.sin(th1), -np.cos(th1), 0])
    p2 = p1 + L2 * np.array([np.sin(th2), -np.cos(th2), 0])
    return p1, p2


class P055DoublePendulum(WonderLoop):
    SUBJECT = "Physics"
    TOPIC = "Double Pendulum"
    DURATION = D
    HOOK = ("Two pendulums, released a thousandth of a degree apart. For a few seconds they move as one, then "
            "they go completely different ways. That's chaos: tiny differences, huge consequences.")

    def build(self):
        t = self.t
        self.reveal(Dot(PIV, radius=0.07, color=WHITE), 0.3)

        def trail(S, col):
            tt = t.get_value(); g = VGroup()
            if tt < T_GO + 0.05: return g
            ts = np.linspace(max(T_GO, tt - 2.2), tt, 90)
            P = [pts(S, x)[1] for x in ts]
            for i in range(len(P) - 1):
                g.add(Line(P[i], P[i + 1], stroke_color=col, stroke_width=3, stroke_opacity=(i / len(P)) ** 1.5 * 0.9 * self.kf()))
            return g

        def arms(S, col, st):
            tt = t.get_value(); f = self.k(st); p1, p2 = pts(S, tt)
            return VGroup(Line(PIV, p1, stroke_color=WHITE, stroke_width=3, stroke_opacity=0.7 * f), Line(p1, p2, stroke_color=WHITE, stroke_width=3, stroke_opacity=0.7 * f),
                          Dot(p1, radius=0.09, color=col).set_opacity(f), Dot(p2, radius=0.13, color=col).set_opacity(f))
        self.add(always_redraw(lambda: trail(SA, CYAN)), always_redraw(lambda: trail(SB, PINK)))
        self.add(always_redraw(lambda: arms(SB, PINK, 1.4)), always_redraw(lambda: arms(SA, CYAN, 0.8)))

        def ro():
            tt = t.get_value(); fk = self.k(1.8)
            _, a = pts(SA, tt); _, b = pts(SB, tt); d = np.linalg.norm(a - b)
            g = VGroup(T("distance between the two ends", size=15, opacity=0.7), DecimalNumber(d, num_decimal_places=3, font_size=36, color=GREEN if d < 0.05 else AMBER)).arrange(RIGHT, buff=0.15)
            return g.move_to([0, -2.25, 0]).set_opacity(fk)
        self.add(always_redraw(ro))
        self.reveal(legend((CYAN, "pendulum A"), (PINK, "pendulum B: started 0.001° different"), size=15).move_to([0, 3.05, 0]), 1.6)
        self.reveal(T("chaos: tiny change in, huge difference out", size=18, color=AMBER, weight=MEDIUM).move_to([0, -3.0, 0]), 11.0)
