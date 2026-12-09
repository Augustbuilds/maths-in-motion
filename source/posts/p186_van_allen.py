import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template2 import *

EC = np.array([0.2, -0.1]); RE = 0.8; VS = 1.0


def fieldline(Lv, side, lat_max=None):
    """dipole field line r = L cos^2(lat), in screen units, on the left (-1) or right (+1)."""
    lm = np.arccos(np.sqrt(1 / Lv)) if lat_max is None else lat_max
    lat = np.linspace(-lm, lm, 90)
    r = Lv * np.cos(lat) ** 2 * RE
    return np.c_[EC[0] + side * r * np.cos(lat), EC[1] + VS * r * np.sin(lat)]


def belt(L1, L2, side, lat_cut):
    a = fieldline(L1, side, lat_cut); b = fieldline(L2, side, lat_cut)[::-1]
    return np.vstack([a, b])


def bounce(Lv, side, lat_m, t, speed, ph):
    lat = lat_m * np.sin(speed * t + ph)
    r = Lv * np.cos(lat) ** 2 * RE
    p = np.array([EC[0] + side * r * np.cos(lat), EC[1] + VS * r * np.sin(lat)])
    # tiny gyration around the line
    n = np.array([np.cos(lat), np.sin(lat)]) * side
    return p + 0.06 * np.sin(25 * t + ph) * n


rng = np.random.default_rng(5)
PARTS = [(rng.uniform(1.6, 2.2), rng.choice([-1, 1]), rng.uniform(0.5, 0.8), rng.uniform(1.6, 2.4), rng.uniform(0, 6.28), PINK) for _ in range(8)] + \
        [(rng.uniform(3.1, 4.0), rng.choice([-1, 1]), rng.uniform(0.45, 0.7), rng.uniform(1.0, 1.6), rng.uniform(0, 6.28), CYAN) for _ in range(10)]


class P186VanAllen(WonderLoop2):
    SUBJECT = "Space"
    TOPIC = "Van Allen Belts"
    HOOK = ("The Van Allen belts are two doughnut-shaped zones around Earth where its magnetic field traps fast charged "
            "particles. They spiral along the field lines, bouncing from pole to pole every second or so. Spacecraft cross "
            "them quickly or shield their electronics, because the radiation inside is fierce.")
    CAPS = [("Earth's magnetic field loops from pole to pole", WHITE, 0.3, 4.7),
            ("it traps charged particles: they spiral and bounce", CYAN, 4.8, 9.6),
            ("two radiation belts: spacecraft cross them quickly", GREEN, 9.7, 99)]
    FACTS = [("discovered in 1958 by the first US satellite, Explorer 1", WHITE),
             ("the trapped particles also feed the auroras", GREEN),
             ("the field also deflects most of the solar wind", AMBER)]

    def build(self):
        t = self.t
        self.reveal(VGroup(Ellipse(width=2 * RE, height=2 * RE * VS, stroke_width=0).set_fill(CYAN, 0.55).move_to([*EC, 0]),
                           L("Earth", 17, BLACK, BOLD).move_to([*EC, 0])), 0.1)
        lines = VGroup()
        for Lv in (1.5, 2.2, 3.0, 3.8, 4.4):
            for s in (-1, 1):
                P = fieldline(Lv, s)
                P = P[(P[:, 1] < 2.5) & (P[:, 1] > -2.9) & (np.abs(P[:, 0]) < 3.95)]
                lines.add(VMobject(stroke_color=WHITE, stroke_width=1.8, stroke_opacity=0.45).set_points_smoothly([[*p, 0] for p in P]))
        self.reveal(lines, 0.6, 1.4)
        self.reveal(VGroup(L("N", 18, WHITE, BOLD).move_to([EC[0], EC[1] + RE * VS + 0.22, 0]), L("S", 18, WHITE, BOLD).move_to([EC[0], EC[1] - RE * VS - 0.22, 0])), 0.8)
        belts = VGroup()
        for s in (-1, 1):
            belts.add(Polygon(*[[*p, 0] for p in belt(1.45, 2.4, s, 0.62)], stroke_width=0).set_fill(PINK, 0.28))
            belts.add(Polygon(*[[*p, 0] for p in belt(2.9, 4.2, s, 0.55)], stroke_width=0).set_fill(CYAN, 0.2))
        self.reveal(belts, 9.8, 1.0)

        def scene():
            tt = t.get_value(); g = VGroup()
            kp = stage(tt, 5.0, 0.6)
            if kp > 1e-3:
                for Lv, s, lm, sp, ph, col in PARTS:
                    p = bounce(Lv, s, lm, tt, sp, ph)
                    trail = [bounce(Lv, s, lm, tt - d, sp, ph) for d in np.linspace(0, 0.5, 14)]
                    g.add(VMobject(stroke_color=col, stroke_width=2, stroke_opacity=0.5 * kp).set_points_smoothly([[*q, 0] for q in trail]))
                    g.add(Dot([*p, 0], radius=0.05, color=col).set_opacity(kp))
            kb = stage(tt, 10.2, 0.6)
            g.add(fo(L("inner belt", 18, PINK, BOLD).move_to([EC[0] + 1.45, EC[1] - 1.35, 0]), kb))
            g.add(fo(L("outer belt", 18, CYAN, BOLD).move_to([EC[0] + 2.85, EC[1] - 1.7, 0]), kb))
            # solar wind from the left, bending round
            kw = stage(tt, 0.5, 0.6)
            for j in range(9):
                y0 = -2.4 + 0.6 * j
                ph = (tt * 0.6 + j * 0.17) % 1.0
                x = -3.9 + ph * 1.4
                bend = np.sign(y0 - EC[1] + 1e-3) * max(0, ph - 0.55) * 1.6
                g.add(Arrow([x, y0 + bend * 0.3, 0], [x + 0.4, y0 + bend, 0], buff=0, stroke_width=3, color=AMBER,
                            max_tip_length_to_length_ratio=0.35).set_opacity(0.7 * kw * np.sin(np.pi * ph)))
            g.add(fo(L("solar wind", 17, AMBER, BOLD).move_to([-3.25, 2.25, 0]), kw * (1 - stage(tt, 9.6, 0.5))))
            return g
        self.add(fast_redraw(scene))
