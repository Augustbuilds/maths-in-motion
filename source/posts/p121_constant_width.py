import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template2 import *

W = 1.2                                    # width of circle and Reuleaux triangle
SQS = 0.96                                  # square side (its height wobbles 0.8 .. 1.13)
ROWS = [("circle", 1.1, CYAN, 0.3), ("Reuleaux triangle", -0.75, GREEN, 4.6), ("square", -2.6, PINK, 9.6)]
XC, AMP, OM = 0.9, 1.0, 0.55


def reuleaux_pts(n=60):
    V = [np.array([np.cos(a), np.sin(a)]) * W / np.sqrt(3) for a in (np.pi / 2, np.pi / 2 + 2 * np.pi / 3, np.pi / 2 + 4 * np.pi / 3)]
    pts = []
    for i in range(3):
        c, p, q = V[i], V[(i + 1) % 3], V[(i + 2) % 3]
        a0, a1 = np.arctan2(*(p - c)[::-1]), np.arctan2(*(q - c)[::-1])
        if a1 < a0:
            a1 += 2 * np.pi
        for a in np.linspace(a0, a1, n):
            pts.append(c + W * np.array([np.cos(a), np.sin(a)]))
    return np.array(pts)


SHAPES = {"circle": np.array([[W / 2 * np.cos(a), W / 2 * np.sin(a)] for a in np.linspace(0, 2 * np.pi, 120)]),
          "Reuleaux triangle": reuleaux_pts(),
          "square": np.array([[x, y] for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]) * SQS / 2}


def rot(P, a):
    c, s = np.cos(a), np.sin(a)
    return P @ np.array([[c, s], [-s, c]])


class P121ConstantWidth(WonderLoop2):
    SUBJECT = "Maths"
    TOPIC = "Shapes of Constant Width"
    HOOK = ("Shapes of constant width: a circle isn't the only shape you can roll a board on smoothly. This curved "
            "triangle, the Reuleaux triangle, is the same width in every direction, so the board stays perfectly level. "
            "A square makes it bob.")
    CAPS = [("a round roller keeps the board level", CYAN, 0.3, 4.5),
            ("so does this curved triangle!", GREEN, 4.6, 9.5),
            ("a square doesn't: its width keeps changing", PINK, 9.6, 99)]
    FACTS = [("UK 20p and 50p coins use this trick", WHITE),
             ("a Reuleaux drill bit can cut almost-square holes", GREEN),
             ("Wankel car engines spin a Reuleaux-shaped rotor", AMBER)]

    def build(self):
        t = self.t

        def scene():
            tt = t.get_value(); g = VGroup()
            x = XC + AMP * np.sin(OM * tt); ang = -(x - XC) / (W / 2)
            for name, fy, col, st in ROWS:
                a = stage(tt, st, 0.7)
                if a < 1e-3:
                    continue
                P = rot(SHAPES[name], ang)
                P = P - [0, P[:, 1].min() - fy]
                P[:, 0] += x
                top = P[:, 1].max()
                g.add(Line([-1.25, fy, 0], [3.9, fy, 0], stroke_color=WHITE, stroke_width=3, stroke_opacity=0.5 * a))
                g.add(Polygon(*[[*q, 0] for q in P], stroke_color=col, stroke_width=4, stroke_opacity=a).set_fill(col, 0.25 * a))
                g.add(Dot([x, (P[:, 1].max() + fy) / 2, 0], radius=0.04, color=col).set_opacity(a))
                bx = XC + 0.6 + (x - XC) * 1.0
                g.add(Rectangle(width=2.5, height=0.1, stroke_width=0).set_fill(AMBER, a).move_to([bx, top + 0.05, 0]))
                g.add(DashedLine([-1.25, fy + W + 0.05, 0], [3.9, fy + W + 0.05, 0], dash_length=0.08,
                                 stroke_color=WHITE, stroke_width=1.5, stroke_opacity=0.35 * a))
                g.add(fo(L(name, 19, col, BOLD).move_to([-2.6, fy + 0.62, 0]), a))
                if name == "square":
                    g.add(fo(L(f"board height {(top - fy) / W:.2f}", 17, PINK).move_to([-2.6, fy + 0.25, 0]), a))
                else:
                    g.add(fo(L("board height 1.00", 17, col).move_to([-2.6, fy + 0.25, 0]), a))
            return g
        self.add(fast_redraw(scene))
