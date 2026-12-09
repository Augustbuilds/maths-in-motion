import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template2 import *

CY = -1.45; OX = -0.9; CL, CR = np.array([-0.7 + OX, CY]), np.array([0.7 + OX, CY]); BASE = 1.4
F = 1.0; S = 1.55; M_PER = 4.0
ROW_L, ROW_R = -2.2, -2.75
SX0, SX1 = -2.1, 2.1


def main_obj(t):
    if t < 5.6:
        y = 2.0
    elif t < 8.6:
        y = 2.0 - 2.2 * smooth01((t - 5.6) / 3.0)
    else:
        y = -0.2 + 1.2 * smooth01((t - 9.0) / 2.0)
    return np.array([0.25 + OX, y])


EXTRA = [(np.array([-0.55 + OX, -0.3]), PINK, "person", 12.0), (np.array([-0.95 + OX, 2.2]), GREEN, "tree", 12.6)]


def proj(P, C):
    return F * (P[0] - C[0]) / (P[1] - C[1])


class P204Stereo(WonderLoop2):
    SUBJECT = "Maths"
    TOPIC = "Depth from Two Cameras"
    HOOK = ("How can cameras judge distance? Hold up a finger and close one eye, then the other: it jumps. Two cameras "
            "a known distance apart see the same object at slightly different spots, and the nearer it is, the bigger "
            "that shift. Measure the shift and simple geometry gives the distance, for every pixel at once.")
    CAPS = [("two cameras see the same object from different spots", WHITE, 0.3, 5.3),
            ("the nearer it is, the more it shifts between views", AMBER, 5.4, 11.4),
            ("every point's shift gives its distance: a depth map", GREEN, 11.5, 99)]
    FACTS = [("your two eyes judge distance the same way", WHITE),
             ("cars use it to tell a near cyclist from a far one", AMBER),
             ("the shift is called disparity; the map, a depth map", CYAN)]

    def build(self):
        t = self.t
        cams = VGroup()
        for C in (CL, CR):
            cams.add(Polygon([C[0] - 0.22, C[1] - 0.18, 0], [C[0] + 0.22, C[1] - 0.18, 0], [C[0], C[1] + 0.05, 0], stroke_color=WHITE, stroke_width=3).set_fill(WHITE, 0.3))
            for s in (-1, 1):
                cams.add(Line([*C, 0], [C[0] + s * 1.15 * 1.6, C[1] + 1.6 * 2.4, 0], stroke_color=WHITE, stroke_width=1.2, stroke_opacity=0.2))
        cams.add(DoubleArrow([CL[0], CY - 0.3, 0], [CR[0], CY - 0.3, 0], buff=0, stroke_width=2.5, color=WHITE, tip_length=0.12))
        cams.add(L("B", 16, WHITE, BOLD).move_to([0, CY - 0.55, 0]).shift(RIGHT * 0.0).set_opacity(0))
        self.reveal(cams, 0.1)
        rows = VGroup()
        for y, name in ((ROW_L, "left camera"), (ROW_R, "right camera")):
            rows.add(Rectangle(width=SX1 - SX0, height=0.42, stroke_color=WHITE, stroke_width=2).move_to([0, y, 0]))
            rows.add(L(name, 15, WHITE).move_to([SX1 + 0.85, y, 0]))
        self.reveal(rows, 0.3)
        self.reveal(VGroup(L("cameras", 15, WHITE).move_to([CR[0] + 0.75, CY - 0.05, 0])), 0.4)

        def scene():
            tt = t.get_value(); g = VGroup()
            objs = [(main_obj(tt), AMBER, "car", 0.3)] + EXTRA
            for i, (P, col, name, t0) in enumerate(objs):
                k = stage(tt, t0, 0.5)
                if k < 1e-3:
                    continue
                for C in (CL, CR):
                    g.add(DashedLine([*C, 0], [*P, 0], dash_length=0.08, stroke_color=col, stroke_width=2).set_stroke(opacity=0.7 * k))
                g.add(Dot([*P, 0], radius=0.13, color=col).set_opacity(k))
                zm = (P[1] - CY) * M_PER
                g.add(fo(VGroup(L(name, 15, col, BOLD), L(f"{zm:.0f} m", 15, WHITE)).arrange(RIGHT, buff=0.12).next_to([*P, 0], RIGHT, buff=0.2), k * stage(tt, 5.4 if i == 0 else t0, 0.5)))
                ul, ur = proj(P, CL), proj(P, CR)
                xl, xr = np.clip(ul * S, SX0 + 0.1, SX1 - 0.1), np.clip(ur * S, SX0 + 0.1, SX1 - 0.1)
                g.add(Dot([xl, ROW_L, 0], radius=0.11, color=col).set_opacity(k))
                g.add(Dot([xr, ROW_R, 0], radius=0.11, color=col).set_opacity(k))
                g.add(DashedLine([xl, ROW_L - 0.12, 0], [xl, ROW_R + 0.05, 0], dash_length=0.05, stroke_color=col, stroke_width=1.5).set_stroke(opacity=0.6 * k))
                if i == 0:
                    ks = stage(tt, 5.4, 0.5)
                    if ks > 1e-3 and abs(xl - xr) > 0.15:
                        g.add(Arrow([xl, ROW_R, 0], [xr, ROW_R, 0], buff=0.12, stroke_width=4, color=AMBER, max_tip_length_to_length_ratio=0.25).set_opacity(ks))
                    g.add(fo(VGroup(L("shift", 16, AMBER), L(f"{abs(ul - ur) * S:.2f}", 22, AMBER, BOLD)).arrange(RIGHT, buff=0.12).move_to([2.55, -1.0, 0]), ks))
            kf = stage(tt, 11.5, 0.6)
            g.add(fo(VGroup(L("distance", 19, GREEN, BOLD), L("=", 19, WHITE), M(r"\frac{f \times B}{\text{shift}}", 34, WHITE)).arrange(RIGHT, buff=0.15)
                     .move_to([2.35, 1.95, 0]), kf))
            g.add(fo(VGroup(L("B: gap between cameras", 14, WHITE), L("f: lens focal length", 14, WHITE)).arrange(DOWN, aligned_edge=LEFT, buff=0.06)
                     .move_to([2.4, 1.1, 0]), kf))
            return g
        self.add(fast_redraw(scene))
