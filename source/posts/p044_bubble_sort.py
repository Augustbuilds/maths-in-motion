import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template import *

N = 14
rng = np.random.default_rng(21)
VALS = rng.permutation(np.arange(1, N + 1))
BW = 0.42; X0 = -(N - 1) * BW / 2; YB = -1.05; HU = 0.26
T_SORT, STEP = 2.6, 0.13
D = 19.0

# precompute bubble sort steps: (order, i, swapped, sorted_from)
STEPS = []
order = list(range(N)); vals = list(VALS)
sorted_from = N
for end in range(N - 1, 0, -1):
    for i in range(end):
        sw = vals[i] > vals[i + 1]
        STEPS.append((list(order), i, sw, sorted_from))
        if sw:
            vals[i], vals[i + 1] = vals[i + 1], vals[i]; order[i], order[i + 1] = order[i + 1], order[i]
    sorted_from = end
FINAL = list(order)
NSTEP = len(STEPS)
SWAPS_UPTO = np.cumsum([s[2] for s in STEPS])


def state(t):
    k = (t - T_SORT) / STEP
    if k < 0: return None
    if k >= NSTEP: return "done"
    i = int(k); return i, k - i


class P044BubbleSort(WonderLoop):
    SUBJECT = "Computer Science"
    TOPIC = "Bubble Sort"
    DURATION = D
    HOOK = ("How does a computer put things in order? Bubble sort compares neighbours and swaps them if they're "
            "the wrong way round. The biggest values bubble to the end, one pass at a time.")

    def build(self):
        t = self.t

        def bars():
            tt = t.get_value(); fk = self.kf(); st = state(tt); g = VGroup()
            if st is None:
                pos = {bar: idx for idx, bar in enumerate(range(N))}; hl = (); srt = N
            elif st == "done":
                pos = {bar: idx for idx, bar in enumerate(FINAL)}; hl = (); srt = 0
            else:
                i, fr = st; order_, j, sw, srt = STEPS[i]
                pos = {bar: float(idx) for idx, bar in enumerate(order_)}
                if sw:
                    a, b = order_[j], order_[j + 1]; m = smooth01(fr * 1.4)
                    pos[a] = j + m; pos[b] = j + 1 - m
                hl = (order_[j], order_[j + 1])
            for bar in range(N):
                a = stage(tt, 0.3 + 0.07 * bar, 0.4) * fk
                if a < 1e-3: continue
                v = VALS[bar]; x = X0 + pos[bar] * BW
                col = interpolate_color(ManimColor(CYAN), ManimColor(PINK), (v - 1) / (N - 1))
                if bar in hl: col = AMBER
                if pos[bar] >= srt - 1e-6 or (st == "done"): col = GREEN
                r = Rectangle(width=BW * 0.8, height=v * HU, stroke_width=0, fill_color=col, fill_opacity=0.92 * a)
                g.add(r.move_to([x, YB, 0], aligned_edge=DOWN))
            return g
        self.add(always_redraw(bars))

        def ro():
            tt = t.get_value(); fk = self.k(T_SORT); st = state(tt)
            k = NSTEP if st == "done" else (0 if st is None else st[0] + 1)
            sw = int(SWAPS_UPTO[k - 1]) if k > 0 else 0
            g = VGroup(VGroup(T("comparisons", size=15, color=AMBER), Integer(k, font_size=34, color=AMBER)).arrange(DOWN, buff=0.06),
                       VGroup(T("swaps", size=15, color=PINK), Integer(sw, font_size=34, color=PINK)).arrange(DOWN, buff=0.06)
                       ).arrange(RIGHT, buff=1.0).move_to([0, -1.85, 0])
            return g.set_opacity(fk)
        self.add(always_redraw(ro))
        self.reveal(legend((AMBER, "comparing"), (GREEN, "in its final place"), size=15).move_to([0, 3.05, 0]), 2.2)
        self.reveal(T("compare neighbours · swap if the left one is bigger · repeat", size=16, opacity=0.7).move_to([0, -2.6, 0]), 2.6)
        eq = MathTex(r"\text{comparisons}", "=", r"\frac{n(n-1)}{2}", "=", "91", font_size=36, color=WHITE)
        eq[4].set_color(GREEN)
        eq.move_to([0, -3.35, 0])
        self.reveal(eq, T_SORT + NSTEP * STEP + 0.3)
