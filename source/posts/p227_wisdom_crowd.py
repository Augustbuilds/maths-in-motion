import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template2 import *

TRUE_W = 1198; MED_W = 1207; NG = 787
rng = np.random.default_rng(27)
G = np.concatenate([rng.normal(1207, 70, NG - 60), rng.normal(1207, 160, 60)])
G = np.clip(G, 900, 1500)
G = G - np.median(G) + MED_W                 # Galton's reported middle guess
rng.shuffle(G)
GT = 0.6 + 9.6 * (np.arange(NG) / NG) ** 0.45   # arrival times
W0, W1 = 900, 1500
X0, X1, YB = -3.6, 3.6, -2.15
BIN = 15
EDGES = np.arange(W0, W1 + BIN, BIN)


def wx(w):
    return X0 + (w - W0) / (W1 - W0) * (X1 - X0)


class P227WisdomCrowd(WonderLoop2):
    SUBJECT = "Maths"
    TOPIC = "Wisdom of the Crowd"
    HOOK = ("In 1906, Francis Galton watched 787 people at a country fair guess the weight of an ox. Most individual "
            "guesses were far off. But the middle guess, 1,207 pounds, was within 1% of the real 1,198. Each person's "
            "errors pointed different ways, and together they cancelled out.")
    CAPS = [("787 people at a fair guess the weight of an ox", WHITE, 0.3, 5.3),
            ("one by one, most guesses are way off", PINK, 5.4, 11.0),
            ("but the middle guess is within 1% of the truth", GREEN, 11.1, 99)]
    FACTS = [("it works when people guess independently", WHITE),
             ("if everyone copies one loud guess, the magic breaks", PINK),
             ("prediction markets and forecasts use the same idea", CYAN)]

    def build(self):
        t = self.t
        ax = VGroup(Line([X0, YB, 0], [X1, YB, 0], stroke_color=WHITE, stroke_width=2))
        for w in range(950, 1501, 100):
            ax.add(Line([wx(w), YB, 0], [wx(w), YB - 0.08, 0], stroke_color=WHITE, stroke_width=2))
            ax.add(L(f"{w:,}", 13, WHITE).move_to([wx(w), YB - 0.25, 0]))
        ax.add(L("guessed weight (pounds)", 14, WHITE).move_to([0, YB - 0.55, 0]))
        self.reveal(ax, 0.1)

        def scene():
            tt = t.get_value(); g = VGroup(); a = stage(tt, 0.2, 0.5)
            n = int(np.searchsorted(GT, tt))
            h, _ = np.histogram(G[:n], EDGES)
            for j, c in enumerate(h):
                if c:
                    hh = c * 0.032
                    g.add(Rectangle(width=wx(EDGES[j + 1]) - wx(EDGES[j]) - 0.02, height=hh, stroke_width=0).set_fill(CYAN, 0.75)
                          .move_to([(wx(EDGES[j]) + wx(EDGES[j + 1])) / 2, YB + hh / 2, 0]))
            # falling guesses (most recent few)
            for i in range(max(0, n - 6), min(NG, n + 3)):
                f = (tt - (GT[i] - 0.5)) / 0.5
                if 0 <= f < 1:
                    g.add(Dot([wx(G[i]), 2.0 - (2.0 - YB) * f, 0], radius=0.06, color=WHITE))
            g.add(fo(VGroup(L("guesses", 15, WHITE), L(f"{n}", 26, CYAN, BOLD)).arrange(DOWN, buff=0.05).move_to([-2.9, 1.7, 0]), a))
            # spread of single guesses
            ks = stage(tt, 5.6, 0.5)
            if ks > 1e-3 and n > 5:
                err = np.mean(np.abs(G[:n] - TRUE_W))
                lo, hi = np.percentile(G[:n], [5, 95])
                g.add(fo(DoubleArrow([wx(lo), YB + 2.85, 0], [wx(hi), YB + 2.85, 0], buff=0, stroke_width=3, color=PINK, tip_length=0.15), ks))
                g.add(fo(VGroup(L("a typical single guess misses by", 15, PINK), L(f"{err:.0f} lb", 22, PINK, BOLD)).arrange(RIGHT, buff=0.15)
                         .move_to([0.3, YB + 3.2, 0]), ks))
            # middle guess vs truth
            km = stage(tt, 11.3, 0.5)
            if km > 1e-3:
                med = np.median(G[:max(n, 1)])
                g.add(Line([wx(med), YB, 0], [wx(med), YB + 2.55, 0], stroke_color=GREEN, stroke_width=4).set_stroke(opacity=km))
                g.add(fo(VGroup(L("middle guess", 15, GREEN), L(f"{med:,.0f} lb", 22, GREEN, BOLD)).arrange(DOWN, buff=0.04).move_to([wx(med) + 1.45, YB + 2.2, 0]), km))
                kt = stage(tt, 13.2, 0.5)
                g.add(DashedLine([wx(TRUE_W), YB, 0], [wx(TRUE_W), YB + 2.55, 0], dash_length=0.08, stroke_color=AMBER, stroke_width=4).set_stroke(opacity=kt))
                g.add(fo(VGroup(L("real weight", 15, AMBER), L(f"{TRUE_W:,} lb", 22, AMBER, BOLD)).arrange(DOWN, buff=0.04).move_to([wx(TRUE_W) - 1.45, YB + 2.2, 0]), kt))
                g.add(fo(L("off by under 1%", 18, GREEN, BOLD).move_to([2.35, 1.7, 0]), stage(tt, 14.5, 0.5)))
            return g
        self.add(fast_redraw(scene))
