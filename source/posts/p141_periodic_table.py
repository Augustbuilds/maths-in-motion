import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template2 import *

SYM = ("H He Li Be B C N O F Ne Na Mg Al Si P S Cl Ar K Ca Sc Ti V Cr Mn Fe Co Ni Cu Zn Ga Ge As Se Br Kr "
       "Rb Sr Y Zr Nb Mo Tc Ru Rh Pd Ag Cd In Sn Sb Te I Xe Cs Ba La").split() + \
      "Hf Ta W Re Os Ir Pt Au Hg Tl Pb Bi Po At Rn".split()
ZS = list(range(1, 58)) + list(range(72, 87))
# calculated atomic radii (pm)
RAD = [53, 31, 167, 112, 87, 67, 56, 48, 42, 38, 190, 145, 118, 111, 98, 88, 79, 71, 243, 194, 184, 176, 171, 166, 161,
       156, 152, 149, 145, 142, 136, 125, 114, 103, 94, 88, 265, 219, 212, 206, 198, 190, 183, 178, 173, 169, 165, 161,
       156, 145, 133, 123, 115, 108, 298, 253, 226, 208, 200, 193, 188, 185, 180, 177, 174, 171, 156, 154, 143, 135, 127, 120]


def place(z):
    """(period, group) for the elements shown (lanthanides left out)."""
    if z == 1:
        return 1, 1
    if z == 2:
        return 1, 18
    for per, lo, hi in ((2, 3, 10), (3, 11, 18)):
        if lo <= z <= hi:
            k = z - lo
            return per, (k + 1 if k < 2 else k + 11)
    if 19 <= z <= 36:
        return 4, z - 18
    if 37 <= z <= 54:
        return 5, z - 36
    if z <= 57:
        return 6, z - 54
    return 6, z - 68


CW = 0.42
X0, Y0 = -CW * 9 + CW / 2, 2.2 - CW / 2
EL = []
for i, z in enumerate(ZS):
    per, grp = place(z)
    block = "s" if grp <= 2 or z == 2 else ("d" if grp <= 12 else "p")
    EL.append(dict(z=z, sym=SYM[i], per=per, grp=grp, r=RAD[i], col={"s": GREEN, "d": CYAN, "p": AMBER}[block],
                   pos=np.array([X0 + (grp - 1) * CW, Y0 - (per - 1) * CW])))
FAM = [(1, "alkali metals: fizz and burn in water", 4.9), (17, "halogens: fierce, reactive gases and liquids", 6.4),
       (18, "noble gases: they hardly react at all", 7.9)]
ROW3 = [e for e in EL if e["per"] == 3]
COL1 = [e for e in EL if e["grp"] == 1]


class P141PeriodicTable(WonderLoop2):
    SUBJECT = "Chemistry"
    TOPIC = "Periodic Table Patterns"
    HOOK = ("The periodic table isn't just a list. Line the elements up by their number of protons, break the rows in "
            "the right places, and each column becomes a family that behaves alike. Even atom size follows the pattern: "
            "atoms shrink across a row and grow down a column.")
    CAPS = [("elements in order: 1 proton, 2, 3, 4…", WHITE, 0.3, 4.6),
            ("each column is a family that behaves alike", CYAN, 4.7, 9.4),
            ("atoms shrink across a row, grow down a column", GREEN, 9.5, 99)]
    FACTS = [("Mendeleev left gaps in 1869 for elements not yet found", WHITE),
             ("each new row starts a new shell of electrons", AMBER),
             ("a caesium atom is about 10× wider than a helium atom", CYAN)]

    def build(self):
        t = self.t

        def scene():
            tt = t.get_value(); g = VGroup()
            ksize = stage(tt, 9.6, 0.9)
            for i, e in enumerate(EL):
                k = stage(tt, 0.4 + 3.6 * i / len(EL), 0.35)
                if k < 1e-3:
                    continue
                fam = 0.0
                for grp, _, ts in FAM:
                    if e["grp"] == grp:
                        fam = stage(tt, ts, 0.3) * (1 - stage(tt, ts + 1.3, 0.3))
                dim = 1 - 0.75 * ksize
                g.add(Square(CW - 0.04, stroke_width=0).set_fill(e["col"], k * (0.85 * dim + 0.15 * fam)).move_to([*e["pos"], 0]))
                if ksize < 0.999:
                    g.add(fo(L(e["sym"], 13, BLACK, BOLD).move_to([*e["pos"], 0]), k * (1 - ksize)))
                if ksize > 1e-3:
                    g.add(Circle(e["r"] / 298 * 0.19, stroke_width=0).set_fill(e["col"], ksize).move_to([*e["pos"], 0]))
            # family outlines
            for grp, _, ts in FAM:
                f = stage(tt, ts, 0.3) * (1 - stage(tt, ts + 1.3, 0.3))
                if f > 1e-3:
                    col = [e for e in EL if e["grp"] == grp]
                    top = max(e["pos"][1] for e in col) + CW / 2; bot = min(e["pos"][1] for e in col) - CW / 2
                    g.add(Rectangle(width=CW + 0.06, height=top - bot + 0.06, stroke_color=WHITE, stroke_width=5)
                          .set_stroke(opacity=f).move_to([col[0]["pos"][0], (top + bot) / 2, 0]))
            # moving highlight: across row 3, then down column 1
            if tt > 11.0:
                u = (tt - 11.0) % 5.0
                seq, d = (ROW3, 2.4) if u < 2.5 else (COL1, 2.4)
                j = min(int(((u % 2.5) / d) * len(seq)), len(seq) - 1)
                e = seq[j]
                g.add(Square(CW + 0.02, stroke_color=WHITE, stroke_width=4).move_to([*e["pos"], 0]).set_stroke(opacity=stage(tt, 11.0, 0.4)))
            return g
        self.add(fast_redraw(scene))

        def notes():
            tt = t.get_value(); g = VGroup()
            for grp, txt, ts in FAM:
                f = self.win(ts, ts + 1.5, 0.3)
                if f > 1e-3:
                    g.add(fo(L(txt, 22, WHITE, BOLD).move_to([0, -1.0, 0]), f))
            kb = stage(tt, 2.0, 0.5) * (1 - stage(tt, 4.4, 0.4))
            if kb > 1e-3:
                g.add(fo(VGroup(*[VGroup(Square(0.26, stroke_width=0).set_fill(c, 0.9), L(n, 19, WHITE)).arrange(RIGHT, buff=0.12)
                                  for c, n in ((GREEN, "s-block"), (CYAN, "d-block"), (AMBER, "p-block"))]).arrange(RIGHT, buff=0.5)
                         .move_to([0, -1.0, 0]), kb))
            k1 = stage(tt, 10.2, 0.5); k2 = stage(tt, 10.7, 0.5)
            if k1 > 1e-3:
                g.add(fo(VGroup(Arrow([-1.6, -1.15, 0], [1.6, -1.15, 0], buff=0, stroke_width=6, color=PINK, max_tip_length_to_length_ratio=0.08),
                                L("across a row: smaller", 21, PINK, BOLD).move_to([0, -0.8, 0])), k1))
            if k2 > 1e-3:
                g.add(fo(VGroup(Arrow([-1.4, -1.55, 0], [-1.4, -2.75, 0], buff=0, stroke_width=6, color=CYAN, max_tip_length_to_length_ratio=0.2),
                                L("down a column: bigger", 21, CYAN, BOLD).next_to([-1.4, -2.15, 0], RIGHT, buff=0.25)), k2))
            return g
        self.add(fast_redraw(notes))
