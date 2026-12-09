import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template import *

N = 6
S = 0.5
ORG = np.array([-3.35, -1.55, 0])      # bottom-left of the grid
COLS = [CYAN, PINK, AMBER]
T_LAYER = [1.0 + 1.25 * k for k in range(N)]
D = 17.0


def layer_cells(k):   # layer k (1-based) = an L of 2k-1 cells
    cells = [(k - 1, j) for j in range(k)] + [(i, k - 1) for i in range(k - 1)]
    return cells


class P014OddSquares(WonderLoop):
    SUBJECT = "Maths"
    TOPIC = "Odd Numbers & Squares"
    DURATION = D
    HOOK = ("Add up odd numbers: 1, then 1+3, then 1+3+5… You always land on a perfect square. "
            "The picture shows why: every odd number is an L that wraps the square one size bigger.")

    def build(self):
        t = self.t
        for k in range(1, N + 1):
            col = COLS[(k - 1) % 3]
            cells = VGroup()
            for n, (i, j) in enumerate(layer_cells(k)):
                sq = Square(S * 0.9, stroke_width=0, fill_color=col, fill_opacity=0.9)
                sq.move_to(ORG + np.array([(i + 0.5) * S, (j + 0.5) * S, 0]))
                self.reveal(sq, T_LAYER[k - 1] + 0.05 * n, 0.4)
            # running sum line
            terms = " + ".join(str(2 * m - 1) for m in range(1, k + 1))
            line = MathTex(terms, "=", f"{k * k}", "=", f"{k}^2", font_size=26, color=WHITE)
            line[0].set_color(col if k == 1 else WHITE)
            line[2].set_color(WHITE); line[4].set_color(GREEN)
            line.move_to([0.0, 1.2 - 0.53 * (k - 1), 0], aligned_edge=LEFT)
            self.reveal(line, T_LAYER[k - 1] + 0.3)
        outline = Square(N * S, stroke_color=GREEN, stroke_width=4).move_to(ORG + np.array([N * S / 2, N * S / 2, 0]))
        self.draw(outline, T_LAYER[-1] + 1.0, 1.0)
        self.reveal(T("each new L is the next odd number", size=17, opacity=0.65).move_to([-1.85, -2.05, 0]), 3.3)

        form = MathTex(r"1 + 3 + 5 + \cdots + (2n-1)", "=", r"n^2", font_size=46, color=WHITE)
        form[2].set_color(GREEN)
        form.move_to([0, -3.0, 0])
        self.reveal(form, T_LAYER[-1] + 1.6)
