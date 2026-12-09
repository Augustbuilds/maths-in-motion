import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template2 import *

CS = 1.05                         # Punnett cell size
SQ = np.array([0.0, -0.25])       # square centre
GENE_C = {"P": PINK, "p": WHITE}


def flower(x, y, col, s=1.0, a=1.0, spin=0.0):
    g = VGroup()
    for k in range(5):
        ang = spin + k * 2 * np.pi / 5
        g.add(Circle(0.13 * s, stroke_width=0).set_fill(col, a).move_to([x + 0.15 * s * np.cos(ang), y + 0.15 * s * np.sin(ang), 0]))
    g.add(Circle(0.08 * s, stroke_width=0).set_fill(AMBER, a).move_to([x, y, 0]))
    return g


def gtext(s, size, a):
    return VGroup(*[L(ch, size, GENE_C[ch], BOLD) for ch in s]).arrange(RIGHT, buff=0.03).set_opacity(a)


class P160Mendel(WonderLoop2):
    SUBJECT = "Biology"
    TOPIC = "Mendel's Peas"
    HOOK = ("Mendel's peas: cross two purple-flowered pea plants that each hide a 'white' gene, and 1 in 4 of their offspring "
            "comes out white. Mendel counted 705 purple to 224 white, almost exactly 3 to 1, and worked out how genes "
            "are passed on.")
    CAPS = [("two coloured plants, each hiding a 'white' gene", WHITE, 0.3, 4.6),
            ("each parent passes on one of its two genes", CYAN, 4.7, 9.6),
            ("result: 3 coloured for every 1 white", GREEN, 9.7, 99)]
    FACTS = [("Mendel grew about 28,000 pea plants to find this", WHITE),
             ("nobody noticed his work for 34 years", AMBER),
             ("you got one copy of each gene from each parent", CYAN)]

    def build(self):
        t = self.t

        def scene():
            tt = t.get_value(); g = VGroup(); a = stage(tt, 0.2, 0.6)
            for x in (-2.55, 2.55):
                g.add(flower(x, 1.95, PINK, 1.6, a, 0.25 * np.sin(0.8 * tt)))
                g.add(gtext("Pp", 26, a).move_to([x, 1.3, 0]))
            g.add(fo(L("×", 34, WHITE, BOLD).move_to([0, 1.95, 0]), a * (1 - stage(tt, 4.4, 0.4))))
            kg = stage(tt, 1.6, 0.6)
            g.add(fo(VGroup(L("P", 20, PINK, BOLD), L("= colour (wins)", 18, WHITE)).arrange(RIGHT, buff=0.12).move_to([-2.55, 0.85, 0]), kg))
            g.add(fo(VGroup(L("p", 20, WHITE, BOLD), L("= white (hides)", 18, WHITE)).arrange(RIGHT, buff=0.12).move_to([2.55, 0.85, 0]), kg))
            # Punnett square
            kq = stage(tt, 4.8, 0.6)
            if kq > 1e-3:
                x0, y0 = SQ[0] - CS, SQ[1] + CS
                for i in range(3):
                    g.add(Line([x0, y0 - i * CS, 0], [x0 + 2 * CS, y0 - i * CS, 0], stroke_color=WHITE, stroke_width=3, stroke_opacity=0.7 * kq))
                    g.add(Line([x0 + i * CS, y0, 0], [x0 + i * CS, y0 - 2 * CS, 0], stroke_color=WHITE, stroke_width=3, stroke_opacity=0.7 * kq))
                for j, ch in enumerate("Pp"):
                    g.add(L(ch, 30, GENE_C[ch], BOLD).move_to([x0 + (j + 0.5) * CS, y0 + 0.32, 0]).set_opacity(kq))
                    g.add(L(ch, 30, GENE_C[ch], BOLD).move_to([x0 - 0.32, y0 - (j + 0.5) * CS, 0]).set_opacity(kq))
                for r, a1 in enumerate("Pp"):
                    for c, a2 in enumerate("Pp"):
                        k = stage(tt, 6.0 + 0.8 * (2 * r + c), 0.6)
                        if k < 1e-3:
                            continue
                        geno = "".join(sorted(a1 + a2))       # 'P' sorts before 'p'
                        cx, cy = x0 + (c + 0.5) * CS, y0 - (r + 0.5) * CS
                        col = WHITE if geno == "pp" else PINK
                        g.add(flower(cx, cy + 0.15, col, 1.0, k, 0.2 * np.sin(0.8 * tt + r + c)))
                        g.add(gtext(geno, 19, k).move_to([cx, cy - 0.3, 0]))
                        if geno == "pp":
                            g.add(Square(CS - 0.08, stroke_color=GREEN, stroke_width=5, stroke_opacity=stage(tt, 10.0, 0.6)).move_to([cx, cy, 0]))
            return g
        self.add(fast_redraw(scene))
        r1 = VGroup(L("3 coloured", 28, PINK, BOLD), L(":", 28, WHITE, BOLD), L("1 white", 28, WHITE, BOLD)).arrange(RIGHT, buff=0.22).move_to([0, -1.95, 0])
        self.reveal(r1, 10.3)
        self.reveal(VGroup(L("Mendel's real count:", 19, WHITE), L("705 : 224", 22, AMBER, BOLD)).arrange(RIGHT, buff=0.2).move_to([0, -2.6, 0]), 11.6)
