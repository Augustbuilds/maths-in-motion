import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template2 import *

ROWS = {"AND": 1.35, "OR": -0.2, "XOR": -1.75}
GON = {"AND": 0.3, "OR": 5.2, "XOR": 5.8}
FN = {"AND": lambda a, b: a & b, "OR": lambda a, b: a | b, "XOR": lambda a, b: a ^ b}
X0, GW, H = -1.25, 1.05, 0.42
BUS_A, BUS_B = -2.65, -2.15
IN_A, IN_B = np.array([-3.45, 0.55]), np.array([-3.45, -1.1])
LAMP_X = 0.45
COMBOS = [(0, 0), (0, 1), (1, 0), (1, 1)]
TX = [1.85, 2.22, 2.68, 3.13, 3.6]; TY = [1.75, 1.32, 0.89, 0.46]


def combo(t):
    if t < 0.6:
        return 0, 0
    if t >= 24.2:
        return 1, 1
    return COMBOS[int((t - 0.6) / 1.1) % 4]


def gate_shape(kind, y):
    x0, x1 = X0, X0 + GW
    if kind == "AND":
        pts = [[x0, y - H], [x1 - H, y - H]] + [[x1 - H + H * np.sin(a), y - H * np.cos(a)] for a in np.linspace(0, np.pi, 24)][1:] + [[x0, y + H]]
        pts.append([x0, y - H])
    else:
        top = [[x0 + (x1 - x0) * u ** 1.0, y + H * (1 - u ** 2.2)] for u in np.linspace(0, 1, 18)]
        bot = [[p[0], 2 * y - p[1]] for p in top[::-1]]
        back = [[x0 + 0.18 * np.cos(a), y + H * np.sin(a)] for a in np.linspace(-np.pi / 2, np.pi / 2, 14)]
        pts = top + bot[1:] + back[1:]
    g = VGroup(VMobject(stroke_color=WHITE, stroke_width=3.5).set_points_as_corners([[*p, 0] for p in pts]).set_fill(BLACK, 1))
    if kind == "XOR":
        g.add(VMobject(stroke_color=WHITE, stroke_width=3.5).set_points_smoothly([[x0 - 0.16 + 0.18 * np.cos(a), y + H * np.sin(a), 0] for a in np.linspace(-np.pi / 2, np.pi / 2, 14)]))
    g.add(L(kind, 15, WHITE, BOLD).move_to([x0 + 0.42, y, 0]))
    return g


def wcol(v):
    return GREEN if v else WHITE


