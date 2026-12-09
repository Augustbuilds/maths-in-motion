import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template2 import *
from space import streaks

CC = np.array([-0.55, -0.45])
K = 1.35             # capsule centre
_ts = np.linspace(0, 30, 3001)


def speed(t):
    """km/s: orbital speed, braked by the air from ~3 s, down to ~0.25 km/s by 13 s."""
    return 0.07 + 7.73 * (1 - smooth01((t - 3.0) / 9.5))


def heat(t):
    """0..1 heating (peaks mid-way through the braking)."""
    return np.exp(-((t - 7.2) / 2.3) ** 2) * stage(t, 1.5, 1.0)


_dist = np.cumsum(np.array([0.4 + 0.5 * speed(x) for x in _ts])) * (_ts[1] - _ts[0])


def capsule(c, op):
    x, y = c
    body = Polygon([x - 0.85, y - 0.2, 0], [x + 0.85, y - 0.2, 0], [x + 0.35, y + 1.05, 0], [x - 0.35, y + 1.05, 0], stroke_color=WHITE, stroke_width=3).set_fill(BLACK, 1)
    win = Square(0.22, stroke_color=CYAN, stroke_width=2).move_to([x, y + 0.45, 0])
    shield = ArcBetweenPoints([x - 0.9, y - 0.2, 0], [x + 0.9, y - 0.2, 0], angle=0.7, stroke_color=AMBER, stroke_width=10)
    return fo(VGroup(body, win, shield), op)


class P177Reentry(WonderLoop2):
    SUBJECT = "Physics"
    TOPIC = "Re-entry & Heat Shields"
    HOOK = ("Coming back from orbit, a spacecraft hits the air at about 27,000 km/h. The air in front can't get out of the "
            "way: it is squashed into a shock wave and heats to over 1,500 °C, glowing as plasma. A blunt heat shield "
            "keeps that fire off the ship while the air brakes it to a gentle parachute descent.")
    CAPS = [("back from orbit at about 27,000 km/h", WHITE, 0.3, 4.4),
            ("the air ahead is squashed and heats past 1,500 °C", PINK, 4.5, 10.4),
            ("the heat shield takes it: air brakes, parachutes open", GREEN, 10.5, 99)]
    FACTS = [("blunt shapes push the shock wave away from the ship", WHITE),
             ("many heat shields slowly char and flake away on purpose", AMBER),
             ("the glowing plasma briefly blocks radio contact", CYAN)]

    def build(self):
        t = self.t

        def scene():
            tt = t.get_value(); g = VGroup(); a = stage(tt, 0.1, 0.5)
            v = speed(tt); q = heat(tt)
            g.add(streaks(-float(np.interp(tt, _ts, _dist)), 0.4 + 0.25 * v, n=26, op=0.3 * a))
            # plasma wake above the capsule
            ship = VGroup()
            for k in range(26):
                ph = (tt * 2.2 + k / 26) % 1.0
                yy = CC[1] + 0.95 + ph * 1.1
                w = 1.4 - 0.9 * ph
                ship.add(Ellipse(width=w, height=0.16, stroke_width=0).set_fill(PINK, 0.3 * q * (1 - ph)).move_to([CC[0] + 0.05 * np.sin(9 * tt + k), yy, 0]))
            # bow shock: a glowing curve standing off the heat shield
            for j, (col, w, op) in enumerate(((PINK, 1.0, 0.35), (AMBER, 0.6, 0.6), (WHITE, 0.3, 0.8))):
                pts = [[CC[0] + x, CC[1] - 0.55 - 0.08 * j + 0.45 * x * x / 1.4, 0] for x in np.linspace(-1.55 + 0.25 * j, 1.55 - 0.25 * j, 40)]
                ship.add(VMobject(stroke_color=col, stroke_width=26 * w * (0.4 + q)).set_points_smoothly(pts).set_stroke(opacity=op * min(1, q * 1.4) * a))
            ship.add(capsule(CC, a))
            # glowing shield
            if q > 0.02:
                ship.add(ArcBetweenPoints([CC[0] - 0.9, CC[1] - 0.2, 0], [CC[0] + 0.9, CC[1] - 0.2, 0], angle=0.7, stroke_color=WHITE, stroke_width=10).set_stroke(opacity=0.8 * q))
            # parachutes at the end
            kp = stage(tt, 12.6, 1.0)
            if kp > 1e-3:
                for s in (-1, 1):
                    top = np.array([CC[0] + s * 0.62, CC[1] + 1.4])
                    ship.add(fo(VGroup(Arc(radius=0.52, start_angle=0, angle=PI, stroke_color=WHITE, stroke_width=3).set_fill(AMBER, 0.75).move_arc_center_to([*top, 0]).scale(kp, about_point=[*top, 0]),
                                    Line([CC[0] + s * 0.12, CC[1] + 1.05, 0], [top[0] - 0.5 * kp, top[1], 0], stroke_color=WHITE, stroke_width=1.5),
                                    Line([CC[0] + s * 0.12, CC[1] + 1.05, 0], [top[0] + 0.5 * kp, top[1], 0], stroke_color=WHITE, stroke_width=1.5)), kp))
            g.add(ship.scale(K, about_point=[*CC, 0]))
            # readouts
            kr = stage(tt, 0.6, 0.5)
            temp = 20 + 1630 * q
            g.add(fo(VGroup(VGroup(L("speed", 18, WHITE), L(f"{v * 3600:,.0f} km/h", 22, GREEN, BOLD)).arrange(DOWN, buff=0.08),
                            VGroup(L("shock layer", 18, WHITE), L(f"{temp:,.0f} °C", 22, PINK if q > 0.3 else AMBER, BOLD)).arrange(DOWN, buff=0.08))
                     .arrange(DOWN, buff=0.4).move_to([2.75, 0.0, 0]), kr))
            kl = stage(tt, 5.0, 0.5) * (1 - stage(tt, 11.5, 0.5))
            g.add(fo(L("shock wave", 18, AMBER, BOLD).move_to([CC[0] - 1.9, CC[1] - 1.25, 0]), kl))
            g.add(fo(L("heat shield", 18, AMBER, BOLD).move_to([CC[0], CC[1] - 1.95, 0]), stage(tt, 1.0, 0.5)))
            return g
        self.add(fast_redraw(scene))
