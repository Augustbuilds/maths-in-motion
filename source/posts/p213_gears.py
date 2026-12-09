import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template2 import *

M_ = 0.15                                   # module: radius per tooth
NS, NB = 12, 36
RS, RB = 0.66, 1.98
CS = np.array([-2.75, 0.15]); CB = CS + np.array([RS + RB, 0])
DRUM = 0.42
OMEGA = 1.6                                 # small gear, rad per video second


def gear_pts(n, r, ang):
    pts = []
    tooth = 0.16
    for k in range(n):
        a0 = ang + 2 * np.pi * k / n
        for f, rr in ((0.0, r - tooth / 2), (0.18, r + tooth / 2), (0.5, r + tooth / 2), (0.68, r - tooth / 2)):
            a = a0 + f * 2 * np.pi / n
            pts.append([rr * np.cos(a), rr * np.sin(a), 0])
    return pts


def gear(c, n, r, ang, col, fill):
    g = VGroup(Polygon(*gear_pts(n, r, ang), stroke_color=col, stroke_width=3).set_fill(col, fill).shift([*c, 0]))
    for k in range(4 if n > 20 else 3):
        a = ang + k * 2 * np.pi / (4 if n > 20 else 3)
        g.add(Line([*c, 0], [*(c + (r - 0.3) * np.array([np.cos(a), np.sin(a)])), 0], stroke_color=col, stroke_width=4))
    g.add(Dot([*c, 0], radius=0.09, color=WHITE))
    return g


def angle_s(t):
    return OMEGA * t


def angle_b(t):
    return -OMEGA * t * NS / NB + np.pi / NB * 1.0


def lift(t):
    return 0.0 if t < 5.4 else min(0.3, (t - 5.4) * OMEGA * NS / NB * DRUM * 0.25)


def curl(c, r, frac, col, op, sign):
    a0 = np.pi * 0.15; a1 = a0 + sign * 2 * np.pi * 0.62 * frac
    pts = [[*(c + r * np.array([np.cos(a), np.sin(a)])), 0] for a in np.linspace(a0, a1, 30)]
    v = VMobject(stroke_color=col, stroke_width=5, stroke_opacity=op).set_points_smoothly(pts)
    end = np.array(pts[-1][:2]); prev = np.array(pts[-3][:2]); d = end - prev
    tip = Triangle(stroke_width=0).set_fill(col, op).scale(0.12).rotate(np.arctan2(d[1], d[0]) - np.pi / 2).move_to([*end, 0])
    return VGroup(v, tip)


class P213Gears(WonderLoop2):
    SUBJECT = "Physics"
    TOPIC = "Gears & Torque"
    HOOK = ("Why do electric cars have a gearbox at all? A small gear with 12 teeth driving a big one with 36 makes the big "
            "one turn 3 times slower, but with 3 times the twisting force, the torque. Speed times torque is power, and "
            "gears can't create power: they just trade speed for force. Motors spin fast; wheels need force.")
    CAPS = [("a 12-tooth gear drives a 36-tooth gear: 3× slower", WHITE, 0.3, 5.1),
            ("but with 3 times the twisting force: torque", AMBER, 5.2, 11.0),
            ("speed × torque = power: gears only trade them", GREEN, 11.1, 99)]
    FACTS = [("EV motors spin over 10,000 rpm, so gears slow them for the wheels", WHITE),
             ("bike gears make the same trade: low gear for hills", AMBER),
             ("teeth set the ratio: 36 ÷ 12 = 3", CYAN)]

    def build(self):
        t = self.t

        def scene():
            tt = t.get_value(); g = VGroup(); a = stage(tt, 0.1, 0.5)
            g.add(fo(gear(CB, NB, RB, angle_b(tt), AMBER, 0.15), a))
            g.add(fo(gear(CS, NS, RS, angle_s(tt), CYAN, 0.25), a))
            g.add(fo(L("motor", 15, CYAN, BOLD).move_to([*(CS + np.array([0, -RS - 0.35])), 0]), a))
            # rope drum + load
            kl = stage(tt, 5.2, 0.5)
            if kl > 1e-3:
                ab = angle_b(tt)
                g.add(fo(VGroup(Circle(DRUM, stroke_color=WHITE, stroke_width=3).set_fill(BLACK, 1).move_to([*CB, 0]),
                                Line([*CB, 0], [*(CB + DRUM * np.array([np.cos(ab), np.sin(ab)])), 0], stroke_color=WHITE, stroke_width=3)), kl))
                rx = CB[0] - DRUM
                wy = -2.6 + lift(tt)
                g.add(fo(Line([rx, CB[1], 0], [rx, wy + 0.3, 0], stroke_color=WHITE, stroke_width=3), kl))
                g.add(fo(VGroup(Rectangle(width=0.9, height=0.6, stroke_color=WHITE, stroke_width=3).set_fill(PINK, 0.6),
                                L("load", 15, WHITE, BOLD)).move_to([rx, wy, 0]), kl))
            # torque curls
            kt = stage(tt, 5.6, 0.6)
            if kt > 1e-3:
                g.add(curl(CS, RS + 0.38, 0.45, CYAN, kt, 1))
                g.add(curl(CB, RB + 0.3, 1.0, AMBER, kt, -1))
            # readouts
            rows = [("small gear", CYAN, f"{3000:,} rpm", "torque 1×"), ("big gear", AMBER, f"{1000:,} rpm", "torque 3×")]
            col = VGroup()
            for name, c, rpm, tq in rows:
                col.add(VGroup(L(name, 16, c, BOLD), L(rpm, 20, WHITE, BOLD), fo(L(tq, 18, c, BOLD), kt)).arrange(DOWN, buff=0.06))
            col.arrange(DOWN, buff=0.4).move_to([3.1, 0.75, 0])
            g.add(fo(col, a))
            kp = stage(tt, 11.4, 0.6)
            g.add(fo(VGroup(L("power", 16, GREEN, BOLD), L("3000 × 1", 18, CYAN), L("= 1000 × 3", 18, AMBER)).arrange(DOWN, buff=0.06).move_to([3.1, -1.45, 0]), kp))
            g.add(fo(L("12 teeth", 14, CYAN).move_to([*(CS + np.array([0, -RS - 0.62])), 0]), a))
            g.add(fo(L("36 teeth", 14, AMBER).move_to([*(CB + np.array([0, RB + 0.32])), 0]), a))
            return g
        self.add(fast_redraw(scene))