class P203LogicGates(WonderLoop2):
    SUBJECT = "Computer Science"
    TOPIC = "Logic Gates"
    HOOK = ("Every computer is built from tiny decisions called logic gates, each made of a few transistors. An AND gate "
            "outputs 1 only if both inputs are 1. OR: if either is. XOR: if exactly one is. Wire an XOR and an AND "
            "together and you've built a circuit that adds two bits, the first step to a processor.")
    CAPS = [("AND: the output is 1 only if both inputs are 1", WHITE, 0.3, 5.0),
            ("OR: if either one is. XOR: if exactly one is", CYAN, 5.1, 10.9),
            ("XOR + AND together: a circuit that adds", GREEN, 11.0, 99)]
    FACTS = [("each gate is just a handful of transistors", WHITE),
             ("chain adders together and you can add any numbers", AMBER),
             ("a processor is billions of gates switching in step", CYAN)]

    def build(self):
        t = self.t
        self.reveal(VGroup(L("inputs", 16, WHITE).move_to([IN_A[0] + 0.05, 1.1, 0])), 0.1)

        def scene():
            tt = t.get_value(); g = VGroup()
            A, B = combo(tt)
            add = stage(tt, 11.0, 0.5)
            # input switches
            for nm, P, v in (("A", IN_A, A), ("B", IN_B, B)):
                g.add(VGroup(RoundedRectangle(corner_radius=0.08, width=0.75, height=0.5, stroke_color=wcol(v), stroke_width=3).set_fill(GREEN if v else BLACK, 0.25 if v else 1),
                             L(f"{nm}  {v}", 18, wcol(v), BOLD)).move_to([*P, 0]))
            ymin = min([ROWS[k] - 0.22 for k in ROWS if tt >= GON[k] - 0.2] + [ROWS["AND"] - 0.22])
            for bus, P, v in ((BUS_A, IN_A, A), (BUS_B, IN_B, B)):
                g.add(Line([P[0] + 0.38, P[1], 0], [bus, P[1], 0], stroke_color=wcol(v), stroke_width=3))
                g.add(Line([bus, ROWS["AND"] + 0.22, 0], [bus, min(ymin, P[1]), 0], stroke_color=wcol(v), stroke_width=3))
            # gates
            for kind, y in ROWS.items():
                k = stage(tt, GON[kind], 0.5)
                if k < 1e-3:
                    continue
                dim = 1 - 0.7 * add if kind == "OR" else 1.0
                out = FN[kind](A, B)
                grp = VGroup(Line([BUS_A, y + 0.22, 0], [X0 + 0.12, y + 0.22, 0], stroke_color=wcol(A), stroke_width=3),
                             Line([BUS_B, y - 0.22, 0], [X0 + 0.12, y - 0.22, 0], stroke_color=wcol(B), stroke_width=3),
                             Dot([BUS_A, y + 0.22, 0], radius=0.05, color=wcol(A)), Dot([BUS_B, y - 0.22, 0], radius=0.05, color=wcol(B)),
                             gate_shape(kind, y),
                             Line([X0 + GW, y, 0], [LAMP_X - 0.2, y, 0], stroke_color=wcol(out), stroke_width=3),
                             Circle(0.2, stroke_color=wcol(out), stroke_width=3).set_fill(GREEN, 0.9 if out else 0.0).move_to([LAMP_X, y, 0]))
                g.add(fo(grp, k * dim))
                lab = {"AND": ("carry", AMBER), "XOR": ("sum", CYAN)}.get(kind)
                if lab:
                    g.add(fo(L(lab[0], 17, lab[1], BOLD).move_to([LAMP_X + 0.32, y, 0], aligned_edge=LEFT), add))
            # truth table
            kt = stage(tt, 0.5, 0.5)
            hdr = ["A", "B", "AND", "OR", "XOR"]
            for c, h in enumerate(hdr):
                kc = kt if c < 3 else stage(tt, GON[h], 0.5)
                g.add(fo(L(h, 15, WHITE if c < 2 else (AMBER if h == "AND" and add > 0.5 else (CYAN if h == "XOR" and add > 0.5 else GREEN)), BOLD).move_to([TX[c], 2.2, 0]), kc))
            g.add(fo(Line([TX[0] - 0.25, 2.0, 0], [TX[-1] + 0.3, 2.0, 0], stroke_color=WHITE, stroke_width=1.5, stroke_opacity=0.5), kt))
            for r, (a, b) in enumerate(COMBOS):
                t_first = 0.6 + 1.1 * r
                kr = stage(tt, t_first, 0.3)
                cur = (A, B) == (a, b) and tt >= 0.6
                if cur:
                    g.add(Rectangle(width=TX[-1] - TX[0] + 0.55, height=0.38, stroke_width=0).set_fill(WHITE, 0.12).move_to([(TX[0] + TX[-1]) / 2 + 0.03, TY[r], 0]))
                vals = [a, b, a & b, a | b, a ^ b]
                for c, v in enumerate(vals):
                    if c < 3:
                        kc = kr
                    else:
                        kc = stage(tt, max(GON[hdr[c]] + 0.4, 5.6 + 1.1 * r), 0.3)
                    g.add(fo(L(str(v), 17, (GREEN if v else WHITE) if c >= 2 else WHITE, BOLD if c >= 2 else NORMAL).move_to([TX[c], TY[r], 0]), kc))
            # adder readout
            if add > 1e-3:
                s, cy = A ^ B, A & B
                row = VGroup(L(f"{A}", 34, WHITE, BOLD), L("+", 28, WHITE), L(f"{B}", 34, WHITE, BOLD), L("=", 28, WHITE),
                             L(f"{cy}", 34, AMBER, BOLD), L(f"{s}", 34, CYAN, BOLD)).arrange(RIGHT, buff=0.22)
                row[5].shift(RIGHT * 0.4); row.move_to([2.7, -1.2, 0])
                g.add(fo(row, add))
                g.add(fo(L("carry", 14, AMBER).next_to(row[4], DOWN, buff=0.12), add))
                g.add(fo(L("sum", 14, CYAN).next_to(row[5], DOWN, buff=0.12), add))
                g.add(fo(L(f"binary {cy}{s} = {A + B}", 17, WHITE).move_to([2.7, -2.25, 0]), add))
            return g
        self.add(fast_redraw(scene))
