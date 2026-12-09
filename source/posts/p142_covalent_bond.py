import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template2 import *

AY = 1.0                       # height of the H2 demo
X_FAR, X_NEAR = 2.2, 0.55
B0, B1 = 4.8, 7.6              # atoms move together
R_ORB, LEM = 0.78, 1.38


def nuclei(t):
    m = smooth01((t - B0) / (B1 - B0))
    x = X_FAR + (X_NEAR - X_FAR) * m
    return -x, x, m


def lemn(th):
    d = 1 + np.sin(th) ** 2
    return np.array([LEM * np.cos(th) / d, 1.7 * LEM * np.sin(th) * np.cos(th) / d])


def atom_badge(sym, x, y, col, a):
    return VGroup(Circle(0.3, stroke_color=col, stroke_width=4).set_fill(BLACK, 1).move_to([x, y, 0]).set_stroke(opacity=a),
                  fo(L(sym, 24, col, BOLD).move_to([x, y, 0]), a))


class P142CovalentBond(WonderLoop2):
    SUBJECT = "Chemistry"
    TOPIC = "Covalent Bond"
    HOOK = ("A covalent bond is two atoms sharing electrons. Each hydrogen atom has one electron but wants two, so two "
            "hydrogens share theirs and both are satisfied. Share one pair, two or three, and you get single, double "
            "and triple bonds.")
    CAPS = [("each hydrogen atom has 1 electron, but wants 2", WHITE, 0.3, 4.7),
            ("so they share: both electrons orbit both atoms", GREEN, 4.8, 9.9),
            ("one shared pair = one bond line", AMBER, 10.0, 99)]
    FACTS = [("covalent bonds hold water, DNA, plastics and you together", WHITE),
             ("ionic bonds give electrons away; covalent bonds share", CYAN),
             ("N≡N is so strong that the air's nitrogen barely reacts", AMBER)]

    def build(self):
        t = self.t

        def scene():
            tt = t.get_value(); g = VGroup(); a = stage(tt, 0.2, 0.7)
            xa, xb, m = nuclei(tt)
            for x in (xa, xb):
                g.add(Circle(1.0, stroke_width=0).set_fill(CYAN, 0.12 * a).move_to([x, AY, 0]))
            ks = stage(tt, B1 - 0.4, 0.8)
            if ks > 1e-3:
                g.add(Ellipse(width=0.9, height=1.45, stroke_width=0).set_fill(GREEN, 0.28 * ks).move_to([0, AY, 0]))
            for x in (xa, xb):
                g.add(Circle(0.2, stroke_width=0).set_fill(PINK, a).move_to([x, AY, 0]))
                g.add(fo(L("H", 22, WHITE, BOLD).move_to([x, AY - 1.25, 0]), a * (1 - m)))
            # electrons: own circle -> shared figure-eight around both nuclei
            w = 2 * np.pi / 2.2
            for k, x in enumerate((xa, xb)):
                ph = w * tt + k * np.pi
                own = np.array([x, AY]) + R_ORB * np.array([np.cos(ph), np.sin(ph)])
                sh = np.array([0, AY]) + lemn(ph)
                p = own * (1 - ks) + sh * ks
                g.add(Dot([*p, 0], radius=0.11, color=CYAN).set_opacity(a))
            kl = stage(tt, 8.4, 0.6)
            if kl > 1e-3:
                g.add(fo(L("shared pair", 20, GREEN, BOLD).move_to([0, AY + 1.4, 0]), kl))
                g.add(fo(L("H₂", 26, WHITE, BOLD).move_to([0, AY - 1.3, 0]), kl))
            return g
        self.add(fast_redraw(scene))

        def bond_row(sym, n, x, col, label):
            g = VGroup(atom_badge(sym, x - 0.62, -1.15, col, 1), atom_badge(sym, x + 0.62, -1.15, col, 1))
            for j in range(n):
                y = -1.15 + (j - (n - 1) / 2) * 0.13
                g.add(Line([x - 0.3, y, 0], [x + 0.3, y, 0], stroke_color=WHITE, stroke_width=5))
            g.add(L(label, 18, col).move_to([x, -1.75, 0]))
            return g
        rows = [("H", 1, -2.45, CYAN, "1 shared pair"), ("O", 2, 0.0, PINK, "2 shared pairs"), ("N", 3, 2.45, GREEN, "3 shared pairs")]
        for i, r in enumerate(rows):
            self.reveal(bond_row(*r), 10.2 + 0.8 * i)
        names = ["single bond", "double bond", "triple bond"]
        for i, r in enumerate(rows):
            self.reveal(L(names[i], 20, WHITE, BOLD).move_to([r[2], -2.3, 0]), 10.6 + 0.8 * i)
