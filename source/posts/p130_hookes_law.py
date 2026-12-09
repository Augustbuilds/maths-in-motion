import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template2 import *

SX, TOPY = -2.0, 2.45            # spring hangs from the ceiling here
L0, DX = 1.2, 0.62               # natural length, stretch per weight
BLK_H, BLK_W = 0.36, 0.9
T_ADD = [2.0, 5.0, 7.6]
G_O = np.array([-0.35, -2.3])     # graph origin
GX, GY = 1.0, 0.82              # graph units: per weight-stretch / per weight


def n_and_ext(t):
    """number of weights hanging and current stretch (with a damped bounce after each is added)."""
    n = sum(1 for s in T_ADD if t >= s)
    ext = n * DX
    if n:
        u = t - T_ADD[n - 1]
        ext -= DX * np.exp(-2.6 * u) * np.cos(7.0 * u)
    if t > 12.6:                                   # pull it down and let it bob, from 12.6 on
        ext += 0.32 * np.sin(2.4 * (t - 12.6)) * stage(t, 12.6, 0.6)
    return n, max(ext, 0.0)


def spring(top, bottom, coils=11, w=0.32):
    pts = [[SX, top, 0], [SX, top - 0.15, 0]]
    y0, y1 = top - 0.15, bottom + 0.15
    for i in range(1, 2 * coils):
        pts.append([SX + (w if i % 2 else -w), y0 + (y1 - y0) * i / (2 * coils), 0])
    pts += [[SX, y1, 0], [SX, bottom, 0]]
    return VMobject(stroke_color=CYAN, stroke_width=4).set_points_as_corners(pts)


class P130HookesLaw(WonderLoop2):
    SUBJECT = "Physics"
    TOPIC = "Hooke's Law"
    HOOK = ("Hooke's law: hang one weight on a spring and it stretches a little; hang two and it stretches twice as "
            "far; three, three times. Stretch is proportional to force, F = kx, a straight line on a graph, until "
            "you pull so hard the spring never springs back.")
    CAPS = [("hang a weight on a spring: it stretches", WHITE, 0.3, 4.9),
            ("2 weights: twice the stretch. 3 weights: 3 times", CYAN, 5.0, 10.2),
            ("force ∝ stretch: a straight line, F = kx", GREEN, 10.3, 99)]
    FACTS = [("Robert Hooke first published it in 1676, as a coded anagram", WHITE),
             ("bathroom scales and bungee cords both rely on it", AMBER),
             ("stretch too far and the spring never springs back", PINK)]

    def build(self):
        t = self.t
        self.reveal(VGroup(Line([SX - 0.8, TOPY, 0], [SX + 0.8, TOPY, 0], stroke_color=WHITE, stroke_width=6),
                           *[Line([SX - 0.7 + 0.2 * i, TOPY, 0], [SX - 0.55 + 0.2 * i, TOPY + 0.15, 0], stroke_color=WHITE, stroke_width=2)
                             for i in range(8)]), 0.2)
        # graph axes
        self.reveal(VGroup(Arrow([*G_O, 0], [G_O[0] + 3.95, G_O[1], 0], buff=0, stroke_width=4, color=WHITE, max_tip_length_to_length_ratio=0.06),
                           Arrow([*G_O, 0], [G_O[0], G_O[1] + 3.25, 0], buff=0, stroke_width=4, color=WHITE, max_tip_length_to_length_ratio=0.07),
                           L("stretch", 19, CYAN).move_to([G_O[0] + 3.3, G_O[1] - 0.32, 0]),
                           L("weight", 19, AMBER).rotate(PI / 2).move_to([G_O[0] - 0.3, G_O[1] + 2.5, 0])), 0.8)

        def scene():
            tt = t.get_value(); g = VGroup(); a = stage(tt, 0.2, 0.6)
            n, ext = n_and_ext(tt)
            bot = TOPY - L0 - ext
            g.add(fo(spring(TOPY, bot), a))
            # hook + stacked weights
            g.add(fo(Dot([SX, bot, 0], radius=0.06, color=WHITE), a))
            for i in range(3):
                if tt < T_ADD[i] - 0.6:
                    continue
                y_hang = bot - BLK_H / 2 - i * (BLK_H + 0.04)
                if tt < T_ADD[i]:                      # lowered in from the side
                    m = smooth01((tt - (T_ADD[i] - 0.6)) / 0.6)
                    x = SX + 1.4 * (1 - m); y = y_hang + 0.5 * (1 - m)
                else:
                    x, y = SX, y_hang
                g.add(VGroup(Rectangle(width=BLK_W, height=BLK_H, stroke_width=0).set_fill(AMBER, 0.95).move_to([x, y, 0]),
                             L("1 kg", 17, BLACK, BOLD).move_to([x, y, 0])))
            # ruler: natural length mark + current stretch bracket
            nat = TOPY - L0
            g.add(fo(DashedLine([SX - 0.75, nat, 0], [SX + 0.75, nat, 0], dash_length=0.08, stroke_color=WHITE, stroke_width=2, stroke_opacity=0.6), a))
            if ext > 0.05:
                xb = SX + 0.62
                g.add(Line([xb, nat, 0], [xb, bot, 0], stroke_color=CYAN, stroke_width=5))
                g.add(Line([xb - 0.08, bot, 0], [xb + 0.08, bot, 0], stroke_color=CYAN, stroke_width=5))
            # graph points + line
            for i in range(3):
                kp = stage(tt, T_ADD[i] + 1.2, 0.4)
                if kp > 1e-3:
                    p = G_O + np.array([(i + 1) * GX, (i + 1) * GY])
                    g.add(Dot([*p, 0], radius=0.1, color=GREEN).set_opacity(kp))
                    g.add(DashedLine([p[0], G_O[1], 0], [*p, 0], dash_length=0.06, stroke_color=WHITE, stroke_width=1.5, stroke_opacity=0.5 * kp))
            kl = stage(tt, 10.4, 1.0)
            if kl > 1e-3:
                end = G_O + np.array([3.6 * GX, 3.6 * GY])
                g.add(Line([*G_O, 0], [*(G_O + (end - G_O) * kl), 0], stroke_color=GREEN, stroke_width=4))
                g.add(fo(M(r"F = k\,x", 40, GREEN).move_to([G_O[0] + 1.2, G_O[1] + 2.9, 0]), kl))
            if tt > 12.6:                               # moving dot tracks the bobbing spring
                kd = stage(tt, 12.6, 0.6); e = ext / DX
                p = G_O + np.array([e * GX, e * GY])
                g.add(Dot([*p, 0], radius=0.13, color=PINK).set_opacity(kd))
            return g
        self.add(fast_redraw(scene))
