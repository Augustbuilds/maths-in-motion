import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template2 import *

TABLE = [("AUG", "Met"), ("GCU", "Ala"), ("UUC", "Phe"), ("GGA", "Gly"), ("AAA", "Lys"), ("UGG", "Trp"), ("CAU", "His"),
         ("GAA", "Glu"), ("CCU", "Pro"), ("UCA", "Ser"), ("GUU", "Val"), ("ACU", "Thr"), ("CGU", "Arg"), ("UAC", "Tyr"),
         ("GAU", "Asp"), ("CUG", "Leu")]
rng = np.random.default_rng(7)
SEQ = [TABLE[0]] + [TABLE[i] for i in rng.integers(1, len(TABLE), 30)]
COMP = {"A": "T", "U": "A", "G": "C", "C": "G"}
LCOL = {"A": GREEN, "U": PINK, "T": PINK, "G": AMBER, "C": CYAN}
SP, CWD = 0.3, 1.0                     # letter spacing, codon width
Y_DNA, Y_COPY, Y_RIB = 2.15, 1.55, -0.75
T_MOVE, T_R0, STEP = 4.0, 5.2, 0.9
E = np.array([0.0, -0.1])              # where the chain leaves the ribosome
ROWS = [0.6, 1.3, 2.0]
PATH = [E, np.array([0.0, ROWS[0]])]
for i, y in enumerate(ROWS):
    xa, xb = (0.0, -3.2) if i == 0 else ((-3.2, 3.2) if i % 2 else (3.2, -3.2))
    if i:
        PATH.append(np.array([xa, y]))
    PATH.append(np.array([xb, y]))
SEGS = [np.linalg.norm(b - a) for a, b in zip(PATH, PATH[1:])]
BEAD_COL = [GREEN, CYAN, AMBER, PINK]
BS = 0.6


def along(s):
    for a, b, L_ in zip(PATH, PATH[1:], SEGS):
        if s <= L_:
            return a + (b - a) * s / L_
        s -= L_
    return None


def tape_state(t):
    """x offset of codon 0 and tape height."""
    if t < T_MOVE:
        return -3.0, Y_COPY
    if t < T_R0:
        m = smooth01((t - T_MOVE) / 0.9)
        return -3.0 + 3.0 * m, Y_COPY + (Y_RIB - Y_COPY) * m
    n = int((t - T_R0) / STEP)
    return -(n + smooth01((t - T_R0 - n * STEP - 0.45) / 0.4)), Y_RIB


def n_read(t):
    return 0 if t < T_R0 + 0.3 else int((t - T_R0 - 0.3) / STEP) + 1


