import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template import *

N, TARGET = 1000, 737
X0, X1, YB = -3.4, 3.4, 1.95
YZ = 0.45
T0, DT = 2.6, 1.05
D = 19.0

STEPS = []
lo, hi = 1, N
while True:
    mid = (lo + hi) // 2
    res = "found" if mid == TARGET else ("too low" if mid < TARGET else "too high")
    STEPS.append((lo, hi, mid, res))
    if res == "found": break
    if res == "too low": lo = mid + 1
    else: hi = mid - 1
NS = len(STEPS)


def xmap(v, lo=1, hi=N, x0=X0, x1=X1):
    return x0 + (v - lo) / (hi - lo + 1e-9) * (x1 - x0)


def cur(t):
    k = int((t - T0) / DT)
    return int(np.clip(k, -1, NS - 1))


class P077BinarySearch(WonderLoop):
    SUBJECT = "Computer Science"
    TOPIC = "Binary Search"
    DURATION = D
    HOOK = ("I'm thinking of a number from 1 to 1,000. Always guess the middle, and each answer throws away half "
            "the options. You'll find it in 10 guesses or fewer, every single time.")

    def build(self):
        t = self.t
        self.draw(Rectangle(width=X1 - X0, height=0.32, stroke_color=WHITE, stroke_width=1.5, stroke_opacity=0.5).move_to([(X0 + X1) / 2, YB, 0]), 0.3, 0.8)
        self.reveal(VGroup(T("1", size=14, opacity=0.6).move_to([X0, YB - 0.35, 0]), T("1,000", size=14, opacity=0.6).move_to([X1, YB - 0.35, 0])), 0.8)
        self.reveal(VGroup(T("secret number:", size=16, opacity=0.7), Integer(TARGET, font_size=34, color=AMBER)).arrange(RIGHT, buff=0.15).move_to([0, 2.95, 0]), 1.2)

        def bar():
            tt = t.get_value(); fk = self.k(1.0); k = cur(tt); g = VGroup()
            lo, hi = (1, N) if k < 0 else STEPS[k][:2]
            g.add(Rectangle(width=max(xmap(hi + 1) - xmap(lo), 0.02), height=0.3, stroke_width=0, fill_color=GREEN, fill_opacity=0.55 * fk)
                  .move_to([(xmap(lo) + xmap(hi + 1)) / 2, YB, 0]))
            if k >= 0:
                m = STEPS[k][2]
                g.add(Line([xmap(m), YB - 0.25, 0], [xmap(m), YB + 0.25, 0], stroke_color=WHITE, stroke_width=4, stroke_opacity=fk))
            g.add(Line([xmap(TARGET), YB - 0.2, 0], [xmap(TARGET), YB + 0.2, 0], stroke_color=AMBER, stroke_width=2, stroke_opacity=0.8 * fk))
            # zoomed view of the current range
            if k >= 0:
                lo, hi, m, res = STEPS[k]
                g.add(DashedLine([xmap(lo), YB - 0.17, 0], [X0, YZ + 0.17, 0], dash_length=0.05, stroke_color=WHITE, stroke_width=1, stroke_opacity=0.3 * fk),
                      DashedLine([xmap(hi + 1), YB - 0.17, 0], [X1, YZ + 0.17, 0], dash_length=0.05, stroke_color=WHITE, stroke_width=1, stroke_opacity=0.3 * fk))
                g.add(Rectangle(width=X1 - X0, height=0.32, stroke_width=0, fill_color=GREEN, fill_opacity=0.35 * fk).move_to([(X0 + X1) / 2, YZ, 0]))
                zm = xmap(m + 0.5, lo, hi + 1)
                g.add(Line([zm, YZ - 0.3, 0], [zm, YZ + 0.3, 0], stroke_color=WHITE, stroke_width=4, stroke_opacity=fk),
                      T(f"{lo:,}", size=13, opacity=0.6).move_to([X0, YZ - 0.35, 0]).set_opacity(0.6 * fk), T(f"{hi:,}", size=13, opacity=0.6).move_to([X1, YZ - 0.35, 0]).set_opacity(0.6 * fk))
                zt = xmap(TARGET + 0.5, lo, hi + 1)
                g.add(Line([zt, YZ - 0.2, 0], [zt, YZ + 0.2, 0], stroke_color=AMBER, stroke_width=3, stroke_opacity=fk))
            return g
        self.add(always_redraw(bar))
        self.reveal(T("zoomed in on what's left", size=13, opacity=0.5).move_to([0, YZ + 0.42, 0]), T0 + 0.3)

        def log():
            tt = t.get_value(); fk = self.kf(); k = cur(tt); g = VGroup()
            for i in range(k + 1):
                lo, hi, m, res = STEPS[i]
                col = GREEN if res == "found" else (CYAN if res == "too low" else PINK)
                row = VGroup(T(f"#{i + 1}", size=14, opacity=0.5), T(f"{m}", size=18, weight=MEDIUM), T(res, size=14, color=col)).arrange(RIGHT, buff=0.15)
                g.add(row)
            if len(g) == 0: return g
            g.arrange_in_grid(rows=5, cols=2, buff=(0.8, 0.12), flow_order="dr", col_alignments="ll")
            return g.move_to([0, -1.35, 0]).set_opacity(fk)
        self.add(always_redraw(log))
        self.reveal(T(f"found in {NS} guesses", size=20, color=GREEN, weight=BOLD).move_to([0, -2.85, 0]), T0 + NS * DT + 0.2)
        eq = MathTex(r"\log_2 1000", r"\approx", "10", font_size=34, color=WHITE)
        eq[2].set_color(GREEN)
        eq.move_to([0, -3.45, 0])
        self.reveal(eq, T0 + NS * DT + 0.6)
