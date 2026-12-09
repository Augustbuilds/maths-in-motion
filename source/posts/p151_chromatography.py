import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template2 import *

SX = [-2.25, -0.45]; SW = 1.25; TOPY, BOTY = 2.35, -2.2
START, WATER = -1.45, -1.85
INKS = [("black ink", [(CYAN, 0.86), (PINK, 0.55), (AMBER, 0.27)]),
        ("green ink", [(CYAN, 0.86), (AMBER, 0.27)])]
R0, R1 = 4.8, 11.0


def front(t):
    return WATER + (2.05 - WATER) * smooth01((t - R0) / (R1 - R0))


class P151Chromatography(WonderLoop2):
    SUBJECT = "Chemistry"
    TOPIC = "Chromatography"
    HOOK = ("Chromatography: put a dot of black ink on paper and dip the end in water. As the water climbs, it carries "
            "each dye in the ink a different distance, and the black splits into blue, pink and yellow. Scientists use "
            "it to pull apart almost any mixture.")
    CAPS = [("a dot of ink on paper, the end dipped in water", WHITE, 0.3, 4.7),
            ("water climbs and carries each dye a different distance", CYAN, 4.8, 11.2),
            ("black ink is really a mix of colours", GREEN, 11.3, 99)]
    FACTS = [("forensic scientists use it to match inks and drugs", WHITE),
             ("it can split leaf green into several pigments", GREEN),
             ("its name means 'colour writing' (Mikhail Tsvet, 1906)", AMBER)]

    def build(self):
        t = self.t
        self.reveal(Rectangle(width=4.4, height=0.55, stroke_width=0).set_fill(CYAN, 0.35).move_to([(SX[0] + SX[1]) / 2, WATER - 0.25, 0]), 0.2)
        for k, (name, _) in enumerate(INKS):
            self.reveal(Rectangle(width=SW, height=TOPY - BOTY, stroke_color=WHITE, stroke_width=2).set_fill(WHITE, 0.9).move_to([SX[k], (TOPY + BOTY) / 2, 0]), 0.2)
            self.reveal(DashedLine([SX[k] - SW / 2 + 0.08, START, 0], [SX[k] + SW / 2 - 0.08, START, 0], dash_length=0.07,
                                   stroke_color=BLACK, stroke_width=1.5, stroke_opacity=0.5), 0.3)
            self.reveal(L(name, 19, WHITE, BOLD).move_to([SX[k], TOPY + 0.25, 0]), 0.5)

        def scene():
            tt = t.get_value(); g = VGroup(); a = stage(tt, 0.2, 0.6)
            yf = front(tt); m = smooth01((tt - R0) / (R1 - R0))
            for k, (name, dyes) in enumerate(INKS):
                x = SX[k]
                if yf > WATER + 0.01:
                    g.add(Rectangle(width=SW - 0.04, height=yf - BOTY, stroke_width=0).set_fill(CYAN, 0.28 * a).move_to([x, (yf + BOTY) / 2, 0]))
                if m > 1e-3:
                    g.add(Line([x - SW / 2, yf, 0], [x + SW / 2, yf, 0], stroke_color=CYAN, stroke_width=2.5, stroke_opacity=0.8))
                kd = stage(tt, 1.0, 0.6)
                sep = smooth01(m / 0.15)          # the dark dot gives way to its separate dyes
                if m > 0:
                    for col, rf in dyes:
                        y = START + rf * (yf - START)
                        g.add(Ellipse(width=0.55, height=0.3 + 0.25 * m, stroke_width=0).set_fill(col, 0.9 * kd * sep).move_to([x, y, 0]))
                if sep < 1:
                    g.add(Ellipse(width=0.5, height=0.32, stroke_width=0).set_fill(BLACK if k == 0 else GREEN, kd * (1 - sep)).move_to([x, START, 0]))
            kl = stage(tt, 11.6, 0.6)
            if kl > 1e-3:
                xl = 2.15
                g.add(fo(VGroup(L("travels far:", 19, CYAN, BOLD), L("dissolves easily in water", 17, WHITE)).arrange(DOWN, buff=0.08)
                         .move_to([xl, START + 0.86 * (2.05 - START), 0]), kl))
                g.add(fo(VGroup(L("stays low:", 19, AMBER, BOLD), L("clings to the paper", 17, WHITE)).arrange(DOWN, buff=0.08)
                         .move_to([xl, START + 0.27 * (2.05 - START), 0]), kl))
                g.add(fo(L("green = blue + yellow", 19, GREEN, BOLD).move_to([xl, -1.6, 0]), stage(tt, 12.6, 0.6)))
            return g
        self.add(fast_redraw(scene))
        self.reveal(L("water", 18, CYAN).move_to([(SX[0] + SX[1]) / 2, WATER - 0.75, 0]), 0.6)
