import os, sys, itertools
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template2 import *

# diamond: the cubic unit cell (every atom bonded to 4 neighbours in 3-D)
fcc = [(0, 0, 0), (0, .5, .5), (.5, 0, .5), (.5, .5, 0)]
pts = set()
for b in fcc:
    for s in itertools.product((0, 1), repeat=3):
        p = tuple(np.round(np.array(b) + s, 3))
        if max(p) <= 1:
            pts.add(p)
pts |= {(.25, .25, .25), (.25, .75, .75), (.75, .25, .75), (.75, .75, .25)}
DA = np.array(sorted(pts)) - 0.5
dd = np.linalg.norm(DA[:, None] - DA[None], axis=2)
DB = [(i, j) for i, j in itertools.combinations(range(len(DA)), 2) if abs(dd[i, j] - np.sqrt(3) / 4) < 1e-3]
keep = sorted({i for b in DB for i in b})                      # drop the cube corners (their bonds lie outside the cell)
remap = {o: n for n, o in enumerate(keep)}
DA = DA[keep]; DB = [(remap[i], remap[j]) for i, j in DB]
DC, DS = np.array([-1.85, 0.5]), 2.2

# graphite: three flat honeycomb sheets
A0 = 0.42
hexpts = []
for i in range(-2, 3):
    for j in range(-1, 2):
        for s, off in ((0, 0.0), (1, A0)):
            x = np.sqrt(3) * A0 * (i + 0.5 * j); z = 1.5 * A0 * j + off
            if abs(x) <= 1.2 and abs(z) <= 0.75:
                hexpts.append((x, z))
HX = np.array(hexpts)
dh = np.linalg.norm(HX[:, None] - HX[None], axis=2)
HB = [(i, j) for i, j in itertools.combinations(range(len(HX)), 2) if abs(dh[i, j] - A0) < 0.02]
GC, LAYER_DY, SQ = np.array([1.95, 0.45]), 0.85, 0.38


def rot3(P, a, b):
    ca, sa, cb, sb = np.cos(a), np.sin(a), np.cos(b), np.sin(b)
    Ry = np.array([[ca, 0, sa], [0, 1, 0], [-sa, 0, ca]]); Rx = np.array([[1, 0, 0], [0, cb, -sb], [0, sb, cb]])
    return P @ (Rx @ Ry).T


class P150DiamondGraphite(WonderLoop2):
    SUBJECT = "Chemistry"
    TOPIC = "Diamond vs Graphite"
    HOOK = ("Diamond and pencil 'lead' are made of exactly the same thing: pure carbon. In diamond every atom is locked to "
            "four others in a rigid 3-D frame, so it's the hardest natural material. In graphite the atoms form flat sheets "
            "that slide apart, so it rubs off onto paper.")
    CAPS = [("diamond and pencil 'lead': both pure carbon", WHITE, 0.3, 4.7),
            ("diamond: each atom locked to 4 others in 3-D", CYAN, 4.8, 9.6),
            ("graphite: flat sheets that slide, so pencils write", AMBER, 9.7, 99)]
    FACTS = [("diamond is the hardest natural material on Earth", CYAN),
             ("one graphite sheet on its own is graphene: 1 atom thick", AMBER),
             ("with enough heat and pressure, graphite turns into diamond", WHITE)]

    def build(self):
        t = self.t

        def scene():
            tt = t.get_value(); g = VGroup(); a = stage(tt, 0.2, 0.7)
            # diamond
            hl = stage(tt, 4.8, 0.6) * (1 - stage(tt, 9.6, 0.6))
            P = rot3(DA, 0.45 * tt, 0.45 + 0.15 * np.sin(0.4 * tt))
            for i, j in DB:
                z = (P[i, 2] + P[j, 2]) / 2; op = 0.35 + 0.65 * (z + 0.9) / 1.8
                g.add(Line([*(DC + DS * P[i, :2]), 0], [*(DC + DS * P[j, :2]), 0], stroke_color=CYAN, stroke_width=3 + 2 * hl,
                           stroke_opacity=a * op))
            for i in np.argsort(P[:, 2]):
                op = 0.45 + 0.55 * (P[i, 2] + 0.9) / 1.8
                g.add(Circle(0.09, stroke_width=0).set_fill(WHITE, a * op).move_to([*(DC + DS * P[i, :2]), 0]))
            # graphite: sheets, the top one sliding once the third caption starts
            for k in range(3):
                slide = 0.0
                if k == 2:
                    slide = 0.45 * stage(tt, 10.0, 1.0) * np.sin(0.9 * (tt - 10.0)) if tt > 10 else 0.0
                yc = GC[1] + (k - 1) * LAYER_DY
                ang = 0.25 * np.sin(0.3 * tt)
                c, s_ = np.cos(ang), np.sin(ang)
                XZ = HX @ np.array([[c, s_], [-s_, c]])
                P2 = np.c_[GC[0] + XZ[:, 0] + slide, yc + SQ * XZ[:, 1]]
                for i, j in HB:
                    g.add(Line([*P2[i], 0], [*P2[j], 0], stroke_color=AMBER, stroke_width=3, stroke_opacity=a * 0.9))
                for p in P2:
                    g.add(Circle(0.07, stroke_width=0).set_fill(WHITE, a * 0.9).move_to([*p, 0]))
                if k < 2:   # weak links between sheets
                    for xx in (-0.8, 0.0, 0.8):
                        y0 = yc + 0.32; y1 = yc + LAYER_DY - 0.32
                        for f in np.linspace(0, 1, 4)[:-1]:
                            g.add(Line([GC[0] + xx, y0 + (y1 - y0) * f, 0], [GC[0] + xx, y0 + (y1 - y0) * (f + 0.18), 0],
                                       stroke_color=WHITE, stroke_width=2, stroke_opacity=0.45 * a))
            return g
        self.add(fast_redraw(scene))
        self.reveal(L("diamond", 24, CYAN, BOLD).move_to([DC[0], -1.55, 0]), 0.5)
        self.reveal(L("graphite", 24, AMBER, BOLD).move_to([GC[0], -1.55, 0]), 0.5)
        self.reveal(L("hardest natural material", 18, WHITE).move_to([DC[0], -1.95, 0]), 6.0)
        self.reveal(L("soft: sheets rub off on paper", 18, WHITE).move_to([GC[0], -1.95, 0]), 10.6)
        self.reveal(VGroup(Circle(0.09, stroke_width=0).set_fill(WHITE, 1), L("= one carbon atom", 18, WHITE)).arrange(RIGHT, buff=0.15)
                    .move_to([0, -2.65, 0]), 1.0)
