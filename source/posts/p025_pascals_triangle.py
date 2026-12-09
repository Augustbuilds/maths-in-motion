import os, sys
from math import comb
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template import *

ROWS = 9
TOP = np.array([0, 2.75, 0]); DX, DY = 0.62, 0.5
T_ROW = [0.4 + 0.55 * r for r in range(ROWS)]
T_ODD = 6.4
T_BIG = 9.5
BIG = 32
D = 19.0


def pos(r, k):
    return TOP + np.array([(k - r / 2) * DX, -r * DY, 0])


class P025PascalsTriangle(WonderLoop):
    SUBJECT = "Maths"
    TOPIC = "Pascal's Triangle"
    DURATION = D
    HOOK = ("Start with 1. Every number below is the sum of the two above it. Now colour only the odd numbers, "
            "and a famous fractal falls out: the Sierpinski triangle.")

    def build(self):
        t = self.t

        def small():
            tt = t.get_value(); fk = self.kf() * (1 - stage(tt, T_BIG, 0.8))
            odd_on = stage(tt, T_ODD, 0.8)
            g = VGroup()
            if fk < 1e-3: return g
            for r in range(ROWS):
                a = stage(tt, T_ROW[r], 0.5)
                if a < 1e-3: continue
                for k in range(r + 1):
                    v = comb(r, k); odd = v % 2 == 1
                    col = interpolate_color(ManimColor(WHITE), ManimColor(GREEN if odd else WHITE), odd_on)
                    bg_op = 0.28 * odd_on if odd else 0
                    hexa = RegularPolygon(6, radius=0.3, stroke_color=col, stroke_width=1.2, fill_color=GREEN, fill_opacity=bg_op * a * fk)
                    hexa.rotate(PI / 6).move_to(pos(r, k)).set_stroke(opacity=(0.5 if (odd or odd_on < 0.5) else 0.15) * a * fk)
                    num = MathTex(str(v), font_size=26 if v < 100 else 22, color=col)
                    num.move_to(pos(r, k)).set_opacity(a * fk * (1 - 0.7 * odd_on * (not odd)))
                    g.add(hexa, num)
            return g
        self.add(always_redraw(small))

        # "sum of the two above" example (row 5: 4 + 6 = 10)
        def example():
            tt = t.get_value(); a = self.k(T_ROW[5] + 0.2) * (1 - stage(tt, T_ODD, 0.4))
            if a < 1e-3: return VGroup()
            p1, p2, q = pos(4, 1), pos(4, 2), pos(5, 2)
            return VGroup(Arrow(p1, q, buff=0.2, stroke_width=3, color=AMBER, max_tip_length_to_length_ratio=0.3),
                          Arrow(p2, q, buff=0.2, stroke_width=3, color=AMBER, max_tip_length_to_length_ratio=0.3),
                          Circle(radius=0.28, stroke_color=AMBER, stroke_width=3).move_to(q)).set_opacity(a)
        self.add(always_redraw(example))

        def cap():
            tt = t.get_value(); fk = self.kf()
            msgs = [(T_ROW[5], T_ODD, "each number = the two above it added"),
                    (T_ODD, T_BIG, "now colour only the odd numbers"),
                    (T_BIG, D, "32 rows: the Sierpinski triangle appears")]
            g = VGroup()
            for s, e, m in msgs:
                o = stage(tt, s, 0.4) * (1 - stage(tt, e, 0.3))
                g.add(T(m, size=18, opacity=0.8).move_to([0, -2.35, 0]).set_opacity(0.8 * o * fk))
            return g
        self.add(always_redraw(cap))

        # big version: 32 rows, odd = green triangle cells
        def big():
            tt = t.get_value(); fk = self.kf(); g = VGroup()
            if tt < T_BIG: return g
            top = np.array([0, 2.85, 0]); h = 4.6 / BIG; w = h * 1.155
            for r in range(BIG):
                a = stage(tt, T_BIG + 0.05 * r, 0.3) * fk
                if a < 1e-3: continue
                for k in range(r + 1):
                    if comb(r, k) % 2:
                        p = top + np.array([(k - r / 2) * w, -r * h, 0])
                        g.add(Triangle(stroke_width=0, fill_color=GREEN, fill_opacity=0.9 * a).scale_to_fit_height(h * 0.98).move_to(p))
            return g
        self.add(always_redraw(big))

        eq = MathTex(r"\binom{n}{k}", "=", r"\binom{n-1}{k-1}", "+", r"\binom{n-1}{k}", font_size=36, color=WHITE)
        eq[0].set_color(GREEN)
        eq.move_to([0, -3.15, 0])
        self.reveal(eq, 5.4)
