import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template2 import *

BX0, BX1, BY0, BY1 = -3.3, 3.3, -2.35, 2.55
rng = np.random.default_rng(11)
# the grain's path: a smoothed random walk that stays inside the box
DT = 0.01; TT = np.arange(0, 26.5, DT)
steps = rng.normal(0, 1, (len(TT), 2))
k = np.exp(-np.linspace(-3, 3, 41) ** 2); k /= k.sum()
steps = np.c_[np.convolve(steps[:, 0], k, 'same'), np.convolve(steps[:, 1], k, 'same')]
path = np.cumsum(steps, 0) * 0.055
path -= path.mean(0)
path = 1.9 * np.tanh(path / 1.9) * [1.2, 0.85] + [0, 0.1]
NM = 520
MP0 = np.c_[rng.uniform(BX0, BX1, NM), rng.uniform(BY0, BY1, NM)]
MV = rng.normal(0, 1.1, (NM, 2))
HIT = rng.uniform(0, 2 * np.pi, (400, 3))
CY_RGBA = rgba(CYAN)


def grain(t):
    return path[min(int(t / DT), len(path) - 1)]


class P147BrownianMotion(WonderLoop2):
    SUBJECT = "Chemistry"
    TOPIC = "Brownian Motion"
    HOOK = ("Brownian motion: in 1827 Robert Brown saw tiny grains in water jiggling nonstop and couldn't say why. "
            "Einstein explained it in 1905: invisible water molecules keep slamming into them from every side. "
            "It was some of the first hard proof that atoms are real.")
    CAPS = [("a tiny grain in water jiggles nonstop. Why?", WHITE, 0.3, 4.4),
            ("zoom in: water molecules hit it from every side", CYAN, 4.5, 9.4),
            ("uneven hits push it around: a 'random walk'", GREEN, 9.5, 99)]
    FACTS = [("Einstein's maths for this let scientists count atoms", AMBER),
             ("warmer water: faster molecules, more jiggling", PINK),
             ("smoke in still air jiggles the same way", WHITE)]

    def build(self):
        t = self.t
        self.reveal(RoundedRectangle(corner_radius=0.2, width=BX1 - BX0 + 0.2, height=BY1 - BY0 + 0.2, stroke_color=WHITE,
                                     stroke_width=2.5, stroke_opacity=0.5).move_to([(BX0 + BX1) / 2, (BY0 + BY1) / 2, 0]), 0.1)

        def scene():
            tt = t.get_value(); g = Group()
            km = stage(tt, 4.7, 1.0)
            if km > 1e-3:
                p = MP0 + MV * tt
                p[:, 0] = BX0 + np.mod(p[:, 0] - BX0, BX1 - BX0); p[:, 1] = BY0 + np.mod(p[:, 1] - BY0, BY1 - BY0)
                col = np.tile(CY_RGBA, (NM, 1)); col[:, 3] = int(220 * km)
                g.add(raster(p, col, (BX0, BX1), (BY0, BY1), dot=5))
            kt = stage(tt, 9.6, 0.6)
            if kt > 1e-3 and tt > 9.6:
                i0, i1 = int(9.6 / DT), int(tt / DT)
                pts = path[i0:i1 + 1:3]
                if len(pts) > 2:
                    g.add(VMobject(stroke_color=GREEN, stroke_width=3.5, stroke_opacity=0.9 * kt).set_points_as_corners([[*q, 0] for q in pts]))
            c = grain(tt)
            kh = stage(tt, 5.4, 0.6)
            if kh > 1e-3:          # a few hits, from random directions, every 0.15 s
                j = int(tt / 0.15) % 400
                for a in HIT[j]:
                    d = np.array([np.cos(a), np.sin(a)])
                    g.add(Arrow([*(c + d * 1.0), 0], [*(c + d * 0.36), 0], buff=0, stroke_width=4, color=WHITE,
                                max_tip_length_to_length_ratio=0.3).set_opacity(0.85 * kh))
            g.add(Circle(0.34, stroke_color=WHITE, stroke_width=2).set_fill(AMBER, stage(tt, 0.2, 0.6)).move_to([*c, 0]))
            return g
        self.add(fast_redraw(scene))
        lab = VGroup(VGroup(Circle(0.13, stroke_width=0).set_fill(AMBER, 1), L("grain (pollen)", 17)).arrange(RIGHT, buff=0.12),
                     VGroup(Circle(0.05, stroke_width=0).set_fill(CYAN, 1), L("water molecules", 17)).arrange(RIGHT, buff=0.12),
                     VGroup(Line(ORIGIN, RIGHT * 0.35, stroke_color=GREEN, stroke_width=4), L("its path", 17)).arrange(RIGHT, buff=0.12)
                     ).arrange(RIGHT, buff=0.5).move_to([0, -2.85, 0])
        self.reveal(lab[0], 0.6); self.reveal(lab[1], 5.0); self.reveal(lab[2], 10.0)