class P153DnaProtein(WonderLoop2):
    SUBJECT = "Biology"
    TOPIC = "DNA → Protein"
    HOOK = ("How DNA becomes a protein: a gene is first copied into a messenger, mRNA. A ribosome then reads it three "
            "letters at a time, and each triplet adds one amino acid to a growing chain. The finished chain folds into a "
            "protein: an enzyme, a muscle fibre, a hormone.")
    CAPS = [("a gene in DNA is copied into mRNA", WHITE, 0.3, 4.7),
            ("a ribosome reads it 3 letters at a time", CYAN, 4.8, 9.6),
            ("each triplet adds one amino acid: a protein", GREEN, 9.7, 99)]
    FACTS = [("64 triplets code for just 20 amino acids", WHITE),
             ("a ribosome adds several amino acids every second", AMBER),
             ("almost all life on Earth uses this same code", CYAN)]

    def build(self):
        t = self.t

        def letters():
            tt = t.get_value(); g = VGroup()
            # DNA template strand (fades once the copy leaves)
            kd = stage(tt, 0.2, 0.6) * (1 - stage(tt, T_MOVE, 0.6))
            if kd > 1e-3:
                g.add(Line([-3.5, Y_DNA + 0.28, 0], [3.5, Y_DNA + 0.28, 0], stroke_color=WHITE, stroke_width=4, stroke_opacity=kd))
                g.add(fo(L("DNA", 18, WHITE, BOLD).move_to([-3.2, Y_DNA + 0.55, 0]), kd))
                for k in range(7):
                    for j in range(3):
                        ch = COMP[SEQ[k][0][j]]
                        g.add(fo(L(ch, 22, LCOL[ch], BOLD).move_to([-3.0 + k * CWD + (j - 1) * SP, Y_DNA, 0]), kd))
            # mRNA tape
            x0, y = tape_state(tt)
            n_letters = int(np.clip((tt - 0.9) / 2.6 * 21, 0, 999))
            km = stage(tt, 0.9, 0.3)
            g.add(Line([-4.2, y - 0.3, 0], [4.2, y - 0.3, 0], stroke_color=GREEN, stroke_width=4, stroke_opacity=km))
            g.add(fo(L("mRNA", 18, GREEN, BOLD).move_to([-3.2, y - 0.55, 0]), km * (1 - stage(tt, T_MOVE, 0.4))))
            for k in range(len(SEQ)):
                cx = x0 + k * CWD
                if cx < -4.3 or cx > 4.3:
                    continue
                for j in range(3):
                    if tt < T_MOVE and k * 3 + j >= n_letters:
                        continue
                    ch = SEQ[k][0][j]
                    g.add(L(ch, 22, LCOL[ch], BOLD).move_to([cx + (j - 1) * SP, y, 0]))
            return g

        def ribosome():
            tt = t.get_value(); kr = stage(tt, T_MOVE + 0.6, 0.6); g = VGroup()
            if kr < 1e-3:
                return g
            g.add(Ellipse(width=1.9, height=1.0, stroke_color=CYAN, stroke_width=4).set_fill(CYAN, 0.18).move_to([0, Y_RIB + 0.62, 0]))
            g.add(Ellipse(width=1.7, height=0.62, stroke_color=CYAN, stroke_width=4).set_fill(CYAN, 0.18).move_to([0, Y_RIB - 0.62, 0]))
            g.add(Rectangle(width=CWD, height=0.5, stroke_color=WHITE, stroke_width=3).move_to([0, Y_RIB, 0]))
            g.add(L("ribosome", 18, CYAN, BOLD).move_to([1.75, Y_RIB - 0.75, 0]))
            return fo(g, kr)

        def chain():
            tt = t.get_value(); g = VGroup(); n = n_read(tt)
            for b in range(n):
                tb = T_R0 + 0.3 + b * STEP
                s = (tt - tb) * (0.5 / STEP) + 0.0
                s = (n - 1 - b) * BS + BS * smooth01((tt - (T_R0 + 0.3 + (n - 1) * STEP)) / 0.5)
                p = along(s)
                if p is None:
                    continue
                f = stage(tt, tb, 0.3)
                if b + 1 < n:
                    q = along((n - 1 - (b + 1)) * BS + BS * smooth01((tt - (T_R0 + 0.3 + (n - 1) * STEP)) / 0.5))
                    g.add(Line([*q, 0], [*p, 0], stroke_color=WHITE, stroke_width=3))
                col = BEAD_COL[TABLE.index(SEQ[b]) % 4]
                g.add(Circle(0.26, stroke_width=0).set_fill(col, f).move_to([*p, 0]))
                g.add(fo(L(SEQ[b][1], 15, BLACK, BOLD).move_to([*p, 0]), f))
            # current codon -> amino acid readout
            if tt > T_R0:
                k = int(round(-tape_state(tt)[0])); kk = stage(tt, T_R0, 0.4)
                cod, aa = SEQ[k]
                g.add(fo(VGroup(L(cod, 26, WHITE, BOLD), L("→", 26, WHITE), L(aa, 26, BEAD_COL[TABLE.index(SEQ[k]) % 4], BOLD))
                         .arrange(RIGHT, buff=0.2).move_to([0.3, -2.4, 0]), kk))
                g.add(fo(L(f"amino acids: {n}", 19, WHITE).move_to([-2.25, -2.4, 0]), kk))
            return g
        self.add(fast_redraw(ribosome))
        self.add(fast_redraw(letters))
        self.add(fast_redraw(chain))
