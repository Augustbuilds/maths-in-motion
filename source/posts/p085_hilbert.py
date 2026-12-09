import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template import *

SIDE = 5.0
CEN = np.array([0, 0.35, 0])
ORDERS = [1, 2, 3, 4, 5, 6]
STARTS = [0.9, 2.5, 4.3, 6.3, 8.5, 10.9]
DRAWT = [1.0, 1.2, 1.4, 1.6, 1.8, 2.2]
D = 18.0
QCOL = [CYAN, GREEN, AMBER, PINK]


def d2xy(n, d):
    x = y = 0; s = 1; t = d
    while s < n:
        rx = 1 & (t // 2); ry = 1 & (t ^ rx)
        if ry == 0:
            if rx == 1:
                x, y = s - 1 - x, s - 1 - y
            x, y = y, x
        x += s * rx; y += s * ry; t //= 4; s *= 2
    return x, y


def curve_pts(order):
    n = 2 ** order
    pts = np.array([d2xy(n, d) for d in range(n * n)], float)
    pts = (pts + 0.5) / n * SIDE - SIDE / 2
    return np.c_[pts, np.zeros(len(pts))] + CEN


PTS = {o: curve_pts(o) for o in ORDERS}


class P085Hilbert(WonderLoop):
    SUBJECT = "Maths"
    TOPIC = "Hilbert Curve"
    DURATION = D
    HOOK = ("One unbroken line that never crosses itself, yet keep folding it and it passes through every point "
            "of a square. Mathematicians call it a space-filling curve. Its trick is used to store maps and images.")

    def build(self):
        t = self.t
        box = Square(SIDE, stroke_color=WHITE, stroke_width=1.5, stroke_opacity=0.3).move_to(CEN)
        self.draw(box, 0.2, 0.8)

        def curves():
            tt = t.get_value(); fk = self.kf(); g = VGroup()
            for j, o in enumerate(ORDERS):
                a = np.clip((tt - STARTS[j]) / DRAWT[j], 0, 1)
                if a <= 0: continue
                nxt = STARTS[j + 1] if j + 1 < len(ORDERS) else 1e9
                nd = DRAWT[j + 1] if j + 1 < len(ORDERS) else 0
                fade = (1 - 0.75 * stage(tt, nxt, 0.6)) * (1 - stage(tt, nxt + nd, 0.6))
                if fade < 1e-3: continue
                pts = PTS[o]; m = len(pts); q = m // 4
                upto = a * (m - 1)
                sw = [6, 5, 4, 3.2, 2.6, 2.0][j]
                for k in range(4):
                    lo = k * q; hi = min((k + 1) * q, m - 1) if k < 3 else m - 1
                    if upto <= lo: break
                    e = min(upto, hi)
                    ie = int(np.floor(e)); seg = list(pts[lo:ie + 1])
                    if e > ie: seg.append(pts[ie] + (pts[ie + 1] - pts[ie]) * (e - ie))
                    if k < 3 and e >= hi and hi + 1 < m: seg.append(pts[hi + 1] * 0.5 + pts[hi] * 0.5)
                    if k > 0: seg.insert(0, pts[lo - 1] * 0.5 + pts[lo] * 0.5)
                    if len(seg) < 2: continue
                    ln = VMobject(stroke_color=QCOL[k], stroke_width=sw).set_points_as_corners(seg)
                    g.add(ln.set_stroke(opacity=fade * fk))
                if a < 1:
                    g.add(Dot(pts[int(upto)], radius=0.06, color=WHITE).set_opacity(fk))
            return g
        self.add(always_redraw(curves))

        def cur_order(tt):
            j = 0
            for i, s in enumerate(STARTS):
                if tt >= s: j = i
            return j

        def ro():
            tt = t.get_value(); fk = self.k(STARTS[0]); j = cur_order(tt); o = ORDERS[j]
            n = 2 ** o
            L = (4 ** o - 1) / 2 ** o
            return VGroup(VGroup(T("order", size=15, opacity=0.7), Integer(o, font_size=36, color=GREEN)).arrange(RIGHT, buff=0.12),
                          VGroup(T("corners", size=15, opacity=0.7), Integer(n * n, font_size=36, color=WHITE)).arrange(RIGHT, buff=0.12),
                          VGroup(T("length", size=15, opacity=0.7), DecimalNumber(L, num_decimal_places=2, font_size=36, color=AMBER)).arrange(RIGHT, buff=0.12)
                          ).arrange(RIGHT, buff=0.6).move_to([0, -2.55, 0]).set_opacity(fk)
        self.add(always_redraw(ro))
        self.reveal(T("each fold: 4 copies of the last, joined end to end", size=16, opacity=0.75).move_to([0, 3.12, 0]), STARTS[1])
        eq = MathTex(r"\text{length}", "=", r"2^{n}", "-", r"2^{-n}", r"\;\to\;\infty", font_size=38, color=WHITE)
        eq[0].set_color(AMBER); eq[5].set_color(GREEN)
        eq.move_to([-1.0, -3.3, 0])
        self.reveal(eq, STARTS[-1] + DRAWT[-1] + 0.2)
        self.reveal(T("(square of side 1)", size=14, opacity=0.55).move_to([2.2, -3.3, 0]), STARTS[-1] + DRAWT[-1] + 0.5)
