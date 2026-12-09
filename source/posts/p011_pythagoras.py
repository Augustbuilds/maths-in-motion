import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template import *

S = 0.4                                  # one grid cell
SHIFT = np.array([0.1, 0.72, 0])
R = np.array([-0.9, -0.9, 0]) + SHIFT     # right angle
A = R + RIGHT * 4 * S                     # leg b = 4 cells
B = R + UP * 3 * S                        # leg a = 3 cells
U = (B - A) / np.linalg.norm(B - A)       # along hypotenuse
NRM = np.array([0.6, 0.8, 0])             # outward from hypotenuse
ANG = np.arctan2(U[1], U[0])
D = 18.0
T_FLY, FLY = 7.2, 3.0


def cells_a():   # 3x3 on the vertical leg, to the left
    return [R + LEFT * (i + 0.5) * S + UP * (j + 0.5) * S for j in range(3) for i in range(3)]


def cells_b():   # 4x4 on the horizontal leg, below
    return [R + RIGHT * (i + 0.5) * S + DOWN * (j + 0.5) * S for j in range(4) for i in range(4)]


def cells_c():   # 5x5 on the hypotenuse, rotated
    return [A + U * (i + 0.5) * S + NRM * (j + 0.5) * S for j in range(5) for i in range(5)]


def grid(corner, e1, e2, n, col, op=0.35):
    g = VGroup()
    for k in range(1, n):
        g.add(Line(corner + e1 * k * S, corner + e1 * k * S + e2 * n * S, stroke_color=col, stroke_width=1.2, stroke_opacity=op))
        g.add(Line(corner + e2 * k * S, corner + e2 * k * S + e1 * n * S, stroke_color=col, stroke_width=1.2, stroke_opacity=op))
    return g


class P011Pythagoras(WonderLoop):
    SUBJECT = "Maths"
    TOPIC = "Pythagorean Theorem"
    DURATION = D
    HOOK = ("Build a square on each side of a right triangle. The two small squares hold exactly enough "
            "to fill the big one, every time. 9 + 16 = 25. That's a² + b² = c².")

    def build(self):
        t = self.t
        tri = Polygon(R, A, B, stroke_color=WHITE, stroke_width=4, fill_color=WHITE, fill_opacity=0.06)
        self.draw(tri, 0.3, 1.0)
        mark = VGroup(Line(R + RIGHT * 0.22, R + RIGHT * 0.22 + UP * 0.22), Line(R + UP * 0.22, R + UP * 0.22 + RIGHT * 0.22)
                      ).set_stroke(WHITE, 2, opacity=0.8)
        self.reveal(mark, 1.2)
        self.reveal(MathTex("a", font_size=30, color=CYAN).move_to(R + UP * 1.5 * S + RIGHT * 0.2), 1.8)
        self.reveal(MathTex("b", font_size=30, color=PINK).move_to(R + RIGHT * 2 * S + UP * 0.2), 1.8)
        self.reveal(MathTex("c", font_size=30, color=GREEN).move_to((A + B) / 2 + NRM * 0.25 + U * 0.9), 1.8)

        # squares with unit grids
        sq_a = Polygon(R, B, B + LEFT * 3 * S, R + LEFT * 3 * S, stroke_color=CYAN, stroke_width=4)
        sq_b = Polygon(R, A, A + DOWN * 4 * S, R + DOWN * 4 * S, stroke_color=PINK, stroke_width=4)
        sq_c = Polygon(A, B, B + NRM * 5 * S, A + NRM * 5 * S, stroke_color=GREEN, stroke_width=4)
        self.draw(sq_a, 2.6, 0.8); self.reveal(grid(R + LEFT * 3 * S, RIGHT, UP, 3, CYAN), 3.0)
        self.draw(sq_b, 3.4, 0.8); self.reveal(grid(R + DOWN * 4 * S, RIGHT, UP, 4, PINK), 3.8)
        self.draw(sq_c, 4.2, 0.9); self.reveal(grid(A, U, NRM, 5, GREEN, 0.3), 4.7)

        # cells: sit in a² and b², then fly into c²
        src = cells_a() + cells_b()
        dst = cells_c()
        cols = [CYAN] * 9 + [PINK] * 16
        order = list(range(25))

        def cells():
            tt = t.get_value(); f = self.kf()
            g = VGroup()
            for n in order:
                appear = stage(tt, 5.0 + (0 if n < 9 else 0.4), 0.6)
                if appear < 1e-3: continue
                a = smooth01((tt - (T_FLY + n * 0.07)) / (FLY - 25 * 0.07 + 0.6))
                p = src[n] * (1 - a) + dst[n] * a + NRM * 0.6 * np.sin(PI * a)
                sq = Square(S * 0.9, stroke_width=0, fill_color=cols[n], fill_opacity=0.85 * appear * f)
                sq.rotate(ANG * a).move_to(p)
                g.add(sq)
            return g
        self.add(always_redraw(cells))

        # area labels: follow the story
        def areas():
            tt = t.get_value(); f = self.kf()
            before = stage(tt, 5.6) * (1 - stage(tt, T_FLY, 0.4))
            after = stage(tt, T_FLY + FLY + 0.2)
            g = VGroup(
                MathTex("9", font_size=40, color=WHITE).move_to(R + LEFT * 1.5 * S + UP * 1.5 * S).set_opacity(before * f),
                MathTex("16", font_size=40, color=WHITE).move_to(R + RIGHT * 2 * S + DOWN * 2 * S).set_opacity(before * f),
                MathTex("25", font_size=46, color=WHITE).move_to(A + U * 2.5 * S + NRM * 2.5 * S).set_opacity(after * f),
            )
            return g
        self.add(always_redraw(areas))

        f1 = MathTex("a^2", "+", "b^2", "=", "c^2", font_size=52, color=WHITE)
        f1[0].set_color(CYAN); f1[2].set_color(PINK); f1[4].set_color(GREEN)
        f1.move_to([-2.3, -2.55, 0])
        self.reveal(f1, 6.2)
        f2 = MathTex("9", "+", "16", "=", "25", font_size=52, color=WHITE)
        f2[0].set_color(CYAN); f2[2].set_color(PINK); f2[4].set_color(GREEN)
        f2.move_to([2.1, -2.55, 0])
        self.reveal(f2, T_FLY + FLY + 0.5)
        self.reveal(T("the two small squares exactly fill the big one", size=17, opacity=0.65).move_to([0, -3.35, 0]),
                    T_FLY + FLY + 1.0)
