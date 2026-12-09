import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template2 import *

# kidney-stone study (Charig et al., 1986): (successes, patients)
DATA = {("A", "small"): (81, 87), ("A", "large"): (192, 263), ("B", "small"): (234, 270), ("B", "large"): (55, 80)}
COLX = {"A": -1.25, "B": 1.75}; ROWY = {"small": 1.45, "large": -0.35}
DS = 0.165; PER = 5                       # dot spacing, patients per dot
ROW_T = {"small": 0.6, "large": 5.4}


def grid(col, row, k, t):
    s, n = DATA[(col, row)]
    nd = int(round(n / PER)); ns = int(round(s / PER))
    rows = int(np.ceil(nd / 10))
    g = VGroup()
    for i in range(nd):
        r, q = divmod(i, 10)
        kk = np.clip((t - ROW_T[row] - 0.02 * i) / 0.3, 0, 1) * k
        if kk <= 0:
            continue
        x = COLX[col] - 4.5 * DS + q * DS
        y = ROWY[row] + (rows - 1) * DS / 2 - r * DS
        g.add(Dot([x, y, 0], radius=0.06, color=GREEN if i < ns else PINK).set_opacity(kk))
    return g


class P220SimpsonsParadox(WonderLoop2):
    SUBJECT = "Maths"
    TOPIC = "Simpson's Paradox"
    HOOK = ("In a real kidney-stone study, treatment A beat treatment B for small stones, and beat it again for large "
            "stones. Yet add the patients together and B comes out ahead. No trick: A was mostly given the hard, "
            "large-stone cases, which dragged its overall average down. Hidden groups can flip any average.")
    CAPS = [("small kidney stones: treatment A works better", WHITE, 0.3, 5.2),
            ("large stones: A works better again", AMBER, 5.3, 10.9),
            ("but add everyone up and B looks better!", PINK, 11.0, 99)]
    FACTS = [("real numbers from a 1986 kidney-stone study", WHITE),
             ("A was given far more of the hard, large-stone cases", AMBER),
             ("always ask: what groups are hiding in the average?", CYAN)]

    def build(self):
        t = self.t
        hdr = VGroup(L("treatment A", 18, CYAN, BOLD).move_to([COLX["A"], 2.4, 0]), L("treatment B", 18, AMBER, BOLD).move_to([COLX["B"], 2.4, 0]),
                     VGroup(Dot(radius=0.06, color=GREEN), L("cured", 13, GREEN), Dot(radius=0.06, color=PINK), L("not", 13, PINK),
                            L("(each dot = 5 patients)", 13, WHITE)).arrange(RIGHT, buff=0.08).move_to([0.3, -2.95, 0]).set_opacity(0))
        self.reveal(hdr, 0.1)

        def scene():
            tt = t.get_value(); g = VGroup(); a = stage(tt, 0.2, 0.5)
            for row in ("small", "large"):
                k = stage(tt, ROW_T[row] - 0.2, 0.4)
                if k < 1e-3:
                    continue
                g.add(fo(L(f"{row}\nstones", 16, WHITE, BOLD).move_to([-3.35, ROWY[row], 0]), k))
                for col in ("A", "B"):
                    g.add(grid(col, row, k, tt))
                    s, n = DATA[(col, row)]
                    kp = stage(tt, ROW_T[row] + 1.6, 0.4)
                    g.add(fo(VGroup(L(f"{s / n * 100:.0f}%", 24, CYAN if col == "A" else AMBER, BOLD), L(f"{s}/{n}", 13, WHITE)).arrange(DOWN, buff=0.04)
                             .move_to([COLX[col] + 1.25, ROWY[row], 0]), kp))
                kw = stage(tt, ROW_T[row] + 2.6, 0.4)
                g.add(fo(L("A wins ✓", 17, CYAN, BOLD).move_to([COLX["A"] + 1.25, ROWY[row] - 0.6, 0]), kw))
            # overall
            ko = stage(tt, 11.0, 0.5)
            if ko > 1e-3:
                yo = -2.15
                g.add(fo(L("all\npatients", 16, WHITE, BOLD).move_to([-3.35, yo, 0]), ko))
                for col, colr in (("A", CYAN), ("B", AMBER)):
                    s = DATA[(col, "small")][0] + DATA[(col, "large")][0]; n = DATA[(col, "small")][1] + DATA[(col, "large")][1]
                    w = 2.1 * s / n * stage(tt, 11.2, 0.8)
                    x0 = COLX[col] - 0.95
                    g.add(fo(Rectangle(width=2.1, height=0.32, stroke_color=WHITE, stroke_width=1.5).move_to([x0 + 1.05, yo, 0]), ko))
                    if w > 1e-3:
                        g.add(Rectangle(width=w, height=0.24, stroke_width=0).set_fill(colr, 0.9 * ko).move_to([x0 + w / 2, yo, 0]))
                    g.add(fo(L(f"{s / n * 100:.0f}%", 22, colr, BOLD).move_to([x0 + 0.6, yo - 0.42, 0]), stage(tt, 12.0, 0.4)))
                g.add(fo(L("B wins?!", 18, PINK, BOLD).move_to([COLX["B"] + 0.75, yo - 0.42, 0]), stage(tt, 12.6, 0.4)))
                # the explanation: A got the hard cases
                ke = stage(tt, 15.0, 0.5)
                if ke > 1e-3:
                    g.add(SurroundingRectangle(grid("A", "large", 1, 99), buff=0.1, color=PINK, stroke_width=3).set_stroke(opacity=ke))
                    g.add(fo(L("A got most of the hard cases", 15, PINK, BOLD).move_to([COLX["A"] - 0.3, ROWY["large"] - 1.1, 0]), ke))
            return g
        self.add(fast_redraw(scene))
