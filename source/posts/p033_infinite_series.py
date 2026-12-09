import os, sys
from fractions import Fraction
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template import *

SQ = 3.5
C0 = np.array([-1.2, 0.6, 0])
NP = 12
T0, DT = 1.5, 0.85
COLS = [CYAN, PINK, AMBER]
D = 18.0


def pieces():
    x0, y0, x1, y1 = -SQ / 2, -SQ / 2, SQ / 2, SQ / 2
    out = []
    for k in range(NP):
        if k % 2 == 0:
            xm = (x0 + x1) / 2; out.append((x0, y0, xm, y1)); x0 = xm
        else:
            ym = (y0 + y1) / 2; out.append((x0, ym, x1, y1)); y1 = ym
    return out


PIECES = pieces()


class P033InfiniteSeries(WonderLoop):
    SUBJECT = "Maths"
    TOPIC = "Infinite Series"
    DURATION = D
    HOOK = ("Add a half, then a quarter, then an eighth… forever. Infinitely many pieces, but the total never "
            "goes past 1. You can see it: they fill one square exactly.")

    def build(self):
        t = self.t
        outline = Square(SQ, stroke_color=WHITE, stroke_width=2.5, stroke_opacity=0.7).move_to(C0)
        self.draw(outline, 0.3, 0.9)
        self.reveal(T("1 whole", size=16, opacity=0.6).move_to(C0 + UP * (SQ / 2 + 0.3)), 0.8)
        for k, (x0, y0, x1, y1) in enumerate(PIECES):
            st = T0 + k * DT * (0.85 ** k) * 1.6 if k > 3 else T0 + k * DT
            col = COLS[k % 3]
            r = Rectangle(width=(x1 - x0) * 0.985, height=(y1 - y0) * 0.985, stroke_width=0, fill_color=col, fill_opacity=0.85)
            r.move_to(C0 + np.array([(x0 + x1) / 2, (y0 + y1) / 2, 0]))
            self.reveal(r, st, 0.5)
            if k < 5:
                lab = MathTex(rf"\tfrac{{1}}{{{2 ** (k + 1)}}}", font_size=max(44 - 7 * k, 22), color=BLACK)
                self.reveal(lab.move_to(r.get_center()), st + 0.25)

        def ro():
            tt = t.get_value(); fk = self.k(T0)
            n = 0
            for k in range(NP):
                st = T0 + k * DT * (0.85 ** k) * 1.6 if k > 3 else T0 + k * DT
                if tt >= st + 0.2: n = k + 1
            s = 1 - 0.5 ** n
            terms = " + ".join([rf"\tfrac{{1}}{{{2 ** (k + 1)}}}" for k in range(min(n, 4))]) + (r" + \cdots" if n > 4 else "")
            g = VGroup(T("running total", size=16, opacity=0.7), DecimalNumber(s, num_decimal_places=6, font_size=40, color=GREEN),
                       T(f"{n} pieces", size=16, opacity=0.6)).arrange(DOWN, buff=0.12)
            return g.move_to([2.5, 0.6, 0]).set_opacity(fk)
        self.add(always_redraw(ro))

        fin = T0 + (NP - 1) * DT * (0.85 ** (NP - 1)) * 1.6 + 0.8
        glow = Square(SQ, stroke_color=GREEN, stroke_width=5).move_to(C0)
        self.draw(VGroup(glow.copy().set_stroke(GREEN, 14, opacity=0.2), glow), fin, 0.9)
        eq = MathTex(r"\tfrac{1}{2}", "+", r"\tfrac{1}{4}", "+", r"\tfrac{1}{8}", "+", r"\tfrac{1}{16}", r"+\cdots", "=", "1", font_size=46, color=WHITE)
        eq[0].set_color(CYAN); eq[2].set_color(PINK); eq[4].set_color(AMBER); eq[6].set_color(CYAN); eq[9].set_color(GREEN)
        eq.move_to([0, -2.35, 0])
        self.reveal(eq, fin + 0.4)
        self.reveal(T("infinitely many pieces, one finite total", size=17, opacity=0.65).move_to([0, -3.2, 0]), fin + 0.9)
