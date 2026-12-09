import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template2 import *
from space import rocket

G, KP, KD, KI, UMAX, DRAG = 1.0, 4.0, 2.6, 1.6, 3.0, 0.3
CTRL = [("P", PINK, 0.8, -2.55, (KP, 0, 0)), ("P+D", AMBER, 5.0, 0.0, (KP, KD, 0)), ("P+I+D", GREEN, 9.9, 2.55, (KP, KD, KI))]
TSPAN = 8.0
DT = 1 / 400
TT = np.arange(0, 30, DT)


def run(gains):
    kp, kd, ki = gains
    h = v = integ = 0.0; H = []; U = []
    for t in TT:
        e = 1.0 - h
        integ += e * DT
        u = float(np.clip(kp * e - kd * v + ki * integ, 0, UMAX))
        v += (u - G - DRAG * v) * DT; h += v * DT
        if h < 0:
            h, v = 0.0, max(v, 0.0)
        H.append(h); U.append(u)
    return np.array(H), np.array(U)


SIMS = [run(c[4]) for c in CTRL]
BASE, SC = 0.4, 1.25                     # rocket height scale: h=0 -> y=BASE, h=1 -> target line
GX0, GX1, GY0, GY1 = -3.2, 3.35, -2.6, -0.35


def gp(ts, h):
    return np.array([GX0 + ts / TSPAN * (GX1 - GX0 - 0.2), GY0 + h / 1.5 * (GY1 - GY0)])


class P176PID(WonderLoop2):
    SUBJECT = "Engineering"
    TOPIC = "PID Control"
    HOOK = ("PID control is the simple rule behind autopilots, drones and landing rockets. P pushes harder the further "
            "you are from the target, but on its own it wobbles and falls short. D eases off as you close in, killing "
            "the wobble. I slowly adds up any leftover error until it's gone.")
    CAPS = [("P: push harder the further you are from target", PINK, 0.3, 4.7),
            ("D: ease off as you close in: no more wobble", AMBER, 4.8, 9.6),
            ("I: add up the leftover error until it's gone", GREEN, 9.7, 99)]
    FACTS = [("P = proportional, I = integral, D = derivative", WHITE),
             ("cruise control, thermostats and drones all use it", CYAN),
             ("first worked out in the 1920s to steer ships", AMBER)]

    def build(self):
        t = self.t
        ty = BASE + SC
        self.reveal(VGroup(DashedLine([-3.6, ty, 0], [3.6, ty, 0], dash_length=0.1, stroke_color=WHITE, stroke_width=2.5, stroke_opacity=0.7),
                           L("target", 17, WHITE).move_to([-3.35, ty + 0.22, 0])), 0.2)
        self.reveal(VGroup(Arrow([GX0, GY0, 0], [GX1, GY0, 0], buff=0, stroke_width=3, color=WHITE, max_tip_length_to_length_ratio=0.03),
                           Arrow([GX0, GY0, 0], [GX0, GY1 + 0.1, 0], buff=0, stroke_width=3, color=WHITE, max_tip_length_to_length_ratio=0.1),
                           DashedLine([GX0, gp(0, 1)[1], 0], [GX1 - 0.2, gp(0, 1)[1], 0], dash_length=0.08, stroke_color=WHITE, stroke_width=2, stroke_opacity=0.5),
                           L("height", 16, WHITE).move_to([GX0 + 0.45, GY1 + 0.2, 0]), L("time", 16, WHITE).move_to([GX1 - 0.4, GY0 - 0.22, 0])), 0.4)

        def scene():
            tt = t.get_value(); g = VGroup()
            for (name, col, t0, x, _), (H, U) in zip(CTRL, SIMS):
                k = stage(tt, t0 - 0.6, 0.5)
                if k < 1e-3:
                    continue
                ts = max(tt - t0, 0.0)
                i = min(int(ts / DT), len(TT) - 1)
                h, u = H[i], U[i]
                y = BASE + SC * h
                g.add(rocket((x, y + 0.05), h=0.75, w=0.24, fuel=0.6, flame=(u / UMAX) * 0.9 * (1 if ts > 0 else 0), t=tt, op=k, fuel_col=col))
                g.add(fo(L(name, 20, col, BOLD).next_to([x + 0.3, BASE + 0.15, 0], RIGHT, buff=0), k))
                n = min(int(min(ts, TSPAN) / DT), len(TT) - 1)
                if n > 2:
                    idx = np.arange(0, n + 1, 20)
                    pts = np.array([gp(TT[j], H[j]) for j in idx])
                    g.add(VMobject(stroke_color=col, stroke_width=4).set_points_as_corners(np.c_[pts, np.zeros(len(pts))]).set_stroke(opacity=k))
                    g.add(Dot([*pts[-1], 0], radius=0.07, color=col).set_opacity(k))
            return g
        self.add(fast_redraw(scene))
