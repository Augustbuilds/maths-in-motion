import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template import *

SEQ = [27]
while SEQ[-1] != 1:
    n = SEQ[-1]; SEQ.append(n // 2 if n % 2 == 0 else 3 * n + 1)
NS = len(SEQ)                       # 112 values, 111 steps
MAXV = max(SEQ)                     # 9232
T_PLOT, PLOT = 3.4, 9.5
D = 18.0


def upto(t):
    return int(np.clip((t - T_PLOT) / PLOT, 0, 1) * (NS - 1))


class P040Collatz(WonderLoop):
    SUBJECT = "Maths"
    TOPIC = "Collatz Conjecture"
    DURATION = D
    HOOK = ("Take any number. Even? Halve it. Odd? Triple it and add 1. Start at 27 and it soars to 9,232 before "
            "crashing to 1 after 111 steps. Nobody has ever proved every number ends at 1.")

    def build(self):
        t = self.t
        ax = Axes(x_range=[0, 115, 20], y_range=[0, 10000, 2000], x_length=6.6, y_length=3.5,
                  axis_config=dict(stroke_color=WHITE, stroke_width=1.8, stroke_opacity=0.55, include_tip=False, include_ticks=False)).move_to([0.15, 0.9, 0])
        self.draw(ax.copy(), 0.3, 0.8)
        self.reveal(T("step →", size=14, opacity=0.5).move_to(ax.c2p(108, 0) + DOWN * 0.25), 1.0)
        self.reveal(T("value", size=14, opacity=0.5).move_to(ax.c2p(0, 10000) + UP * 0.2 + RIGHT * 0.2), 1.0)

        rules = VGroup(VGroup(T("even", size=17, color=CYAN, weight=MEDIUM), MathTex(r"\div 2", font_size=32, color=CYAN)).arrange(RIGHT, buff=0.15),
                       VGroup(T("odd", size=17, color=PINK, weight=MEDIUM), MathTex(r"\times 3 + 1", font_size=32, color=PINK)).arrange(RIGHT, buff=0.15)
                       ).arrange(RIGHT, buff=0.8).move_to([0, 3.05, 0])
        self.reveal(rules[0], 1.4); self.reveal(rules[1], 1.8)

        def plot():
            tt = t.get_value(); fk = self.kf(); k = upto(tt); g = VGroup()
            if tt < T_PLOT: return g
            pts = [ax.c2p(i, SEQ[i]) for i in range(k + 1)]
            if len(pts) > 1:
                ln = VMobject(stroke_color=GREEN, stroke_width=2.5).set_points_as_corners(pts)
                g.add(ln.copy().set_stroke(GREEN, 8, opacity=0.15 * fk), ln.set_stroke(opacity=0.9 * fk))
            for i in range(k + 1):
                c = CYAN if SEQ[i] % 2 == 0 else PINK
                g.add(Dot(pts[i], radius=0.035, color=c).set_opacity(fk))
            g.add(Dot(pts[-1], radius=0.09, color=WHITE).set_opacity(fk))
            return g
        self.add(always_redraw(plot))

        peak_i = SEQ.index(MAXV)
        t_peak = T_PLOT + PLOT * peak_i / (NS - 1)
        self.reveal(VGroup(T("peak", size=15, color=AMBER), MathTex("9232", font_size=30, color=AMBER)).arrange(RIGHT, buff=0.1)
                    .move_to(ax.c2p(peak_i, MAXV) + UP * 0.28 + LEFT * 0.6), t_peak)

        def ro():
            tt = t.get_value(); fk = self.k(T_PLOT); k = upto(tt); v = SEQ[k]
            col = GREEN if v == 1 else (CYAN if v % 2 == 0 else PINK)
            g = VGroup(VGroup(T("step", size=16, opacity=0.7), Integer(k, font_size=40, color=WHITE)).arrange(DOWN, buff=0.08),
                       VGroup(T("value", size=16, opacity=0.7), Integer(v, font_size=40, color=col)).arrange(DOWN, buff=0.08)
                       ).arrange(RIGHT, buff=1.0).move_to([0, -1.75, 0])
            return g.set_opacity(fk)
        self.add(always_redraw(ro))
        self.reveal(VGroup(T("start", size=16, opacity=0.6), MathTex("27", font_size=32, color=WHITE)).arrange(RIGHT, buff=0.1).move_to([-2.6, -1.75, 0]), T_PLOT - 0.4)
        self.reveal(T("reached 1 after 111 steps", size=18, color=GREEN, weight=MEDIUM).move_to([0, -2.6, 0]), T_PLOT + PLOT + 0.3)
        self.reveal(T("true for every number ever tested, still unproven", size=16, opacity=0.65).move_to([0, -3.2, 0]), T_PLOT + PLOT + 0.8)
