import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template2 import *

BW, BB, LQ = 2.95, -2.45, 0.35         # beaker half-width, bottom, water top
TX, TW, TT, TM = 2.0, 0.8, 2.3, -1.0   # tubes: x, width, top, mouth
EL_TOP = -0.75                          # electrode tip
T_ON = 4.7
GAS_END = 24.0
rng = np.random.default_rng(4)
BUB = {s: [(T_ON + 0.4 + k * (0.11 if s < 0 else 0.22), rng.uniform(-0.22, 0.22), rng.uniform(0.04, 0.07)) for k in range(200)]
       for s in (-1, 1)}


def gas_len(t, side):
    """length of gas at the top of each tube: hydrogen (left) twice oxygen (right)."""
    f = np.clip((t - T_ON - 0.6) / (GAS_END - T_ON), 0, 1) ** 0.95
    return (2.3 if side < 0 else 1.15) * f


def molecule(c, kind, s=1.0, op=1.0):
    x, y = c
    g = VGroup()
    if kind == "water":
        g.add(Circle(0.2 * s, stroke_width=0).set_fill(PINK, op).move_to([x, y, 0]))
        for d in (-1, 1):
            g.add(Circle(0.12 * s, stroke_width=0).set_fill(WHITE, op).move_to([x + d * 0.2 * s, y - 0.15 * s, 0]))
    elif kind == "h2":
        for d in (-1, 1):
            g.add(Circle(0.12 * s, stroke_width=0).set_fill(WHITE, op).move_to([x + d * 0.1 * s, y, 0]))
    else:
        for d in (-1, 1):
            g.add(Circle(0.2 * s, stroke_width=0).set_fill(PINK, op).move_to([x + d * 0.17 * s, y, 0]))
    return g


