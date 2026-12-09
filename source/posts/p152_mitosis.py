import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template2 import *

CY = 0.15
COLS = [CYAN, AMBER, PINK, GREEN]
rng = np.random.default_rng(5)
P0 = np.array([[-0.55, 0.45], [0.5, 0.55], [-0.35, -0.5], [0.55, -0.35]]) + [0, CY]
TH0 = rng.uniform(0, np.pi, 4)
YS = np.array([1.2, 0.4, -0.4, -1.2]) + CY
LEN, OFF = 0.52, 0.075
PH = rng.uniform(0, 2 * np.pi, (4, 3))
PHASES = [("copy", 0.3), ("line up", 6.0), ("pull apart", 8.5), ("split", 11.0)]


def rod(p, u, col, a):
    return Line([*(p - u * LEN / 2), 0], [*(p + u * LEN / 2), 0], stroke_color=col, stroke_width=15,
                stroke_opacity=a).set_cap_style(CapStyleType.ROUND)


def cell_outline(d, r, a):
    g = VGroup()
    if d >= r - 1e-3:
        for s in (-1, 1):
            g.add(Circle(r, stroke_color=WHITE, stroke_width=4, stroke_opacity=0.8 * a).move_to([s * d, CY, 0]))
        return g
    phi = np.arctan2(np.sqrt(r * r - d * d), -d)
    g.add(Arc(radius=r, start_angle=-phi, angle=2 * phi, arc_center=[d, CY, 0], stroke_color=WHITE, stroke_width=4, stroke_opacity=0.8 * a))
    g.add(Arc(radius=r, start_angle=np.pi - phi, angle=2 * phi, arc_center=[-d, CY, 0], stroke_color=WHITE, stroke_width=4, stroke_opacity=0.8 * a))
    return g


class P152Mitosis(WonderLoop2):
    SUBJECT = "Biology"
    TOPIC = "Mitosis"
    HOOK = ("Mitosis is how one cell becomes two identical cells. It copies every chromosome, lines the copies up in the "
            "middle, pulls them to opposite ends, then splits down the middle. Your body does this millions of times a second.")
    CAPS = [("first, the cell copies every chromosome", WHITE, 0.3, 5.9),
            ("the copies line up in the middle", AMBER, 6.0, 8.4),
            ("fibres pull each copy to opposite ends", CYAN, 8.5, 10.9),
            ("the cell splits: two identical cells", GREEN, 11.0, 99)]
    FACTS = [("your body makes millions of new cells every second", WHITE),
             ("skin and gut cells divide most often", AMBER),
             ("cancer is cell division that won't stop", PINK)]

    def build(self):
        t = self.t

        def scene():
            tt = t.get_value(); g = VGroup(); a = stage(tt, 0.1, 0.7)
            sp = smooth01((tt - 11.0) / 2.5)
            d, r = 1.75 * sp, 2.1 - 0.6 * sp
            g.add(cell_outline(d, r, a))
            # nucleus envelope: fades as the copies line up, reforms in both new cells
            ke = a * (1 - stage(tt, 5.6, 0.6))
            if ke > 1e-3:
                g.add(DashedVMobject(Circle(1.3).move_to([0, CY, 0]), num_dashes=40).set_stroke(WHITE, 2, 0.45 * ke))
            kn = stage(tt, 13.2, 0.8)
            if kn > 1e-3:
                for s in (-1, 1):
                    g.add(DashedVMobject(Circle(0.85).move_to([s * 1.75, CY, 0]), num_dashes=30).set_stroke(WHITE, 2, 0.45 * kn))
            c = stage(tt, 3.4, 1.6)                      # copying
            m = smooth01((tt - 6.0) / 2.3)               # line up
            s = smooth01((tt - 8.6) / 2.2)               # pull apart
            q = smooth01((tt - 11.0) / 2.5)              # into the new cells
            poles = np.array([[-1.85, CY], [1.85, CY]])
            kspin = stage(tt, 6.2, 0.6) * (1 - stage(tt, 11.6, 0.6))
            if kspin > 1e-3:
                for pl in poles:
                    for ang in np.linspace(0, 2 * np.pi, 9)[:-1]:
                        dd = np.array([np.cos(ang), np.sin(ang)])
                        g.add(Line([*(pl + dd * 0.08), 0], [*(pl + dd * 0.26), 0], stroke_color=WHITE, stroke_width=2.5, stroke_opacity=0.8 * kspin))
            for i in range(4):
                jig = 0.05 * np.array([np.sin(1.3 * tt + PH[i, 0]), np.cos(1.1 * tt + PH[i, 1])])
                th = TH0[i] + 0.25 * np.sin(0.7 * tt + PH[i, 2])
                p = P0[i] * (1 - m) + np.array([0, YS[i]]) * m + jig * (1 - m)
                th = th * (1 - m) + (np.pi / 2) * m
                perp = np.array([np.sin(th), -np.cos(th)])
                th = th - (np.pi / 2) * s * m        # copies turn to point at their pole while pulled
                u = np.array([np.cos(th), np.sin(th)])
                pa = p - perp * OFF * c; pb = p + perp * OFF * c
                # pull apart, then settle into the new cells
                ya = YS[i] * (1 - 0.25 * s - 0.2 * q)
                xa = -OFF - (1.25 - OFF) * s - 0.5 * q
                if s > 0:
                    pa = pa * (1 - s) + np.array([xa, ya]) * s if q == 0 else np.array([xa, ya])
                    pb = pb * (1 - s) + np.array([-xa, ya]) * s if q == 0 else np.array([-xa, ya])
                    pa = pa + jig * q; pb = pb + jig[::-1] * q
                if kspin > 1e-3:
                    for pole, end in ((poles[0], pa), (poles[1], pb)):
                        g.add(Line([*pole, 0], [*end, 0], stroke_color=WHITE, stroke_width=1.5, stroke_opacity=0.45 * kspin))
                g.add(rod(pa, u, COLS[i], a))
                if c > 1e-3:
                    g.add(rod(pb, u, COLS[i], a * c))
                if c > 0.5 and s < 0.05:
                    g.add(Dot([*p, 0], radius=0.07, color=WHITE).set_opacity(a * (1 - s * 20)))
            # phase strip
            row = VGroup()
            for k, (name, st) in enumerate(PHASES):
                nxt = PHASES[k + 1][1] if k < 3 else 999
                on = st <= tt < nxt
                row.add(L(f"{k + 1} · {name}", 19, GREEN if on else WHITE, BOLD if on else NORMAL).set_opacity(1 if on else 0.4))
            g.add(fo(row.arrange(RIGHT, buff=0.45).move_to([0, -2.8, 0]), a))
            return g
        self.add(fast_redraw(scene))
