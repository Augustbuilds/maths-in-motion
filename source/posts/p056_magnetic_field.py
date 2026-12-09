import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template import *

C0 = np.array([0, 0.7]); HL = 1.15               # magnet half length
QN = C0 + np.array([HL - 0.2, 0]); QS = C0 - np.array([HL - 0.2, 0])
BOUND = (-3.9, 3.9, -1.9, 3.2)
D = 18.0


def field(p):
    a = p - QN; b = p - QS
    return a / (np.linalg.norm(a) ** 3 + 1e-6) - b / (np.linalg.norm(b) ** 3 + 1e-6)


def line_from(ang):
    p = QN + 0.16 * np.array([np.cos(ang), np.sin(ang)]); pts = [p.copy()]
    for _ in range(900):
        f = field(p); p = p + 0.025 * f / (np.linalg.norm(f) + 1e-9); pts.append(p.copy())
        if np.linalg.norm(p - QS) < 0.14: break
        if not (BOUND[0] < p[0] < BOUND[1] and BOUND[2] < p[1] < BOUND[3]): break
    return np.array(pts)


ANGS = [a for a in np.linspace(0.18, TAU - 0.18, 18)]
LINES = [line_from(a) for a in ANGS]


class P056MagneticField(WonderLoop):
    SUBJECT = "Physics"
    TOPIC = "Magnetic Field"
    DURATION = D
    HOOK = ("You can't see a magnetic field, but it's there, flowing out of the north pole and curving back into "
            "the south. Sprinkle iron filings and they line up along these exact paths.")

    def build(self):
        t = self.t
        n = Rectangle(width=HL, height=0.55, stroke_width=0, fill_color=PINK, fill_opacity=0.95).move_to([C0[0] + HL / 2, C0[1], 0])
        s = Rectangle(width=HL, height=0.55, stroke_width=0, fill_color=CYAN, fill_opacity=0.95).move_to([C0[0] - HL / 2, C0[1], 0])
        self.reveal(VGroup(n, s, T("N", size=24, weight=BOLD, color=BLACK).move_to(n), T("S", size=24, weight=BOLD, color=BLACK).move_to(s)), 0.3)
        for i, L in enumerate(LINES):
            ln = VMobject(stroke_color=WHITE, stroke_width=2, stroke_opacity=0.55).set_points_smoothly([[x, y, 0] for x, y in L[::3]])
            self.draw(ln, 1.4 + 0.12 * i, 1.4)

        def flow():
            tt = t.get_value(); fk = self.k(4.0); g = VGroup()
            for k, L in enumerate(LINES):
                n_ = len(L)
                for j in range(3):
                    s_ = ((j / 3) + tt * 0.12 + k * 0.07) % 1
                    idx = int(s_ * (n_ - 1)); p = L[idx]
                    g.add(Dot([p[0], p[1], 0], radius=0.045, color=AMBER).set_opacity(fk * smooth01(s_ / 0.08) * smooth01((1 - s_) / 0.08)))
            return g
        self.add(always_redraw(flow))

        # compass needles
        def compasses():
            tt = t.get_value(); fk = self.k(6.5); g = VGroup()
            for x in np.linspace(-3.3, 3.3, 7):
                for y in (-1.35, 2.75):
                    f = field(np.array([x, y])); a = np.arctan2(f[1], f[0])
                    d = 0.22 * np.array([np.cos(a), np.sin(a), 0]); c = np.array([x, y, 0])
                    g.add(Line(c - d, c, stroke_color=CYAN, stroke_width=4, stroke_opacity=fk), Line(c, c + d, stroke_color=PINK, stroke_width=4, stroke_opacity=fk))
            return g
        self.add(always_redraw(compasses))
        self.reveal(T("field lines: out of North, back into South", size=17, opacity=0.8).move_to([0, -2.05, 0]), 3.0)
        self.reveal(VGroup(Line(LEFT * 0.2, ORIGIN, stroke_color=CYAN, stroke_width=4), Line(ORIGIN, RIGHT * 0.2, stroke_color=PINK, stroke_width=4),
                           T("compass needles line up with the field", size=15, opacity=0.7)).arrange(RIGHT, buff=0.08).move_to([0, -2.65, 0]), 6.5)
        self.reveal(T("opposite poles attract · like poles repel", size=16, color=GREEN).move_to([0, -3.3, 0]), 8.0)