class P148SplittingWater(WonderLoop2):
    SUBJECT = "Chemistry"
    TOPIC = "Splitting Water"
    HOOK = ("Splitting water: pass electricity through water and it breaks apart into its two gases. Hydrogen bubbles up "
            "at the negative side, oxygen at the positive, and you always get exactly twice as much hydrogen, because "
            "every water molecule, H₂O, has two hydrogens for each oxygen.")
    CAPS = [("pass electricity through water…", WHITE, 0.3, 4.6),
            ("bubbles: hydrogen at −, oxygen at +", CYAN, 4.7, 9.4),
            ("always twice as much hydrogen as oxygen", GREEN, 9.5, 99)]
    FACTS = [("first done in 1800, weeks after the battery was invented", WHITE),
             ("pure water barely conducts, so a little salt or acid is added", CYAN),
             ("burn the hydrogen and you get water back: a clean fuel", GREEN)]

    def build(self):
        t = self.t
        self.reveal(Rectangle(width=2 * BW, height=LQ - BB, stroke_width=0).set_fill(CYAN, 0.16).move_to([0, (LQ + BB) / 2, 0]), 0.2)
        self.reveal(VMobject(stroke_color=WHITE, stroke_width=4).set_points_as_corners(
            [[-BW - 0.05, 0.85, 0], [-BW - 0.05, BB - 0.05, 0], [BW + 0.05, BB - 0.05, 0], [BW + 0.05, 0.85, 0]]), 0.2)
        # electrodes through the bottom, wires to a battery underneath
        for s, sign in ((-1, "−"), (1, "+")):
            self.reveal(Rectangle(width=0.16, height=EL_TOP - BB + 0.3, stroke_width=0).set_fill(WHITE, 0.9)
                        .move_to([s * TX, (EL_TOP + BB - 0.3) / 2, 0]), 0.6)
            self.reveal(VMobject(stroke_color=WHITE, stroke_width=3).set_points_as_corners(
                [[s * TX, BB - 0.3, 0], [s * TX, -2.9, 0], [s * 0.35, -2.9, 0]]), 0.8)
            self.reveal(L(sign, 30, WHITE, BOLD).move_to([s * (TX + 0.38), BB - 0.2, 0]), 0.9)
        self.reveal(VGroup(Line([-0.35, -2.9, 0], [-0.12, -2.9, 0], stroke_color=WHITE, stroke_width=3),
                           Line([-0.12, -2.65, 0], [-0.12, -3.15, 0], stroke_color=WHITE, stroke_width=5),
                           Line([0.12, -2.75, 0], [0.12, -3.05, 0], stroke_color=WHITE, stroke_width=8),
                           Line([0.12, -2.9, 0], [0.35, -2.9, 0], stroke_color=WHITE, stroke_width=3)), 0.8)

        def scene():
            tt = t.get_value(); g = VGroup(); a = stage(tt, 1.2, 0.6)
            for s, col, name in ((-1, GREEN, "hydrogen"), (1, AMBER, "oxygen")):
                x = s * TX
                gl = gas_len(tt, s)
                # water inside the tube, gas on top
                g.add(Rectangle(width=TW, height=TT - TM, stroke_width=0).set_fill(CYAN, 0.25 * a).move_to([x, (TT + TM) / 2, 0]))
                if gl > 0.01:
                    g.add(Rectangle(width=TW, height=gl, stroke_width=0).set_fill(BLACK, 1).move_to([x, TT - gl / 2, 0]))
                    g.add(Rectangle(width=TW, height=gl, stroke_width=0).set_fill(col, 0.32).move_to([x, TT - gl / 2, 0]))
                    g.add(Line([x - TW / 2, TT - gl, 0], [x + TW / 2, TT - gl, 0], stroke_color=col, stroke_width=3))
                g.add(VMobject(stroke_color=WHITE, stroke_width=4).set_points_as_corners(
                    [[x - TW / 2, TM, 0], [x - TW / 2, TT, 0], [x + TW / 2, TT, 0], [x + TW / 2, TM, 0]]).set_stroke(opacity=a))
                # bubbles from the electrode tip up to the gas
                for t0, dx, r in BUB[s]:
                    u = tt - t0
                    if u < 0:
                        continue
                    yb = EL_TOP + 0.1 + 0.9 * u
                    if yb > TT - gl - r:
                        continue
                    g.add(Circle(r, stroke_color=WHITE, stroke_width=1.5).set_fill(WHITE, 0.2).move_to([x + dx + 0.04 * np.sin(7 * u), yb, 0]))
                kl = stage(tt, T_ON + 1.2, 0.5)
                g.add(fo(L(name, 20, col, BOLD).move_to([x, TT + 0.3, 0]), kl))
                # volume readout
                kv = stage(tt, 9.8, 0.5)
                if kv > 1e-3:
                    g.add(fo(L(f"{gl / 2.3 * 20:.0f} ml", 20, col, BOLD).move_to([s * 3.4, TT - gl, 0]), kv))
            # the equation, in molecules, between the tubes
            ke = stage(tt, 10.2, 0.6)
            if ke > 1e-3:
                eq = VGroup(M(r"2\,H_2O", 30, WHITE), M(r"\rightarrow", 30, WHITE), M(r"2\,H_2", 30, GREEN), M("+", 30, WHITE), M(r"O_2", 30, AMBER)) \
                    .arrange(RIGHT, buff=0.1).move_to([0, 1.75, 0])
                g.add(fo(eq, ke))
                y = 1.05
                row = VGroup(molecule((-1.05, y + 0.12), "water", 0.9), molecule((-1.05, y - 0.32), "water", 0.9),
                             molecule((0.05, y + 0.12), "h2", 0.9), molecule((0.05, y - 0.28), "h2", 0.9),
                             molecule((0.95, y - 0.05), "o2", 0.9))
                g.add(fo(row, stage(tt, 10.8, 0.6)))
                g.add(fo(L("2 : 1", 30, WHITE, BOLD).move_to([0, -0.05, 0]), stage(tt, 11.4, 0.5)))
            return g
        self.add(fast_redraw(scene))
