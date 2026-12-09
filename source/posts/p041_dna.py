import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template import *

X0, X1 = -3.3, 3.3
YC, AMP = 1.0, 1.2
K = TAU / 3.4                       # one full twist every 3.4 units
SPIN = 0.9                          # rad/s
NR = 24
rng = np.random.default_rng(2)
BASES = rng.integers(0, 4, NR)       # 0 A-T, 1 T-A, 2 G-C, 3 C-G
PAIR_COL = {0: (CYAN, AMBER), 1: (AMBER, CYAN), 2: (PINK, GREEN), 3: (GREEN, PINK)}
D = 18.0


def strand(x, t, off):
    ph = K * x + SPIN * t + off
    return YC + AMP * np.sin(ph), np.cos(ph)       # y, depth (-1 back, +1 front)


class P041DNA(WonderLoop):
    SUBJECT = "Biology"
    TOPIC = "DNA Double Helix"
    DURATION = D
    HOOK = ("Every cell in your body carries about 2 metres of this twisted ladder. Its rungs use just four "
            "letters, A, T, G and C, and they spell out everything that makes you, you.")

    def build(self):
        t = self.t

        def helix():
            tt = t.get_value(); fk = self.kf(); g = VGroup()
            a1 = stage(tt, 0.3, 1.4); a2 = stage(tt, 1.2, 1.4)
            xs = np.linspace(X0, X1, 140)
            for off, a, col in ((0, a1, WHITE), (PI, a2, WHITE)):
                if a < 1e-3: continue
                xm = X0 + (X1 - X0) * a
                for i in range(len(xs) - 1):
                    if xs[i] > xm: break
                    y0, d0 = strand(xs[i], tt, off); y1, _ = strand(xs[i + 1], tt, off)
                    op = (0.35 + 0.65 * (d0 + 1) / 2) * fk
                    g.add(Line([xs[i], y0, 0], [xs[i + 1], y1, 0], stroke_color=col, stroke_width=3 + 3 * (d0 + 1) / 2, stroke_opacity=op))
            # rungs
            for j in range(NR):
                x = X0 + 0.14 + j * (X1 - X0 - 0.28) / (NR - 1)
                r = stage(tt, 2.4 + 0.1 * j, 0.4) * fk
                if r < 1e-3: continue
                ya, da = strand(x, tt, 0); yb, db = strand(x, tt, PI)
                ym = (ya + yb) / 2; c1, c2 = PAIR_COL[BASES[j]]
                depth = (0.4 + 0.6 * (abs(np.sin(K * x + SPIN * tt)))) * r
                g.add(Line([x, ya, 0], [x, ym, 0], stroke_color=c1, stroke_width=5, stroke_opacity=depth),
                      Line([x, ym, 0], [x, yb, 0], stroke_color=c2, stroke_width=5, stroke_opacity=depth))
            return g
        self.add(always_redraw(helix))

        self.reveal(T("sugar-phosphate backbone", size=16, opacity=0.7).move_to([0, YC + AMP + 0.45, 0]), 1.4)
        leg = VGroup(
            VGroup(Line(ORIGIN, RIGHT * 0.3, stroke_color=CYAN, stroke_width=6), T("A", size=18, color=CYAN, weight=BOLD),
                   T("pairs with", size=15, opacity=0.6), Line(ORIGIN, RIGHT * 0.3, stroke_color=AMBER, stroke_width=6),
                   T("T", size=18, color=AMBER, weight=BOLD)).arrange(RIGHT, buff=0.12),
            VGroup(Line(ORIGIN, RIGHT * 0.3, stroke_color=PINK, stroke_width=6), T("G", size=18, color=PINK, weight=BOLD),
                   T("pairs with", size=15, opacity=0.6), Line(ORIGIN, RIGHT * 0.3, stroke_color=GREEN, stroke_width=6),
                   T("C", size=18, color=GREEN, weight=BOLD)).arrange(RIGHT, buff=0.12),
        ).arrange(RIGHT, buff=0.8).move_to([0, -0.85, 0])
        self.reveal(leg[0], 4.0); self.reveal(leg[1], 4.6)
        facts = VGroup(
            VGroup(T("3 billion", size=26, color=GREEN, weight=BOLD), T("letter pairs per cell", size=15, opacity=0.7)).arrange(DOWN, buff=0.06),
            VGroup(T("~2 metres", size=26, color=GREEN, weight=BOLD), T("of DNA in every cell", size=15, opacity=0.7)).arrange(DOWN, buff=0.06),
            VGroup(T("99.9%", size=26, color=GREEN, weight=BOLD), T("same in all humans", size=15, opacity=0.7)).arrange(DOWN, buff=0.06),
        ).arrange(RIGHT, buff=0.7).move_to([0, -2.05, 0])
        for i, f in enumerate(facts): self.reveal(f, 6.0 + 0.6 * i)
        self.reveal(T("each rung = one base pair, the letters of the genetic code", size=16, opacity=0.6).move_to([0, -3.1, 0]), 8.0)
