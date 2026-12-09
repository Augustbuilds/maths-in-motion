import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template import *

C0 = np.array([-0.55, 0.6]); SIDE = 2.7
H = SIDE * np.sqrt(3) / 2
V1 = C0 + np.array([0, 2 * H / 3]); V2 = C0 + np.array([-SIDE / 2, -H / 3]); V3 = C0 + np.array([SIDE / 2, -H / 3])
NL = [1.50, 1.513, 1.526, 1.54, 1.553, 1.566, 1.58]                  # exaggerated dispersion
COLS = [PINK, interpolate_color(ManimColor(PINK), ManimColor(AMBER), 0.5), AMBER,
        interpolate_color(ManimColor(AMBER), ManimColor(GREEN), 0.5), GREEN, interpolate_color(ManimColor(GREEN), ManimColor(CYAN), 0.5), CYAN]
SCREEN_X = 3.75
T_IN, T_SPLIT, T_OUT = 2.0, 3.4, 4.6
D = 18.0


def refract(d, nrm, n1, n2):
    d = d / np.linalg.norm(d); nrm = nrm / np.linalg.norm(nrm)
    if np.dot(d, nrm) > 0: nrm = -nrm
    c = -np.dot(nrm, d); r = n1 / n2; k = 1 - r * r * (1 - c * c)
    return r * d + (r * c - np.sqrt(max(k, 0))) * nrm


def hit(p, d, a, b):
    M = np.array([d, a - b]).T
    s, u = np.linalg.solve(M, a - p)
    return p + s * d


START = np.array([-4.2, 0.15])
ENTRY = hit(START, np.array([1.0, 0.22]), V2, V1)
N_LEFT = np.array([-(V1 - V2)[1], (V1 - V2)[0]]); N_RIGHT = np.array([-(V3 - V1)[1], (V3 - V1)[0]])
PATHS = []
for n in NL:
    d1 = refract(np.array([1.0, 0.22]), N_LEFT, 1.0, n)
    ex = hit(ENTRY, d1, V1, V3)
    d2 = refract(d1, N_RIGHT, n, 1.0)
    end = ex + d2 * (SCREEN_X - ex[0]) / d2[0]
    PATHS.append((ex, end))


def P(v): return np.array([v[0], v[1], 0])


class P059Prism(WonderLoop):
    SUBJECT = "Physics"
    TOPIC = "Splitting White Light"
    DURATION = D
    HOOK = ("White light isn't one colour, it's all of them mixed. A prism bends each colour by a slightly "
            "different amount and fans them out. Raindrops do the same trick: that's a rainbow.")

    def build(self):
        t = self.t
        prism = Polygon(P(V1), P(V2), P(V3), stroke_color=WHITE, stroke_width=3, fill_color=WHITE, fill_opacity=0.07)
        self.draw(prism, 0.3, 1.0)
        self.reveal(T("glass prism", size=15, opacity=0.6).move_to(P(V2) + DOWN * 0.35 + RIGHT * 1.35), 1.0)

        def beams():
            tt = t.get_value(); fk = self.kf(); g = VGroup()
            a = stage(tt, T_IN, 1.0)
            if a > 1e-3:
                e = START + (ENTRY - START) * a
                ln = Line(P(START), P(e), stroke_color=WHITE, stroke_width=6)
                g.add(ln.copy().set_stroke(WHITE, 16, opacity=0.18 * fk), ln.set_stroke(opacity=fk))
            b = stage(tt, T_SPLIT, 1.0); c = stage(tt, T_OUT, 1.4)
            for (ex, end), col in zip(PATHS, COLS):
                if b > 1e-3:
                    g.add(Line(P(ENTRY), P(ENTRY + (ex - ENTRY) * b), stroke_color=col, stroke_width=3, stroke_opacity=0.8 * fk))
                if c > 1e-3:
                    ln = Line(P(ex), P(ex + (end - ex) * c), stroke_color=col, stroke_width=4)
                    g.add(ln.copy().set_stroke(col, 12, opacity=0.15 * fk), ln.set_stroke(opacity=fk))
            return g
        self.add(always_redraw(beams))
        self.reveal(T("white light", size=16, weight=MEDIUM).move_to(P(START) + UP * 0.35 + RIGHT * 0.9), T_IN)

        ends = [e for _, e in PATHS]
        self.reveal(Line(P(ends[0]) + UP * 0.25, P(ends[-1]) + DOWN * 0.25, stroke_color=WHITE, stroke_width=2, stroke_opacity=0.4), T_OUT + 1.0)
        self.reveal(VGroup(T("red · 700 nm", size=14, color=PINK), T("bends least", size=13, opacity=0.6)).arrange(DOWN, buff=0.04).move_to(P(ends[0]) + UP * 0.55 + LEFT * 0.55), T_OUT + 1.4)
        self.reveal(VGroup(T("violet · 400 nm", size=14, color=CYAN), T("bends most", size=13, opacity=0.6)).arrange(DOWN, buff=0.04).move_to(P(ends[-1]) + DOWN * 0.6 + LEFT * 0.6), T_OUT + 1.8)
        self.reveal(T("each colour slows by a different amount in glass", size=16, opacity=0.8).move_to([0, -2.35, 0]), T_OUT + 2.4)
        eq = MathTex(r"n", "=", r"n(\lambda)", font_size=40, color=WHITE)
        eq[2].set_color(GREEN)
        eq.move_to([-1.3, -3.15, 0])
        self.reveal(eq, T_OUT + 3.0)
        self.reveal(T("bending depends on wavelength", size=15, opacity=0.6).move_to([1.4, -3.15, 0]), T_OUT + 3.2)
