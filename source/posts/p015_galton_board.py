import os, sys
from math import comb
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template import *

ROWS = 10
DX = 0.38                    # peg spacing = bin width
TOP_Y = 2.95                 # release point
ROW_Y0, DY = 2.65, 0.19      # first peg row, row spacing
BIN_TOP = ROW_Y0 - ROWS * DY - 0.05
BIN_BOT = -2.15
BALL = 0.068
NB = 150
REL0, REL_GAP = 2.2, 0.058   # release times
ROW_T = 0.11                 # seconds per row
D = 19.0

rng = np.random.default_rng(11)
STEPS = rng.integers(0, 2, (NB, ROWS))
BIN = STEPS.sum(axis=1)                       # 0..10
STACK = np.zeros(NB, int); _cnt = np.zeros(ROWS + 1, int)
for i in range(NB):
    STACK[i] = _cnt[BIN[i]]; _cnt[BIN[i]] += 1


def bin_x(b):
    return (b - ROWS / 2) * DX


def rest_pos(i):
    b = BIN[i]; s = STACK[i]
    col = s % 2; row = s // 2
    return np.array([bin_x(b) + (col - 0.5) * BALL * 2.05, BIN_BOT + BALL + row * BALL * 2.0, 0])


def ball_pos(i, t):
    t0 = REL0 + i * REL_GAP
    if t < t0: return None
    tau = t - t0
    # through the pegs
    if tau < ROWS * ROW_T:
        r = int(tau / ROW_T); fr = tau / ROW_T - r
        R = STEPS[i, :r].sum()
        x0 = (R - r / 2) * DX
        x1 = (R + STEPS[i, r] - (r + 1) / 2) * DX
        y0 = ROW_Y0 - r * DY + 0.12; y1 = y0 - DY
        x = x0 + (x1 - x0) * smooth01(fr)
        y = y0 + (y1 - y0) * fr + 0.06 * np.sin(PI * fr)
        if r == 0: y = TOP_Y + (y1 - TOP_Y) * fr
        return np.array([x, y, 0])
    # fall into its bin
    tau2 = tau - ROWS * ROW_T
    start = np.array([bin_x(BIN[i]), ROW_Y0 - ROWS * DY + 0.12, 0])
    end = rest_pos(i)
    fall = 0.45
    a = min(tau2 / fall, 1)
    return start + (end - start) * a ** 2


class P015GaltonBoard(WonderLoop):
    SUBJECT = "Maths"
    TOPIC = "Galton Board"
    DURATION = D
    HOOK = ("Every ball bounces left or right at random. You can't predict a single one, yet together they "
            "always build the same shape: the bell curve. Order hiding inside chaos.")

    def build(self):
        t = self.t
        pegs = VGroup()
        for r in range(ROWS):
            for j in range(r + 1):
                pegs.add(Dot([(j - r / 2) * DX, ROW_Y0 - r * DY, 0], radius=0.028, color=WHITE))
        for r in range(ROWS):
            row = VGroup(*[p for p in pegs if abs(p.get_y() - (ROW_Y0 - r * DY)) < 1e-6])
            self.reveal(row.set_opacity(0.7), 0.2 + 0.07 * r, 0.4)
        walls = VGroup(*[Line([bin_x(b) - DX / 2, BIN_TOP, 0], [bin_x(b) - DX / 2, BIN_BOT, 0])
                         for b in range(ROWS + 2)]).set_stroke(WHITE, 1.5, opacity=0.35)
        floor = Line([bin_x(0) - DX / 2, BIN_BOT, 0], [bin_x(ROWS) + DX / 2, BIN_BOT, 0], stroke_color=WHITE,
                     stroke_width=2.5, stroke_opacity=0.7)
        self.draw(VGroup(walls, floor), 1.1, 0.8)

        def balls():
            tt = t.get_value(); f = self.kf()
            g = VGroup()
            for i in range(NB):
                p = ball_pos(i, tt)
                if p is None: break
                settled = tt - (REL0 + i * REL_GAP) > ROWS * ROW_T + 0.45
                g.add(Dot(p, radius=BALL * 0.92, color=CYAN if settled else AMBER).set_opacity(f))
            return g
        self.add(always_redraw(balls))

        # expected shape (binomial) as a smooth green curve over the bins
        h = lambda b: BIN_BOT + (NB * comb(ROWS, b) / 2 ** ROWS) / 2 * BALL * 2.0 + 0.05
        pts = [[bin_x(b), h(b), 0] for b in range(ROWS + 1)]
        curve = VMobject(stroke_color=GREEN, stroke_width=5).set_points_smoothly(pts)
        t_done = REL0 + NB * REL_GAP + ROWS * ROW_T + 0.6
        self.draw(VGroup(curve.copy().set_stroke(GREEN, 14, opacity=0.18), curve), t_done, 1.2)
        self.reveal(T("bell curve", size=18, color=GREEN, weight=MEDIUM).move_to([bin_x(ROWS) - 0.1, h(ROWS - 2) + 0.9, 0]), t_done + 0.6)

        self.reveal(VGroup(T("each peg:", size=16, opacity=0.65), T("50 / 50 left or right", size=16, opacity=0.65))
                    .arrange(DOWN, aligned_edge=LEFT, buff=0.08).move_to([-2.75, 2.2, 0]), 2.0)
        leg = VGroup(VGroup(Dot(radius=0.06, color=AMBER), T("falling", size=16, color=AMBER)).arrange(RIGHT, buff=0.1),
                     VGroup(Dot(radius=0.06, color=CYAN), T("landed", size=16, color=CYAN)).arrange(RIGHT, buff=0.1)
                     ).arrange(DOWN, aligned_edge=LEFT, buff=0.14).move_to([2.75, 2.0, 0])
        self.reveal(leg, 2.4)

        form = MathTex(r"P(k)", "=", r"\binom{10}{k}", r"\frac{1}{2^{10}}", font_size=40, color=WHITE)
        form[0].set_color(GREEN)
        form.move_to([0, -2.85, 0])
        self.reveal(form, t_done + 1.2)
        self.reveal(T("k = number of bounces to the right", size=16, opacity=0.6).move_to([0, -3.45, 0]), t_done + 1.6)
