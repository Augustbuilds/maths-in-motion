import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template2 import *
from space import rocket, streaks, rot2

C = np.array([0.0, 0.55]); H, W = 3.3, 0.7
A, DAMP = 3.0, 0.6
DEG = np.pi / 180
GUSTS = [10.6, 14.2, 17.8, 21.4, 25.0]
DT = 1 / 240
TS = np.arange(0, 26.5, DT)


def gust(t):
    return sum(0.9 * np.exp(-((t - g) / 0.18) ** 2) * (1 if i % 2 == 0 else -1) for i, g in enumerate(GUSTS))


def manual(t):
    """phase 2: the engine is swung by hand to show the turn, then straightened."""
    if 5.2 <= t < 6.0:
        return 6 * DEG
    if 6.6 <= t < 7.4:
        return -6 * DEG
    return 0.0


TH = np.zeros(len(TS)); DL = np.zeros(len(TS)); w = 0.0; th = 0.0
for i, t in enumerate(TS):
    if t < 9.7:
        d = manual(t)
    else:
        d = float(np.clip(1.6 * th + 0.9 * w, -10 * DEG, 10 * DEG))     # autopilot: steer the engine to stand back up
    w += (-A * np.sin(d) - DAMP * w + gust(t)) * DT
    th += w * DT
    if 7.4 <= t < 9.7:                                                   # hold the turn steady for the explanation
        w *= 0.96
    TH[i], DL[i] = th, d
_dist = np.cumsum(np.full(len(TS), 0.9)) * DT


def at(arr, t):
    return float(np.interp(t, TS, arr))


class P171ThrustVectoring(WonderLoop2):
    SUBJECT = "Engineering"
    TOPIC = "Thrust Vectoring"
    HOOK = ("Thrust vectoring is how a rocket steers without wings: the whole engine swivels a few degrees on a gimbal. "
            "Aimed straight, the push goes through the centre of mass. Tilted, it pushes the tail sideways and the rocket "
            "turns. A computer does this many times a second, balancing the rocket like a broom on your hand.")
    CAPS = [("thrust through the centre of mass: it flies straight", WHITE, 0.3, 5.0),
            ("swivel the engine: the tail is pushed, the rocket turns", AMBER, 5.1, 9.6),
            ("a computer gimbals it constantly to stay upright", GREEN, 9.7, 99)]
    FACTS = [("engine gimbals usually swing only 5 to 15 degrees", WHITE),
             ("the autopilot corrects many times every second", CYAN),
             ("it's like balancing a broomstick on your hand", AMBER)]

    def build(self):
        t = self.t

        def scene():
            tt = t.get_value(); g = VGroup(); a = stage(tt, 0.1, 0.5)
            th, d = at(TH, tt), at(DL, tt)
            g.add(streaks(float(np.interp(tt, TS, _dist)), 1.0, n=18, op=0.3 * a))
            g.add(rocket(C, h=H, w=W, ang=th, fuel=0.7, flame=a, t=tt, op=a, gimbal=d, fuel_col=AMBER))
            # centre of mass
            g.add(fo(VGroup(Circle(0.11, stroke_color=BLACK, stroke_width=2).set_fill(WHITE, 1).move_to([*C, 0]),
                            Line([C[0] - 0.11, C[1], 0], [C[0] + 0.11, C[1], 0], stroke_color=BLACK, stroke_width=2)), a))
            g.add(fo(L("centre of mass", 17, WHITE).move_to([C[0] - 1.45, C[1] + 0.45, 0]), stage(tt, 0.8, 0.5) * (1 - stage(tt, 9.4, 0.4))))
            # thrust arrow, along the engine axis, pushing up into the rocket
            E = C + rot2(np.array([0, -H / 2]), th)
            dirn = rot2(np.array([0, 1.0]), th + d)
            kt = stage(tt, 1.0, 0.5)
            start = E - dirn * 1.35
            g.add(Arrow([*start, 0], [*(E - dirn * 0.25), 0], buff=0, stroke_width=8, color=CYAN, max_tip_length_to_length_ratio=0.2).set_opacity(kt))
            g.add(fo(L("thrust", 18, CYAN, BOLD).move_to([*(start + np.array([-0.55, 0.25])), 0]), kt))
            # sideways component on the tail
            side = np.sin(d)
            if abs(side) > 0.01:
                n = rot2(np.array([1.0, 0]), th)
                g.add(Arrow([*(E + np.array([0, 0.15])), 0], [*(E + np.array([0, 0.15]) - n * side * 9.0), 0], buff=0, stroke_width=7, color=GREEN,
                            max_tip_length_to_length_ratio=0.35))
            # readouts
            kr = stage(tt, 5.0, 0.5)
            g.add(fo(VGroup(L("engine", 19, WHITE), L(f"{d / DEG:+.0f}°", 22, GREEN, BOLD), L("· tilt", 19, WHITE), L(f"{th / DEG:+.0f}°", 22, AMBER, BOLD))
                     .arrange(RIGHT, buff=0.15).move_to([2.2, 2.35, 0]), kr))
            # wind gusts
            for i, gt in enumerate(GUSTS):
                u = tt - (gt - 0.5)
                if 0 <= u <= 1.0:
                    s = 1 if i % 2 == 0 else -1
                    y = C[1] + 1.2
                    x0 = -s * (3.6 - 1.8 * u)
                    g.add(Arrow([x0, y, 0], [x0 + s * 0.9, y, 0], buff=0, stroke_width=6, color=PINK, max_tip_length_to_length_ratio=0.3).set_opacity(np.sin(np.pi * u)))
                    g.add(fo(L("gust", 18, PINK, BOLD).move_to([x0 + s * 0.45, y + 0.3, 0]), np.sin(np.pi * u)))
            return g
        self.add(fast_redraw(scene))
