import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template import *

PHI = (1 + np.sqrt(5)) / 2
NLV = 22
COLS = [CYAN, PINK, AMBER]
SC0 = 3.95                   # screen units per rectangle-height unit (rect = PHI x 1)
O = np.array([0, 0.75, 0])
T_CUT, CUT = 1.4, 0.75
T_ZOOM = T_CUT + 8 * CUT + 0.8
D = 19.0


def build_levels():
    x0, y0, x1, y1 = 0.0, 0.0, PHI, 1.0
    sq = []; arcs = []
    for k in range(NLV):
        m = k % 4
        if m == 0:
            s = y1 - y0; sq.append((x0, y0, s)); arcs.append(((x0 + s, y0), s, PI)); x0 += s
        elif m == 1:
            s = x1 - x0; sq.append((x0, y1 - s, s)); arcs.append(((x0, y1 - s), s, PI / 2)); y1 -= s
        elif m == 2:
            s = y1 - y0; sq.append((x1 - s, y0, s)); arcs.append(((x1 - s, y1), s, 0)); x1 -= s
        else:
            s = x1 - x0; sq.append((x0, y0, s)); arcs.append(((x0 + s, y0 + s), s, -PI / 2)); y0 += s
    return sq, arcs, np.array([(x0 + x1) / 2, (y0 + y1) / 2])


SQ, ARCS, LIM = build_levels()
MID = np.array([PHI / 2, 0.5])


def xf(t):
    """screen transform: scale + anchor. Before zoom: rectangle centred. Zoom: magnify about the spiral's eye."""
    z = max(t - T_ZOOM, 0)
    s = SC0 * PHI ** (z * 0.55)
    m = smooth01(z / 1.5)
    anchor = MID * (1 - m) + LIM * m
    return s, anchor


def S(p, t):
    s, a = xf(t)
    return O + np.array([(p[0] - a[0]) * s, (p[1] - a[1]) * s, 0])


class P062GoldenRatio(WonderLoop):
    SUBJECT = "Maths"
    TOPIC = "Golden Ratio"
    DURATION = D
    HOOK = ("Cut a square off a golden rectangle and what's left is… another golden rectangle. Forever. Zoom in "
            "and it never changes. That ratio, 1.618, is φ, the golden ratio.")

    def build(self):
        t = self.t

        def scene():
            tt = t.get_value(); fk = self.kf(); g = VGroup()
            s, _ = xf(tt)
            a0 = self.k(0.3)
            outer = Polygon(S((0, 0), tt), S((PHI, 0), tt), S((PHI, 1), tt), S((0, 1), tt), stroke_color=WHITE, stroke_width=3, stroke_opacity=0.8 * a0 * (1 - stage(tt, T_ZOOM, 0.6)))
            g.add(outer)
            for k, ((x, y, sz), (c, r, a_st)) in enumerate(zip(SQ, ARCS)):
                st = T_CUT + k * CUT if k < 8 else T_ZOOM + (k - 8) * 0.25
                f = self.k(st, 0.5)
                if f < 1e-3 or sz * s < 0.02 or sz * s > 9: continue
                col = COLS[k % 3]
                g.add(Polygon(S((x, y), tt), S((x + sz, y), tt), S((x + sz, y + sz), tt), S((x, y + sz), tt),
                              stroke_color=col, stroke_width=2.5, stroke_opacity=f, fill_color=col, fill_opacity=0.1 * f * (1 if sz * s < 3 else 0)))
                arc = Arc(radius=r * s, start_angle=a_st, angle=-PI / 2 * stage(tt, st + 0.2, 0.5), arc_center=S(c, tt),
                          stroke_color=GREEN, stroke_width=4, stroke_opacity=fk)
                g.add(arc.copy().set_stroke(GREEN, 11, opacity=0.16 * fk), arc)
            return g
        self.add(always_redraw(scene))

        def ro():
            tt = t.get_value(); fk = self.k(T_CUT + 1.0)
            return VGroup(T("long side ÷ short side", size=15, opacity=0.7), MathTex(r"= 1.618\ldots = \varphi", font_size=36, color=GREEN)).arrange(RIGHT, buff=0.15) \
                .move_to([0, -2.35, 0]).set_opacity(fk)
        self.add(always_redraw(ro))
        self.reveal(T("cut off a square: the rest is the same shape again", size=16, opacity=0.8).move_to([0, 3.05, 0]), T_CUT + 0.5)
        self.reveal(T("zooming in forever: it never changes", size=16, color=GREEN).move_to([0, -1.75, 0]), T_ZOOM + 0.6)
        eq = MathTex(r"\varphi", "=", r"\frac{1+\sqrt{5}}{2}", font_size=42, color=WHITE)
        eq[0].set_color(GREEN)
        eq.move_to([0, -3.2, 0])
        self.reveal(eq, T_CUT + 4.0)
