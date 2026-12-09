import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template2 import *

RX = np.array([0.0, 0.55])           # reactor
EL = np.array([0.0, -1.75])          # electrolyser (splits water)
AIR = np.array([-2.85, 0.55])
ICE = np.array([-2.85, -1.75])
TK_M = np.array([2.75, 0.75]); TK_O = np.array([2.75, -1.55])


def atom(c, r, col, op):
    return Circle(r, stroke_color=BLACK, stroke_width=1.5).set_fill(col, op).move_to([*c, 0]).set_stroke(opacity=op)


def mol(kind, c, op=1.0, s=0.75):
    c = np.array(c); g = VGroup()
    if kind == "CO2":
        g.add(atom(c + [-0.3 * s, 0], 0.17 * s, AMBER, op), atom(c + [0.3 * s, 0], 0.17 * s, AMBER, op), atom(c, 0.2 * s, CYAN, op))
    elif kind == "H2":
        g.add(atom(c + [-0.1 * s, 0], 0.12 * s, WHITE, op), atom(c + [0.1 * s, 0], 0.12 * s, WHITE, op))
    elif kind == "CH4":
        for d in ((-1, 1), (1, 1), (-1, -1), (1, -1)):
            g.add(atom(c + np.array(d) * 0.17 * s, 0.1 * s, WHITE, op))
        g.add(atom(c, 0.2 * s, CYAN, op))
    elif kind == "O2":
        g.add(atom(c + [-0.13 * s, 0], 0.17 * s, AMBER, op), atom(c + [0.13 * s, 0], 0.17 * s, AMBER, op))
    else:
        g.add(atom(c + [-0.2 * s, -0.13 * s], 0.1 * s, WHITE, op), atom(c + [0.2 * s, -0.13 * s], 0.1 * s, WHITE, op), atom(c, 0.17 * s, AMBER, op))
    return g


def along(P, s):
    for a, b in zip(P, P[1:]):
        a, b = np.array(a), np.array(b); d = np.linalg.norm(b - a)
        if s <= d:
            return a + (b - a) * s / d
        s -= d
    return np.array(P[-1])


def plen(P):
    return sum(np.linalg.norm(np.array(b) - np.array(a)) for a, b in zip(P, P[1:]))


PIPES = {  # name: (path, molecule, start time, colour)
    "co2": ([AIR + [0.75, 0], RX - [0.8, 0]], "CO2", 1.0, AMBER),
    "ice": ([ICE + [0.75, 0], EL - [0.8, 0]], "H2O", 1.6, CYAN),
    "h2": ([EL + [-0.35, 0.35], RX + [-0.35, -0.4]], "H2", 5.0, WHITE),
    "h2o": ([RX + [0.35, -0.4], EL + [0.35, 0.35]], "H2O", 6.0, CYAN),
    "ch4": ([RX + [0.8, 0], TK_M - [0.6, 0.2]], "CH4", 5.6, CYAN),
    "o2": ([EL + [0.8, 0], TK_O - [0.6, 0.2]], "O2", 10.0, AMBER),
}


