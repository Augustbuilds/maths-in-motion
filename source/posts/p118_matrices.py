import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template2 import *

O = np.array([0.0, 0.45]); U = 0.85
F_SHAPE = np.array([[0, 0], [0.45, 0], [0.45, 1.5], [1.4, 1.5], [1.4, 1.95], [0.45, 1.95], [0.45, 2.4], [1.6, 2.4], [1.6, 2.85], [0, 2.85]]) * 0.5 + [0.2, 0.15]
PHASES = [(0.8, "stretch", np.array([[1.8, 0], [0, 1]])),
          (4.8, "shear", np.array([[1, 0.9], [0, 1]])),
          (9.0, "rotate 90°", None)]


def A(t):
    I = np.eye(2)
    for k, (st, name, M) in enumerate(PHASES):
        end = PHASES[k + 1][0] if k < 2 else 99
        if st <= t < end:
            go = smooth01((t - st) / 1.6)
            back = smooth01((t - (end - 1.0)) / 0.8) if k < 2 else 0.0
            f = go * (1 - back)
            if M is None:
                th = np.pi / 2 * smooth01((t - st) / 1.8)
                if t > 13.0:       # keep turning slowly, growing and shrinking a little
                    th = np.pi / 2 + 0.35 * np.sin(0.5 * (t - 13.0))
                s = 1 + (0.15 * np.sin(0.7 * (t - 13.0)) if t > 13.0 else 0)
                return s * np.array([[np.cos(th), -np.sin(th)], [np.sin(th), np.cos(th)]])
            return I + (M - I) * f
    return I


def P(v, M):
    w = M @ np.array(v)
    return [O[0] + U * w[0], O[1] + U * w[1], 0]


class P118Matrices(WonderLoop2):
    SUBJECT = "Maths"
    TOPIC = "Matrices as Transformations"
    HOOK = ("A matrix isn't just a box of numbers: it's a way to move every point in space at once. Its first column says "
            "where the green arrow lands, its second where the pink one lands, and the whole grid follows. Stretch, shear, "
            "rotate: each is just four numbers.")
    CAPS = [("a matrix moves every point of space at once", WHITE, 0.3, 4.7),
            ("its columns say where the two arrows land", CYAN, 4.8, 8.9),
            ("stretch, shear, rotate: each is just 4 numbers", GREEN, 9.0, 99)]
    FACTS = [("every 3-D game moves its world with matrices", WHITE),
             ("AI models are mostly huge stacks of matrix maths", AMBER),
             ("Google's first PageRank was a giant matrix problem", CYAN)]

    def build(self):
        t = self.t

        def scene():
            tt = t.get_value(); g = VGroup(); a = stage(tt, 0.1, 0.6)
            M = A(tt)
            # faint original grid, then the moving grid
            for k in range(-6, 7):
                g.add(Line(P([k, -5], M), P([k, 5], M), stroke_color=CYAN, stroke_width=1.6, stroke_opacity=0.45 * a))
                g.add(Line(P([-7, k], M), P([7, k], M), stroke_color=CYAN, stroke_width=1.6, stroke_opacity=0.45 * a))
            g.add(Polygon(*[P(v, M) for v in F_SHAPE], stroke_color=AMBER, stroke_width=3).set_fill(AMBER, 0.55 * a).set_stroke(opacity=a))
            g.add(Arrow(P([0, 0], M), P([1, 0], M), buff=0, stroke_width=7, color=GREEN, max_tip_length_to_length_ratio=0.25).set_opacity(a))
            g.add(Arrow(P([0, 0], M), P([0, 1], M), buff=0, stroke_width=7, color=PINK, max_tip_length_to_length_ratio=0.25).set_opacity(a))
            return g
        self.add(fast_redraw(scene))
        # black band behind the matrix readout
        self.add(Rectangle(width=8.4, height=2.25, stroke_width=0).set_fill(BLACK, 1).move_to([0, -2.95, 0]))
        self.add(Rectangle(width=8.4, height=1.3, stroke_width=0).set_fill(BLACK, 1).move_to([0, 3.4, 0]))

        def readout():
            tt = t.get_value(); M = A(tt); k = stage(tt, 0.6, 0.5); g = VGroup()
            name = ""
            for st, nm, _ in PHASES:
                if tt >= st:
                    name = nm
            cells = [[L(f"{(0.0 if abs(M[r, c]) < 0.05 else M[r, c]):.1f}", 24, GREEN if c == 0 else PINK, BOLD) for c in range(2)] for r in range(2)]
            for r in range(2):
                for c in range(2):
                    g.add(cells[r][c].move_to([0.35 + c * 0.9, -2.35 - r * 0.45, 0]))
            for sx in (-1, 1):
                x = 0.8 + sx * 0.95
                g.add(VMobject(stroke_color=WHITE, stroke_width=3).set_points_as_corners(
                    [[x - sx * 0.12, -2.05, 0], [x, -2.05, 0], [x, -3.05, 0], [x - sx * 0.12, -3.05, 0]]))
            if tt > 13.2:
                name = "rotate + scale"
            if name:
                g.add(L(name, 24, AMBER, BOLD).move_to([-1.75, -2.57, 0]))
            return fo(g, k)
        self.add(fast_redraw(readout))
