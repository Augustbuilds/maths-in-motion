import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template import *

SIDE = 3.8
CEN = np.array([0, 0.62, 0])
T_LV = [2.4, 4.4, 6.4, 8.4]         # level 0->1, 1->2, 2->3, 3->4
MORPH = 1.3
D = 18.0


def base_tri():
    h = SIDE * np.sqrt(3) / 2
    pts = [np.array([-SIDE / 2, -h / 3]), np.array([0, 2 * h / 3]), np.array([SIDE / 2, -h / 3])]   # clockwise
    return pts


def refine(pts, bump=1.0):
    out = []
    n = len(pts)
    for i in range(n):
        p, q = pts[i], pts[(i + 1) % n]
        a = p + (q - p) / 3; b = p + 2 * (q - p) / 3
        d = b - a
        rot = np.array([d[0] * 0.5 - d[1] * np.sqrt(3) / 2, d[0] * np.sqrt(3) / 2 + d[1] * 0.5])   # +60° (outward)
        apex = a + rot
        mid = (a + b) / 2
        out += [p, a, mid + (apex - mid) * bump, b]
    return out


LEVELS = [base_tri()]
for _ in range(4):
    LEVELS.append(refine(LEVELS[-1]))


def shape_at(t):
    lv = 0
    for i, st in enumerate(T_LV):
        if t >= st: lv = i + 1
    if lv == 0: return LEVELS[0], 0
    m = smooth01((t - T_LV[lv - 1]) / MORPH)
    return refine(LEVELS[lv - 1], m), lv


class P036KochSnowflake(WonderLoop):
    SUBJECT = "Maths"
    TOPIC = "Koch Snowflake"
    DURATION = D
    HOOK = ("Add a small triangle to the middle of every edge. Repeat forever. The border becomes infinitely "
            "long, yet the snowflake never takes up more than a small, fixed area.")

    def build(self):
        t = self.t

        def flake():
            tt = t.get_value(); fk = self.kf(); a = stage(tt, 0.3, 1.2)
            pts, lv = shape_at(tt)
            P = [CEN + np.array([p[0], p[1], 0]) for p in pts]
            poly = Polygon(*P, stroke_color=GREEN, stroke_width=3.5 if lv < 3 else 2.5, fill_color=GREEN, fill_opacity=0.08)
            if a < 1:
                ref = poly.copy(); poly.pointwise_become_partial(ref, 0, max(a, 1e-3))
            glow = poly.copy().set_stroke(GREEN, 11, opacity=0.16 * fk).set_fill(opacity=0)
            return VGroup(glow, poly.set_stroke(opacity=fk * (1 if a > 1e-3 else 0)).set_fill(opacity=0.08 * fk * a))
        self.add(always_redraw(flake))

        def ro():
            tt = t.get_value(); fk = self.k(1.6); _, lv = shape_at(tt)
            g = VGroup(
                VGroup(T("step", size=16, opacity=0.7), Integer(lv, font_size=36, color=WHITE)).arrange(DOWN, buff=0.08),
                VGroup(T("edges", size=16, color=CYAN), Integer(3 * 4 ** lv, font_size=36, color=CYAN)).arrange(DOWN, buff=0.08),
                VGroup(T("perimeter", size=16, color=PINK), DecimalNumber(3 * (4 / 3) ** lv, num_decimal_places=2, font_size=36, color=PINK)).arrange(DOWN, buff=0.08),
                VGroup(T("area", size=16, color=AMBER), DecimalNumber(1 + 0.6 * (1 - (4 / 9) ** lv), num_decimal_places=3, font_size=36, color=AMBER)).arrange(DOWN, buff=0.08),
            ).arrange(RIGHT, buff=0.55).move_to([0, -2.1, 0])
            return g.set_opacity(fk)
        self.add(always_redraw(ro))
        self.reveal(T("every edge → 4 edges, each ⅓ as long", size=17, opacity=0.75).move_to([0, 3.05, 0]), 2.4)
        eq = MathTex(r"\text{perimeter} \times \tfrac{4}{3}\ \text{each step} \to \infty", r"\qquad", r"\text{area} \to 1.6", font_size=32, color=WHITE)
        eq[0].set_color(PINK); eq[2].set_color(AMBER)
        eq.move_to([0, -3.2, 0])
        self.reveal(eq, T_LV[-1] + 1.8)
