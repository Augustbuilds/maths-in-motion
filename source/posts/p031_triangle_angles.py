import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template import *

A = np.array([-2.4, 0.35, 0]); B = np.array([2.5, 0.35, 0]); C0 = np.array([0.5, 2.85, 0])
Q = np.array([0.05, -1.45, 0])
RW = 0.62
T_MOVE, MOVE = 5.0, 2.2
T_SLIDE = 9.0
D = 18.0
COLS = [CYAN, PINK, AMBER]


def C_at(t):
    if t < T_SLIDE: return C0
    return C0 + RIGHT * 1.6 * np.sin(TAU * (t - T_SLIDE) / 7.0) * smooth01((t - T_SLIDE) / 0.8)


def ang(v): return np.arctan2(v[1], v[0])


def wedges(t):
    """(vertex, start, sweep) for alpha, beta, gamma."""
    C = C_at(t)
    aA0 = ang(B - A); aA1 = ang(C - A)
    aB0 = ang(C - B); aB1 = ang(A - B) % TAU
    aC0 = ang(A - C) % TAU; aC1 = ang(B - C) % TAU
    al = (aA1 - aA0) % TAU; be = (aB1 - aB0) % TAU; ga = (aC1 - aC0) % TAU
    return [(A, aA0, al), (B, aB0, be), (C, aC0, ga)]


def lerp_ang(a, b, s):
    d = (b - a + PI) % TAU - PI
    return a + d * s


class P031TriangleAngles(WonderLoop):
    SUBJECT = "Maths"
    TOPIC = "Angles of a Triangle"
    DURATION = D
    HOOK = ("Draw any triangle, tear off its three corners and line them up. They always make a perfectly "
            "straight line: 180°. Stretch the triangle however you like; the total never changes.")

    def build(self):
        t = self.t

        def tri():
            tt = t.get_value(); fk = self.kf(); a = stage(tt, 0.3, 1.0)
            p = Polygon(A, B, C_at(tt), stroke_color=WHITE, stroke_width=3.5, fill_color=WHITE, fill_opacity=0.05)
            ref = p.copy(); p.pointwise_become_partial(ref, 0, max(a, 1e-3))
            return p.set_stroke(opacity=fk * (1 if a > 1e-3 else 0)).set_fill(opacity=0.05 * fk * a)
        self.add(always_redraw(tri))

        line = DashedLine(Q + LEFT * 2.2, Q + RIGHT * 2.2, dash_length=0.08, stroke_color=WHITE, stroke_width=2, stroke_opacity=0.6)
        self.draw(line, T_MOVE - 0.8, 0.7)

        def pieces():
            tt = t.get_value(); fk = self.kf(); g = VGroup()
            W = wedges(tt)
            al, be, ga = W[0][2], W[1][2], W[2][2]
            targets = [be + ga, 0.0, be]              # start angles on the line for alpha, beta, gamma
            for i, ((v, s0, sw), c) in enumerate(zip(W, COLS)):
                a = self.k(1.6 + 0.4 * i, 0.5)
                if a < 1e-3: continue
                m = smooth01((tt - T_MOVE - 0.25 * i) / MOVE)
                # ghost at the vertex stays once moved
                ghost = Sector(radius=RW, angle=sw, start_angle=s0, arc_center=v, fill_color=c, fill_opacity=0.18 * a, stroke_width=0)
                g.add(ghost)
                cen = v * (1 - m) + Q * m
                st = lerp_ang(s0, targets[i], m)
                sec = Sector(radius=RW, angle=sw, start_angle=st, arc_center=cen, fill_color=c, fill_opacity=0.85 * a, stroke_width=0)
                g.add(sec)
            return g
        self.add(always_redraw(pieces))

        def labels():
            tt = t.get_value(); W = wedges(tt); g = VGroup()
            for (v, s0, sw), c, sym, st in zip(W, COLS, (r"\alpha", r"\beta", r"\gamma"), (2.0, 2.4, 2.8)):
                f = self.k(st)
                mid = s0 + sw / 2
                g.add(MathTex(sym, font_size=32, color=c).move_to(v + (RW + 0.28) * np.array([np.cos(mid), np.sin(mid), 0])).set_opacity(f))
            return g
        self.add(always_redraw(labels))

        self.reveal(MathTex(r"180^\circ", font_size=40, color=GREEN).move_to(Q + DOWN * 0.45), T_MOVE + MOVE + 0.8)
        self.reveal(T("a straight line", size=16, color=GREEN).move_to(Q + DOWN * 0.45 + RIGHT * 1.45), T_MOVE + MOVE + 1.1)

        def ro():
            tt = t.get_value(); fk = self.k(T_MOVE + MOVE + 1.5)
            W = wedges(tt); vals = [np.rad2deg(w[2]) for w in W]
            parts = [DecimalNumber(v, num_decimal_places=0, unit=r"^\circ", font_size=32, color=c) for v, c in zip(vals, COLS)]
            g = VGroup(parts[0], MathTex("+", font_size=32), parts[1], MathTex("+", font_size=32), parts[2],
                       MathTex(r"= 180^\circ", font_size=32, color=GREEN)).arrange(RIGHT, buff=0.14)
            return g.move_to([0, -2.55, 0]).set_opacity(fk)
        self.add(always_redraw(ro))
        eq = MathTex(r"\alpha", "+", r"\beta", "+", r"\gamma", "=", r"180^\circ", font_size=46, color=WHITE)
        for i, c in zip((0, 2, 4), COLS): eq[i].set_color(c)
        eq[6].set_color(GREEN)
        eq.move_to([0, -3.3, 0])
        self.reveal(eq, T_MOVE + MOVE + 1.5)
