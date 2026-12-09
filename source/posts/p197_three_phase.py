import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template2 import *

GC = np.array([-2.1, -0.3]); GR = 1.15
OM = 2 * np.pi * 0.36                       # magnet angular speed (rad/s of video)
PH = [np.pi / 2, np.pi / 2 + 2 * np.pi / 3, np.pi / 2 + 4 * np.pi / 3]
COLS = [CYAN, AMBER, PINK]
WAVE_ON = [0.8, 5.2, 5.9]
WX0, WX1, WY = 0.3, 3.7, 1.35; WA = 0.75
PX0, PX1, PY0 = 0.3, 3.7, -2.55; PA = 0.62
WIN = 2 * 2 * np.pi / OM                     # two cycles visible


def ang(t):
    return OM * t + np.pi / 2 - OM * 0.8      # magnet points at coil 1 when its wave starts


def volt(k, t):
    return np.cos(ang(t) - PH[k])


class P197ThreePhase(WonderLoop2):
    SUBJECT = "Physics"
    TOPIC = "Three-Phase AC"
    HOOK = ("Power stations don't make one alternating current, they make three. A spinning magnet sweeps past three "
            "coils spaced a third of a turn apart, so each coil's voltage rises and falls a third of a cycle after the "
            "last. Add their power together and the dips cancel: a smooth, constant flow, which is why grids and "
            "electric motors run on three-phase.")
    CAPS = [("a spinning magnet sweeps past 3 coils in turn", WHITE, 0.3, 5.0),
            ("3 waves, each a third of a cycle behind the last", AMBER, 5.1, 11.0),
            ("added together, the power is smooth and steady", GREEN, 11.1, 99)]
    FACTS = [("the grid makes and carries power as three phases", WHITE),
             ("balanced, the three currents add to zero at every instant", CYAN),
             ("a three-phase field spins the motor in most EVs", AMBER)]

    def build(self):
        t = self.t
        self.reveal(VGroup(Circle(GR + 0.42, stroke_color=WHITE, stroke_width=3).move_to([*GC, 0])), 0.1)
        self.reveal(VGroup(L("generator", 18, WHITE, BOLD).move_to([GC[0], GC[1] - GR - 0.75, 0])), 0.3)

        def scene():
            tt = t.get_value(); g = VGroup(); a = stage(tt, 0.1, 0.5)
            # coils, glowing with their voltage
            for k in range(3):
                d = np.array([np.cos(PH[k]), np.sin(PH[k])])
                p = GC + d * GR
                vv = abs(volt(k, tt))
                coil = VGroup(Rectangle(width=0.62, height=0.36, stroke_color=COLS[k], stroke_width=3).set_fill(COLS[k], 0.15 + 0.75 * vv * vv))
                for j in range(4):
                    coil.add(Line([-0.24 + 0.16 * j, -0.18, 0], [-0.24 + 0.16 * j, 0.18, 0], stroke_color=COLS[k], stroke_width=2))
                coil.rotate(PH[k] - np.pi / 2).move_to([*p, 0])
                g.add(fo(coil, a))
                g.add(fo(L(str(k + 1), 18, COLS[k], BOLD).move_to([*(GC + d * (GR + 0.72)), 0]), a))
            # spinning magnet
            th = ang(tt); d = np.array([np.cos(th), np.sin(th)])
            n_end = GC + d * 0.85; s_end = GC - d * 0.85
            g.add(fo(VGroup(Line([*GC, 0], [*n_end, 0], stroke_color=GREEN, stroke_width=22),
                            Line([*GC, 0], [*s_end, 0], stroke_color=WHITE, stroke_width=22),
                            L("N", 16, BLACK, BOLD).move_to([*(GC + d * 0.62), 0]), L("S", 16, BLACK, BOLD).move_to([*(GC - d * 0.62), 0]),
                            Dot([*GC, 0], radius=0.08, color=BLACK)), a))
            # scrolling voltage plot
            kw = stage(tt, 0.6, 0.5)
            g.add(fo(VGroup(Line([WX0, WY, 0], [WX1, WY, 0], stroke_color=WHITE, stroke_width=1.5, stroke_opacity=0.5),
                            Line([WX0, WY - WA - 0.1, 0], [WX0, WY + WA + 0.1, 0], stroke_color=WHITE, stroke_width=2),
                            L("voltage", 16, WHITE).move_to([WX0 + 0.5, WY + WA + 0.3, 0])), kw))
            ts = np.linspace(tt - WIN, tt, 140)
            for k in range(3):
                m = ts >= WAVE_ON[k]
                if m.sum() < 2:
                    continue
                xs = WX0 + (ts[m] - (tt - WIN)) / WIN * (WX1 - WX0)
                ys = WY + WA * volt(k, ts[m])
                g.add(VMobject(stroke_color=COLS[k], stroke_width=4).set_points_as_corners(np.c_[xs, ys, np.zeros(len(xs))]))
                g.add(Dot([xs[-1], ys[-1], 0], radius=0.07, color=COLS[k]))
            # one-third-cycle marker
            kd = stage(tt, 6.6, 0.5) * (1 - stage(tt, 10.8, 0.5))
            if kd > 1e-3:
                T3 = (2 * np.pi / 3) / OM / WIN * (WX1 - WX0)
                y = WY - WA - 0.3
                g.add(fo(VGroup(DoubleArrow([WX1 - 0.35 - T3, y, 0], [WX1 - 0.35, y, 0], buff=0, stroke_width=3, color=AMBER, tip_length=0.15),
                                L("⅓ cycle", 16, AMBER, BOLD).move_to([WX1 - 0.35 - T3 / 2, y - 0.28, 0])), kd))
            # power: one phase pulses, three phases are steady
            kp = stage(tt, 11.1, 0.6)
            if kp > 1e-3:
                g.add(fo(VGroup(Line([PX0, PY0, 0], [PX1, PY0, 0], stroke_color=WHITE, stroke_width=2),
                                Line([PX0, PY0, 0], [PX0, PY0 + 2 * PA + 0.25, 0], stroke_color=WHITE, stroke_width=2),
                                L("power", 16, WHITE).move_to([PX0 + 0.45, PY0 + 2 * PA + 0.42, 0])), kp))
                ts2 = np.linspace(max(tt - WIN, 11.1 - 0.0), tt, 120)
                if len(ts2) > 1 and ts2[-1] - ts2[0] > 0.05:
                    xs = PX0 + (ts2 - (tt - WIN)) / WIN * (PX1 - PX0)
                    p1 = 2 * volt(0, ts2) ** 2
                    p3 = (2 / 3) * sum(volt(k, ts2) ** 2 for k in range(3))
                    g.add(VMobject(stroke_color=CYAN, stroke_width=3, stroke_opacity=0.8 * kp).set_points_as_corners(np.c_[xs, PY0 + PA * p1, np.zeros(len(xs))]))
                    g.add(VMobject(stroke_color=GREEN, stroke_width=6, stroke_opacity=kp).set_points_as_corners(np.c_[xs, PY0 + PA * p3, np.zeros(len(xs))]))
                g.add(fo(VGroup(L("one phase", 16, CYAN), L("three phases", 16, GREEN, BOLD)).arrange(RIGHT, buff=0.3)
                         .move_to([(PX0 + PX1) / 2, PY0 - 0.32, 0]), stage(tt, 11.6, 0.5)))
            return g
        self.add(fast_redraw(scene))
