import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template import *

C0 = np.array([0.95, 0.75]); RD = 1.7; BF = 0.86
X_IN = -3.7
RAYS = [(PINK, 1.331), (AMBER, 1.346), (GREEN, 1.36), (CYAN, 1.376)]   # spread exaggerated
EXIT_L = 2.4
T_IN, T_INSIDE, T_OUT = 1.6, 2.7, 4.3
D = 18.0


def refr(d, nrm, n1, n2):
    c = -nrm @ d; r = n1 / n2
    return r * d + (r * c - np.sqrt(1 - r * r * (1 - c * c))) * nrm


def trace(n):
    d = np.array([1.0, 0]); P1 = np.array([-np.sqrt(1 - BF ** 2), BF])
    d1 = refr(d, P1, 1, n); P2 = P1 + (-2 * P1 @ d1) * d1
    d2 = d1 - 2 * (d1 @ P2) * P2; P3 = P2 + (-2 * P2 @ d2) * d2
    d3 = refr(d2, -P3, n, 1)
    f = lambda p: np.array([*(C0 + RD * p), 0])
    return f(P1), f(P2), f(P3), np.array([*d3, 0])


TR = [trace(n) for _, n in RAYS]
P1 = TR[0][0]
START = np.array([X_IN, P1[1], 0])


def path_pts(i):
    a, b, c, d = TR[i]
    return [START, a, b, c, c + d * EXIT_L]


def partial(pts, s):
    """polyline up to arc length s (from start)."""
    out = [pts[0]]; acc = 0
    for a, b in zip(pts, pts[1:]):
        l = np.linalg.norm(b - a)
        if s <= acc + l:
            out.append(a + (b - a) * max(s - acc, 0) / l); return out
        out.append(b); acc += l
    return out


def seg_len(pts): return [np.linalg.norm(b - a) for a, b in zip(pts, pts[1:])]


class P090Rainbow(WonderLoop):
    SUBJECT = "Physics"
    TOPIC = "Rainbow"
    DURATION = D
    HOOK = ("Every rainbow is made of millions of tiny prisms. Sunlight enters a raindrop, bends, bounces off the "
            "back and bends again on the way out, and each colour leaves at its own angle: red at 42°, blue at 40°.")

    def build(self):
        t = self.t
        drop = Circle(RD, stroke_color=CYAN, stroke_width=3).set_fill(CYAN, 0.08).move_to([*C0, 0])
        self.draw(drop, 0.3, 1.0)
        self.reveal(T("raindrop", size=15, color=CYAN, opacity=0.85).move_to([*C0, 0] + UR * RD * 0.78 + UR * 0.3), 0.9)

        def rays():
            tt = t.get_value(); fk = self.kf(); g = VGroup()
            L_in = np.linalg.norm(P1 - START)
            a_in = np.clip((tt - T_IN) / (T_INSIDE - T_IN), 0, 1)
            if a_in > 0:
                ln = Line(START, START + (P1 - START) * a_in, stroke_color=WHITE, stroke_width=4.5)
                g.add(ln.copy().set_stroke(WHITE, 12, opacity=0.12 * fk), ln.set_stroke(opacity=fk))
            if tt < T_INSIDE: return g
            for i, (c, _) in enumerate(RAYS):
                pts = path_pts(i)[1:]
                ls = seg_len(pts)
                inside = ls[0] + ls[1]
                s = inside * np.clip((tt - T_INSIDE) / (T_OUT - T_INSIDE), 0, 1) + ls[2] * np.clip((tt - T_OUT) / 1.3, 0, 1)
                pp = partial(pts, s)
                if len(pp) < 2: continue
                ln = VMobject(stroke_color=c, stroke_width=3).set_points_as_corners(pp)
                g.add(ln.copy().set_stroke(c, 9, opacity=0.13 * fk), ln.set_stroke(opacity=0.95 * fk))
            return g
        self.add(always_redraw(rays))

        def pulses():
            tt = t.get_value(); fk = self.kf() * stage(tt, 6.4, 0.6); g = VGroup()
            if fk < 1e-3: return g
            for i, (c, _) in enumerate(RAYS):
                pts = path_pts(i); tot = sum(seg_len(pts))
                for ph in (0.0, 0.5):
                    u = ((tt - 6.4) / 2.6 + ph) % 1
                    p = partial(pts, u * tot)[-1]
                    col = WHITE if u * tot < np.linalg.norm(P1 - START) else c
                    g.add(Dot(p, radius=0.11, color=col).set_opacity(0.25 * fk), Dot(p, radius=0.05, color=col).set_opacity(fk))
            return g
        self.add(always_redraw(pulses))

        self.reveal(T("white sunlight", size=15, opacity=0.8).move_to(START + RIGHT * 1.0 + UP * 0.3), T_IN + 0.3)
        p2 = TR[0][1]; p3 = TR[0][2]
        self.reveal(T("bends", size=14, opacity=0.6).move_to(P1 + UP * 0.32 + LEFT * 0.15), T_INSIDE)
        self.reveal(T("reflects", size=14, opacity=0.6).move_to(p2 + RIGHT * 0.62), T_INSIDE + 0.9)
        self.reveal(T("bends again", size=14, opacity=0.6).move_to(p3 + DOWN * 0.3 + RIGHT * 0.85), T_OUT)

        # angle between the way the sunlight came from and each exiting colour
        def angles():
            tt = t.get_value(); g = VGroup(); fk = self.k(T_OUT + 1.5)
            if fk < 1e-3: return g
            c3 = TR[0][2]
            g.add(DashedLine(c3, c3 + LEFT * 2.3, dash_length=0.07, stroke_color=WHITE, stroke_width=1.5, stroke_opacity=0.45 * fk))
            for i, lab in ((0, "42°"), (3, "40°")):
                d = TR[i][3]; ang = np.arctan2(d[1], d[0])
                r = 1.25 if i == 0 else 1.75
                arc = Arc(radius=r, start_angle=PI, angle=ang + PI, arc_center=c3, stroke_color=RAYS[i][0], stroke_width=2.5)
                arc.set_stroke(opacity=fk)
                mid = PI + (ang + PI) / 2
                lp = c3 + (r + 0.32) * np.array([np.cos(mid), np.sin(mid), 0])
                g.add(arc, T(lab, size=15, color=RAYS[i][0], weight=MEDIUM).move_to(lp).set_opacity(fk))
            return g
        self.add(always_redraw(angles))

        self.reveal(T("sunlight splits into colours inside every drop", size=16, opacity=0.75).move_to([0, 3.07, 0]), T_INSIDE + 0.3)
        self.reveal(T("each colour leaves at its own angle, so red sits on the outside of the bow", size=14, opacity=0.7,
                      key={"red": PINK}).move_to([0, -3.1, 0]), T_OUT + 2.2)
        self.reveal(T("spread exaggerated for clarity", size=12, opacity=0.4).move_to([0, -3.5, 0]), T_OUT + 2.6)
