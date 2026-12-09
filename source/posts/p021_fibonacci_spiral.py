import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template import *

U = 0.48
SIZES = [1, 1, 2, 3, 5, 8]
COLS = [CYAN, PINK, AMBER]
D = 18.0


def layout():
    """squares + quarter arcs (clockwise spiral), in unit coords."""
    sq = []; arcs = []
    x0, y0, x1, y1 = 0, 0, 1, 1
    sq.append((0, 0, 1)); arcs.append(((1, 0), 1, PI))
    order = ["right", "down", "left", "up"]
    for n, s in enumerate(SIZES[1:]):
        d = order[n % 4]
        if d == "right":
            sq.append((x1, y0, s)); arcs.append(((x1, y0), s, PI / 2)); x1 += s
        elif d == "down":
            sq.append((x0, y0 - s, s)); arcs.append(((x0, y0), s, 0)); y0 -= s
        elif d == "left":
            sq.append((x0 - s, y0, s)); arcs.append(((x0, y1), s, -PI / 2)); x0 -= s
        else:
            sq.append((x0, y1, s)); arcs.append(((x1, y1), s, PI)); y1 += s
    return sq, arcs, (x0, y0, x1, y1)


SQ, ARCS, BOX = layout()
OFF = -np.array([(BOX[0] + BOX[2]) / 2, (BOX[1] + BOX[3]) / 2]) * U + np.array([0, 0.75])


def P(x, y): return np.array([x * U + OFF[0], y * U + OFF[1], 0])


class P021FibonacciSpiral(WonderLoop):
    SUBJECT = "Maths"
    TOPIC = "Fibonacci Spiral"
    DURATION = D
    HOOK = ("1, 1, 2, 3, 5, 8, 13: each number is the sum of the two before it. Turn them into squares and a "
            "spiral appears, the same one in shells, galaxies and sunflowers.")

    def build(self):
        for n, ((x, y, s), (c, r, a0)) in enumerate(zip(SQ, ARCS)):
            st = 0.4 + n * 0.95
            col = COLS[n % 3]
            box = Square(s * U, stroke_color=col, stroke_width=2.5, fill_color=col, fill_opacity=0.08)
            box.move_to(P(x + s / 2, y + s / 2))
            self.draw(box, st, 0.5)
            self.reveal(MathTex(str(s), font_size=min(22 + 5 * s, 60), color=col).set_opacity(0.85).move_to(P(x + s / 2, y + s / 2)), st + 0.2)
            arc = Arc(radius=r * U, start_angle=a0, angle=-PI / 2, arc_center=P(*c), stroke_color=GREEN, stroke_width=5)
            self.draw(VGroup(arc.copy().set_stroke(GREEN, 13, opacity=0.18), arc), st + 0.45, 0.6)

        seq = MathTex("1", ",", "1", ",", "2", ",", "3", ",", "5", ",", "8", ",", "13", r",\ \dots", font_size=38, color=WHITE)
        seq.move_to([0, -2.1, 0])
        for i in range(7):
            self.reveal(seq[2 * i], 0.6 + i * 0.95)
            if i < 6: self.reveal(seq[2 * i + 1], 0.6 + i * 0.95)
        self.reveal(seq[13], 7.4)
        rule = MathTex(r"F_n", "=", r"F_{n-1}", "+", r"F_{n-2}", font_size=38, color=WHITE)
        rule[0].set_color(GREEN)
        rule.move_to([-1.75, -3.0, 0])
        self.reveal(rule, 7.8)
        phi = MathTex(r"\tfrac{13}{8} \approx 1.618 = \varphi", font_size=38, color=AMBER).move_to([1.85, -3.0, 0])
        self.reveal(phi, 8.5)
        self.reveal(T("neighbour ratios approach the golden ratio", size=16, opacity=0.6).move_to([0, -3.55, 0]), 9.0)
