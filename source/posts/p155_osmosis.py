import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template2 import *

XL, XR, BOT, TOP = -3.1, 3.1, -2.05, 2.35
L0, LL, LR = 0.35, -0.35, 1.05          # start level, end levels (left, right)
T0, T1 = 3.6, 11.6                       # flow window
rng = np.random.default_rng(3)
NW, NS, NMOVE = 64, 12, 18
WL = np.c_[rng.uniform(XL + 0.15, -0.2, NW), rng.uniform(0.04, 0.96, NW)]     # (x, fraction of depth)
WR = np.c_[rng.uniform(0.2, XR - 0.15, NW - NMOVE), rng.uniform(0.04, 0.96, NW - NMOVE)]
SG = np.c_[rng.uniform(0.35, XR - 0.3, NS), rng.uniform(0.1, 0.9, NS)]
MOVE_T = np.sort(rng.uniform(T0, T1 - 1.2, NMOVE)); MOVE_DST = np.c_[rng.uniform(0.3, XR - 0.2, NMOVE), rng.uniform(0.1, 0.9, NMOVE)]
PH = rng.uniform(0, 2 * np.pi, (200, 2))


def levels(t):
    m = smooth01((t - T0) / (T1 - T0))
    return L0 + (LL - L0) * m, L0 + (LR - L0) * m


def jig(i, t, a=0.07):
    return a * np.array([np.sin(2.3 * t + PH[i, 0]), np.cos(1.9 * t + PH[i, 1])])


class P155Osmosis(WonderLoop2):
    SUBJECT = "Biology"
    TOPIC = "Osmosis"
    HOOK = ("Osmosis is water moving through a membrane towards the side with more dissolved stuff. Water slips through "
            "the tiny pores, sugar can't, so the sugary side swells. It's how roots drink and why salt shrivels a cucumber.")
    CAPS = [("a membrane with tiny pores: water fits, sugar doesn't", WHITE, 0.3, 3.5),
            ("water moves towards the sugary side", CYAN, 3.6, 9.4),
            ("the sugary side rises: that push is osmotic pressure", GREEN, 9.5, 99)]
    FACTS = [("plant roots drink water by osmosis", GREEN),
             ("salt on a cucumber pulls the water out of its cells", WHITE),
             ("put a red blood cell in pure water and it swells", PINK)]

    def build(self):
        t = self.t
        box = VMobject(stroke_color=WHITE, stroke_width=4, stroke_opacity=0.8).set_points_as_corners(
            [[XL, TOP, 0], [XL, BOT, 0], [XR, BOT, 0], [XR, TOP, 0]])
        self.reveal(box, 0.1)
        mem = VGroup(*[Line([0, y, 0], [0, y + 0.16, 0], stroke_color=WHITE, stroke_width=5) for y in np.arange(BOT, TOP - 0.1, 0.26)])
        self.reveal(mem, 0.3)
        self.reveal(L("membrane", 17, WHITE).move_to([0, TOP + 0.22, 0]), 0.5)

        def scene():
            tt = t.get_value(); a = stage(tt, 0.2, 0.8); g = VGroup()
            hl, hr = levels(tt)
            for x0, x1, h in ((XL, 0, hl), (0, XR, hr)):
                g.add(Rectangle(width=x1 - x0 - 0.08, height=h - BOT, stroke_width=0).set_fill(CYAN, 0.18 * a)
                      .move_to([(x0 + x1) / 2, (h + BOT) / 2, 0]))
                g.add(Line([x0 + 0.04, h, 0], [x1 - 0.04, h, 0], stroke_color=CYAN, stroke_width=3, stroke_opacity=0.9 * a))
            dots = []
            for i, (x, f) in enumerate(WL):
                y = BOT + 0.1 + f * (hl - BOT - 0.2)
                if i < NMOVE:      # these ones cross the membrane
                    m = smooth01((tt - MOVE_T[i]) / 1.2)
                    if m > 0:
                        dx, df = MOVE_DST[i]; yd = BOT + 0.1 + df * (hr - BOT - 0.2)
                        pore = np.array([0, BOT + 0.21 + 0.26 * int((y - BOT) / 0.26)])
                        p0, p2 = np.array([x, y]), np.array([dx, yd])
                        p = p0 + (pore - p0) * smooth01(m * 2) if m < 0.5 else pore + (p2 - pore) * smooth01(m * 2 - 1)
                        dots.append((p + jig(i, tt) * (m > 0.99), CYAN, 0.065)); continue
                dots.append((np.array([x, y]) + jig(i, tt), CYAN, 0.065))
            for i, (x, f) in enumerate(WR):
                dots.append((np.array([x, BOT + 0.1 + f * (hr - BOT - 0.2)]) + jig(i + 70, tt), CYAN, 0.065))
            for i, (x, f) in enumerate(SG):
                p = np.array([x, BOT + 0.15 + f * (hr - BOT - 0.3)]) + jig(i + 150, tt, 0.05)
                dots.append((p, AMBER, 0.13))
            for p, c, r in dots:
                g.add(Circle(r, stroke_width=0).set_fill(c, a).move_to([*p, 0]))
            # flow arrow, then the height difference
            ka = stage(tt, 4.2, 0.6) * (1 - stage(tt, 10.6, 0.5))
            if ka > 1e-3:
                g.add(Arrow([-1.0, 1.5, 0], [1.0, 1.5, 0], buff=0, stroke_width=8, color=CYAN,
                            max_tip_length_to_length_ratio=0.2).set_opacity(ka))
            kd = stage(tt, 10.4, 0.6)
            if kd > 1e-3:
                xg = -0.3     # in the empty air above the left side, next to the membrane
                g.add(DoubleArrow([xg, hl, 0], [xg, hr, 0], buff=0, stroke_width=5, color=GREEN, tip_length=0.18).set_opacity(kd))
                g.add(Line([xg - 0.15, hr, 0], [-0.04, hr, 0], stroke_color=GREEN, stroke_width=3, stroke_opacity=kd))
                g.add(fo(L("osmotic", 20, GREEN, BOLD).move_to([-1.55, (hl + hr) / 2 + 0.19, 0]), kd))
                g.add(fo(L("pressure", 20, GREEN, BOLD).move_to([-1.55, (hl + hr) / 2 - 0.19, 0]), kd))
            return g
        self.add(fast_redraw(scene))
        self.reveal(L("pure water", 20, CYAN, MEDIUM).move_to([-1.55, TOP - 0.25, 0]), 0.6)
        self.reveal(L("sugar water", 20, AMBER, MEDIUM).move_to([1.55, TOP - 0.25, 0]), 0.6)
        leg = VGroup(VGroup(Circle(0.065, stroke_width=0).set_fill(CYAN, 1), L("water", 17)).arrange(RIGHT, buff=0.12),
                     VGroup(Circle(0.13, stroke_width=0).set_fill(AMBER, 1), L("sugar (too big for the pores)", 17)).arrange(RIGHT, buff=0.12)
                     ).arrange(RIGHT, buff=0.6).move_to([0, -2.6, 0])
        self.reveal(leg, 0.8)
