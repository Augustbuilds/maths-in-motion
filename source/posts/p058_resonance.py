import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template import *

BAR_Y = 2.75
XD, LD = -2.9, 2.0
XS = [-1.6, -0.55, 0.5, 1.55, 2.6]
LS = [0.95, 1.45, 2.0, 2.45, 2.85]
CK = 5.55
WD = CK / np.sqrt(LD)
GAM = 0.35
T0 = 3.2
D = 19.0


def amp(L):
    w = CK / np.sqrt(L)
    return 1 / np.sqrt((w ** 2 - WD ** 2) ** 2 + (GAM * WD) ** 2)


AMAX = amp(LD)


def angle(L, t):
    if t < T0: return 0.0
    w = CK / np.sqrt(L)
    phi = np.arctan2(GAM * WD, w ** 2 - WD ** 2)
    env = 1 - np.exp(-(t - T0) / 2.6)
    return 0.42 * amp(L) / AMAX * env * np.sin(WD * (t - T0) - phi)


class P058Resonance(WonderLoop):
    SUBJECT = "Physics"
    TOPIC = "Resonance"
    DURATION = D
    HOOK = ("Push a swing at just the right rhythm and it goes higher and higher. Every object has a natural "
            "rhythm, and matching it is resonance. It can shatter a glass or shake a bridge.")

    def build(self):
        t = self.t
        self.draw(Line([-3.4, BAR_Y, 0], [3.2, BAR_Y, 0], stroke_color=WHITE, stroke_width=4), 0.3, 0.8)

        def pends():
            tt = t.get_value(); fk = self.kf(); g = VGroup()
            items = [(XD, LD, AMBER, 1.0, 0.3 * np.sin(WD * (tt - T0)) * smooth01((tt - T0) / 0.8) if tt > T0 else 0.0, 0.2)]
            for i, (x, L) in enumerate(zip(XS, LS)):
                col = GREEN if abs(L - LD) < 1e-6 else WHITE
                items.append((x, L, col, 1.6 + 0.2 * i, angle(L, tt), 0.13))
            for x, L, col, st, th, r in items:
                a = self.k(st if st > 1 else 1.0)
                top = np.array([x, BAR_Y, 0]); b = top + L * np.array([np.sin(th), -np.cos(th), 0])
                g.add(Line(top, b, stroke_color=WHITE, stroke_width=2, stroke_opacity=0.7 * a), Dot(b, radius=r, color=col).set_opacity(a))
            return g
        self.add(always_redraw(pends))
        self.reveal(T("driver", size=15, color=AMBER).move_to([XD, BAR_Y - LD - 0.45, 0]), 1.2)
        self.reveal(T("same length as the driver", size=15, color=GREEN).move_to([XS[2], -0.6, 0]), T0 + 3.0)

        ax = Axes(x_range=[0.8, 3.0, 1], y_range=[0, 1.1, 1], x_length=4.8, y_length=1.3,
                  axis_config=dict(stroke_color=WHITE, stroke_width=1.8, stroke_opacity=0.5, include_tip=False, include_ticks=False)).move_to([0.2, -2.05, 0])
        self.draw(ax.copy(), T0 + 4.0, 0.7)
        curve = ax.plot(lambda L: amp(L) / AMAX, x_range=[0.85, 2.95], color=GREEN, stroke_width=4)
        self.draw(curve, T0 + 4.6, 1.4)
        for L, x in zip(LS, XS):
            self.reveal(Dot(ax.c2p(L, amp(L) / AMAX), radius=0.06, color=GREEN if abs(L - LD) < 1e-6 else WHITE), T0 + 6.0)
        self.reveal(T("swing size", size=13, opacity=0.5).move_to(ax.c2p(0.8, 1.1) + LEFT * 0.1 + UP * 0.1), T0 + 4.2)
        self.reveal(T("pendulum length →", size=13, opacity=0.5).move_to(ax.c2p(2.6, 0) + DOWN * 0.22), T0 + 4.2)
        self.reveal(T("only the matching rhythm builds up big swings", size=16, opacity=0.8).move_to([0, -3.35, 0]), T0 + 6.5)
