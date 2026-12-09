import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template2 import *

SC = np.array([-0.7, -0.25])
RATIO = 1 / 600.0                         # wheel inertia / satellite inertia
DT = 1 / 240
TS = np.arange(0, 27, DT)
SLEWS = [(1.4, 3.6, +1), (5.6, 8.4, -1), (11.0, 13.6, +1), (16.0, 18.6, -1), (21.0, 23.6, +1)]
WMAX = 2 * np.pi * 50                     # wheel: 50 turns a second = 3000 rpm


def wheel_speed(t):
    w = 0.0
    for a, b, s in SLEWS:
        m = (a + b) / 2
        if a <= t <= b:
            w += -s * WMAX * (smooth01((t - a) / 0.6) if t < m else 1 - smooth01((t - (b - 0.6)) / 0.6))
    return w


WS = np.array([wheel_speed(x) for x in TS])
SAT = np.cumsum(-RATIO * WS) * DT * 1.0         # satellite turns the opposite way
WANG = np.cumsum(WS) * DT
STARS = np.random.default_rng(8).uniform([-3.9, -2.9], [3.9, 2.5], (40, 2))


def at(arr, t):
    return float(np.interp(t, TS, arr))


def rot(v, a):
    return np.array([np.cos(a) * v[0] - np.sin(a) * v[1], np.sin(a) * v[0] + np.cos(a) * v[1]])


class P187ReactionWheels(WonderLoop2):
    SUBJECT = "Physics"
    TOPIC = "Reaction Wheels"
    HOOK = ("How does a satellite turn in empty space, with nothing to push against? A reaction wheel. Spin a heavy wheel "
            "inside it one way, and the whole satellite turns slowly the other way, because the total spin must stay "
            "the same. Stop the wheel and the satellite stops, pointing exactly where you want.")
    CAPS = [("no air, nothing to push on: how does it turn?", WHITE, 0.3, 4.7),
            ("spin a wheel one way: the satellite turns the other", CYAN, 4.8, 9.6),
            ("stop the wheel and it stops: aimed exactly", GREEN, 9.7, 99)]
    FACTS = [("total spin can't change: conservation of angular momentum", WHITE),
             ("three wheels, one per axis, can point it any way", AMBER),
             ("space telescopes aim this way without using fuel", CYAN)]

    def build(self):
        t = self.t
        self.reveal(VGroup(*[Dot([*p, 0], radius=0.025, color=WHITE).set_opacity(0.6) for p in STARS]), 0.1)

        def scene():
            tt = t.get_value(); g = VGroup(); a = stage(tt, 0.1, 0.5)
            th = at(SAT, tt); wa = at(WANG, tt); w = wheel_speed(tt)
            P = lambda x, y: [*(SC + rot(np.array([x, y]), th)), 0]
            sat = VGroup()
            for s in (-1, 1):
                sat.add(Polygon(P(s * 0.85, -0.25), P(s * 2.1, -0.25), P(s * 2.1, 0.25), P(s * 0.85, 0.25), stroke_color=WHITE, stroke_width=2).set_fill(CYAN, 0.45))
                for k in range(1, 4):
                    xx = s * (0.85 + 1.25 * k / 4)
                    sat.add(Line(P(xx, -0.25), P(xx, 0.25), stroke_color=WHITE, stroke_width=1.2, stroke_opacity=0.6))
            sat.add(Polygon(P(-0.8, -0.8), P(0.8, -0.8), P(0.8, 0.8), P(-0.8, 0.8), stroke_color=WHITE, stroke_width=3).set_fill(BLACK, 1))
            sat.add(Polygon(P(-0.3, 0.8), P(0.3, 0.8), P(0.36, 1.55), P(-0.36, 1.55), stroke_color=WHITE, stroke_width=3).set_fill(BLACK, 1))
            # the wheel inside
            sat.add(Circle(0.55, stroke_color=AMBER, stroke_width=5).move_to([*SC, 0]))
            for k in range(5):
                d = rot(np.array([0.55, 0]), th + wa * 0.02 + k * 2 * np.pi / 5)
                sat.add(Line([*SC, 0], [*(SC + d), 0], stroke_color=AMBER, stroke_width=3))
            g.add(fo(sat, a))
            # pointing line
            tip = SC + rot(np.array([0, 1.55]), th)
            g.add(DashedLine([*tip, 0], [*(SC + rot(np.array([0, 2.55]), th)), 0], dash_length=0.08, stroke_color=GREEN, stroke_width=2.5, stroke_opacity=0.7 * a))
            # spin arrows: wheel vs satellite
            if abs(w) > 1:
                k = min(abs(w) / WMAX, 1)
                sgn = np.sign(w)
                g.add(fo(VGroup(Arc(radius=0.3, start_angle=0.3, angle=sgn * 4.5, arc_center=[*SC, 0], stroke_color=AMBER, stroke_width=4),
                                ), k))
            # readouts
            kr = stage(tt, 1.0, 0.5)
            rpm = w / (2 * np.pi) * 60
            sat_rpm = -RATIO * w / (2 * np.pi) * 60
            g.add(fo(VGroup(VGroup(L("wheel", 18, AMBER, BOLD), L((f"{rpm:+,.0f}" if abs(rpm) > 0.5 else "0") + " rpm", 22, AMBER, BOLD)).arrange(DOWN, buff=0.06),
                            VGroup(L("satellite", 18, CYAN, BOLD), L((f"{sat_rpm:+.1f}" if abs(sat_rpm) > 0.05 else "0.0") + " rpm", 22, CYAN, BOLD)).arrange(DOWN, buff=0.06),
                            VGroup(L("pointing", 18, GREEN, BOLD), L(f"{np.degrees(th):+.0f}°", 22, GREEN, BOLD)).arrange(DOWN, buff=0.06))
                     .arrange(DOWN, buff=0.35).move_to([2.95, -0.2, 0]), kr))
            return g
        self.add(fast_redraw(scene))