class P184Sabatier(WonderLoop2):
    SUBJECT = "Chemistry"
    TOPIC = "Sabatier Reaction: Fuel from Mars Air"
    HOOK = ("The Sabatier reaction could make rocket fuel on Mars. Its thin air is 95% carbon dioxide; its ground holds "
            "ice. Split water into hydrogen and oxygen, then react the hydrogen with CO₂ over a hot catalyst: out comes "
            "methane and more water. Methane plus oxygen: a full tank for the trip home.")
    CAPS = [("Mars air is 95% CO₂, and there's ice underground", WHITE, 0.3, 4.7),
            ("CO₂ + 4 H₂ → methane + 2 water, over a hot catalyst", CYAN, 4.8, 9.6),
            ("split the water for oxygen: rocket fuel made on Mars", GREEN, 9.7, 99)]
    FACTS = [("Paul Sabatier won the 1912 Nobel Prize in Chemistry", WHITE),
             ("the reaction runs at around 300–400 °C on a nickel catalyst", AMBER),
             ("space stations use it to turn exhaled CO₂ back into water", CYAN)]

    def build(self):
        t = self.t
        boxes = [(AIR, 1.4, 1.1, "Mars air", WHITE, 0.2), (ICE, 1.4, 1.0, "ice → water", CYAN, 0.6),
                 (RX, 1.6, 0.8, "reactor", AMBER, 4.8), (EL, 1.6, 0.7, "splitter", WHITE, 5.0)]
        for c, w, h, name, col, st in boxes:
            self.reveal(VGroup(RoundedRectangle(corner_radius=0.12, width=w, height=h, stroke_color=col, stroke_width=3).move_to([*c, 0]),
                               L(name, 17, col, BOLD).move_to([c[0], c[1] + (h / 2 + 0.22) * (-1 if name == "splitter" else 1), 0])), st)
        for c, col, name, st in ((TK_M, CYAN, "methane", 5.6), (TK_O, AMBER, "oxygen", 10.0)):
            self.reveal(VGroup(RoundedRectangle(corner_radius=0.2, width=0.95, height=1.4, stroke_color=col, stroke_width=3).move_to([*c, 0]),
                               L(name, 17, col, BOLD).move_to([c[0], c[1] + 0.95, 0])), st)
        for key, (P, kind, st, col) in PIPES.items():
            self.reveal(VMobject(stroke_color=col, stroke_width=2.5, stroke_opacity=0.4).set_points_as_corners([[*p, 0] for p in P]), st - 0.3)
        self.reveal(M(r"\mathrm{CO_2 + 4H_2 \rightarrow CH_4 + 2H_2O}", 32, WHITE).move_to([-0.35, 1.75, 0]), 5.2)

        def scene():
            tt = t.get_value(); g = VGroup()
            # Mars air molecules drifting in their box, ice chunks
            for k in range(4):
                p = AIR + np.array([0.25 * np.sin(0.7 * tt + k * 1.7), 0.2 * np.cos(0.9 * tt + k * 2.3)])
                g.add(mol("CO2", p, stage(tt, 0.3 + 0.1 * k, 0.4), 0.6))
            for k in range(3):
                g.add(Square(0.28, stroke_width=0).set_fill(CYAN, 0.55 * stage(tt, 0.7, 0.4)).rotate(0.3 * k).move_to([ICE[0] - 0.4 + 0.4 * k, ICE[1] - 0.1, 0]))
            # molecules flowing through the pipes
            for key, (P, kind, st, col) in PIPES.items():
                k = stage(tt, st, 0.4)
                if k < 1e-3:
                    continue
                Ln = plen(P)
                for j in range(3):
                    s_ = ((tt - st) * 0.45 + j / 3 * Ln) % Ln
                    g.add(mol(kind, along(P, s_), k, 0.6))
            # reactor glow + splitter spark
            kr = stage(tt, 5.0, 0.5)
            g.add(RoundedRectangle(corner_radius=0.12, width=1.5, height=0.7, stroke_width=0).set_fill(AMBER, (0.18 + 0.08 * np.sin(4 * tt)) * kr).move_to([*RX, 0]))
            g.add(fo(L("400 °C", 16, AMBER).move_to([*RX, 0]), kr))
            ke = stage(tt, 5.0, 0.5)
            g.add(fo(L("electricity", 15, WHITE).move_to([*EL, 0]), ke))
            # tanks filling
            for c, col, st in ((TK_M, CYAN, 6.4), (TK_O, AMBER, 10.8)):
                f = 0.85 * stage(tt, st, 12.0)
                if f > 0.01:
                    h = 1.25 * f
                    g.add(Rectangle(width=0.8, height=h, stroke_width=0).set_fill(col, 0.75).move_to([c[0], c[1] - 0.62 + h / 2, 0]))
            kf = stage(tt, 11.0, 0.6)
            g.add(fo(L("rocket fuel!", 20, GREEN, BOLD).move_to([TK_M[0], -2.6, 0]), kf))
            return g
        self.add(fast_redraw(scene))
