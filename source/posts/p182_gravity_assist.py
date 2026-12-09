import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template2 import *

VP = np.array([0.2, 0.0]); U = 0.214                 # planet velocity, flyby speed relative to the planet
TP = 7.5; P0 = np.array([-0.6 - 0.2 * TP, -0.1])       # planet at x=-0.3 at closest approach
DELTA = np.radians(80); RP = 0.6
E_ = 1 / np.sin(DELTA / 2); A_ = RP / (E_ - 1); MU = U * U * A_; N_ = np.sqrt(MU / A_ ** 3)
IN_ANG = np.radians(100)


def rel_raw(H):
    x = A_ * (E_ - np.cosh(H)); y = -A_ * np.sqrt(E_ * E_ - 1) * np.sinh(H)        # clockwise pass
    return np.array([x, y])


_d = rel_raw(-8.0) - rel_raw(-8.01)
ROT = IN_ANG - np.arctan2(_d[1], _d[0])


def rel(t):
    M = N_ * (t - TP); H = np.arcsinh(M / E_) if abs(M) < 1 else np.sign(M) * np.log(2 * abs(M) / E_ + 1)
    for _ in range(50):
        H = H - (E_ * np.sinh(H) - H - M) / (E_ * np.cosh(H) - 1)
    r = rel_raw(H); c, s_ = np.cos(ROT), np.sin(ROT)
    return np.array([c * r[0] - s_ * r[1], s_ * r[0] + c * r[1]])


DT = 0.01
TS = np.arange(0, 27, DT)
POS = np.array([P0 + VP * x + rel(x) for x in TS])
VEL = np.gradient(POS, DT, axis=0)
V0 = VEL[0]; KMS = 20.0 / np.linalg.norm(V0); T0 = 0.3
TR = np.c_[TS, POS, VEL]


def at(t):
    i = int(np.clip(t / DT, 0, len(TR) - 1))
    return TR[i]


class P182GravityAssist(WonderLoop2):
    SUBJECT = "Space"
    TOPIC = "Gravity Assist"
    HOOK = ("A gravity assist is a free speed boost from a planet. A spacecraft swings close behind a planet as it races "
            "around the Sun. The planet's gravity bends the craft's path and drags it along, so it leaves much faster than "
            "it arrived, and the planet slows down by an unmeasurably tiny amount.")
    CAPS = [("a spacecraft heads for a moving planet", WHITE, 0.3, 4.7),
            ("it swings close behind it: gravity bends its path", CYAN, 4.8, 9.6),
            ("it leaves much faster: a free speed boost", GREEN, 9.7, 99)]
    FACTS = [("the Voyager probes used four planets this way", WHITE),
             ("the planet slows down, but by far too little to notice", AMBER),
             ("flying in front of a planet instead slows you down", CYAN)]

    def build(self):
        t = self.t

        def scene():
            tt = t.get_value(); g = VGroup(); a = stage(tt, 0.1, 0.5)
            pl = P0 + VP * tt
            # planet trail + planet
            g.add(DashedLine([P0[0] - 0.6, P0[1], 0], [3.9, P0[1], 0], dash_length=0.08, stroke_color=AMBER, stroke_width=2, stroke_opacity=0.35 * a))
            g.add(Circle(0.32, stroke_width=0).set_fill(AMBER, a).move_to([*pl, 0]))
            g.add(Arrow([pl[0] + 0.4, pl[1], 0], [pl[0] + 1.0, pl[1], 0], buff=0, stroke_width=5, color=AMBER, max_tip_length_to_length_ratio=0.3).set_opacity(a))
            g.add(fo(L("planet", 17, AMBER, BOLD).move_to([pl[0], pl[1] + 0.55, 0]), a))
            # spacecraft path so far
            ks = stage(tt, T0 - 0.4, 0.4)
            if tt > T0:
                pts = TR[TR[:, 0] <= tt][::25, 1:3]
                if len(pts) > 1:
                    g.add(VMobject(stroke_color=WHITE, stroke_width=3).set_points_smoothly([[*p, 0] for p in pts]).set_stroke(opacity=0.8))
            row = at(tt)
            p = row[1:3]
            v = row[3:5]
            g.add(Dot([*p, 0], radius=0.09, color=WHITE).set_opacity(ks))
            # speed readout + arrows
            sp = np.linalg.norm(v) * KMS
            g.add(fo(VGroup(L("spacecraft speed", 18, WHITE), L(f"{sp:.1f} km/s", 26, GREEN if sp > 23 else CYAN, BOLD)).arrange(DOWN, buff=0.08)
                     .move_to([2.6, -1.2, 0]), stage(tt, 0.6, 0.4)))
            vd = v / np.linalg.norm(v)
            g.add(Arrow([*p, 0], [*(p + v * 3.2), 0], buff=0.1, stroke_width=5, color=GREEN if sp > 23 else CYAN, max_tip_length_to_length_ratio=0.25).set_opacity(ks))
            # ghost arrows: before vs after
            kc = stage(tt, 11.5, 0.6)
            if kc > 1e-3:
                vin = V0; vout = TR[-1, 3:5]
                base = np.array([0.1, -2.7])
                g.add(fo(VGroup(Arrow([*base, 0], [*(base + vin * 4.0), 0], buff=0, stroke_width=6, color=CYAN, max_tip_length_to_length_ratio=0.2),
                                L("before", 17, CYAN, BOLD).next_to([*(base + vin * 2.0), 0], LEFT, buff=0.1)), kc))
                base2 = np.array([1.3, -2.7])
                g.add(fo(VGroup(Arrow([*base2, 0], [*(base2 + vout * 4.0), 0], buff=0, stroke_width=6, color=GREEN, max_tip_length_to_length_ratio=0.2),
                                L("after", 17, GREEN, BOLD).next_to([*(base2 + vout * 2.0), 0], UP, buff=0.15)), kc))
            return g
        self.add(fast_redraw(scene))
