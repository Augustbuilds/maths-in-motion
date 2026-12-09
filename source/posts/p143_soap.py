import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template2 import *

SURF = -2.0
N = 16
rng = np.random.default_rng(6)
P0 = np.c_[rng.uniform(-3.2, 3.2, N), rng.uniform(-0.6, 2.2, N)]
A0 = rng.uniform(0, 2 * np.pi, N)
TH2 = np.radians(np.linspace(12, 168, N))
TH3 = np.radians(np.linspace(0, 360, N, endpoint=False) + 90)
PH = rng.uniform(0, 6.28, N)
S2, S3 = (4.6, 8.0), (8.8, 11.6)


def oil(t):
    m = smooth01((t - S3[0]) / (S3[1] - S3[0]))
    c = np.array([0, SURF + 0.42]) * (1 - m) + np.array([0, 0.45]) * m
    w = 2.2 * (1 - m) + 1.6 * m; h = 0.84 * (1 - m) + 1.6 * m
    drift = smooth01((t - 12.5) / 3) * np.array([0.25 * np.sin(0.6 * (t - 12.5)), 0.12 * np.sin(0.9 * (t - 12.5))])
    return c + drift, w, h, m


def molecule(p, ang, a):
    d = np.array([np.cos(ang), np.sin(ang)]); n = np.array([-d[1], d[0]])
    pts = [p + d * (0.12 + 0.09 * k) + n * (0.05 if k % 2 else -0.05) for k in range(6)]
    tail = VMobject(stroke_color=WHITE, stroke_width=3, stroke_opacity=a).set_points_as_corners([[*q, 0] for q in pts])
    return VGroup(tail, Circle(0.1, stroke_width=0).set_fill(CYAN, a).move_to([*p, 0]))


class P143Soap(WonderLoop2):
    SUBJECT = "Chemistry"
    TOPIC = "How Soap Cleans"
    HOOK = ("How soap cleans: each soap molecule has a head that loves water and a tail that loves grease. The tails dig "
            "into the grease, the heads stay in the water, and together they lift it off and wrap it in a tiny ball "
            "that rinses away.")
    CAPS = [("water alone can't grab grease", WHITE, 0.3, 4.5),
            ("soap tails dig into the grease, heads stay in water", CYAN, 4.6, 8.7),
            ("they lift it off and wrap it in a ball", GREEN, 8.8, 99)]
    FACTS = [("that little ball is called a micelle", GREEN),
             ("rubbing helps break the grease into smaller drops", WHITE),
             ("people have made soap from fat and ash for ~4,500 years", AMBER)]

    def build(self):
        t = self.t
        self.reveal(Rectangle(width=8.2, height=4.6, stroke_width=0).set_fill(CYAN, 0.08).move_to([0, SURF + 2.3, 0]), 0.1)
        self.reveal(Line([-3.8, SURF, 0], [3.8, SURF, 0], stroke_color=WHITE, stroke_width=5, stroke_opacity=0.7), 0.1)
        self.reveal(L("fabric", 17, WHITE).move_to([3.2, SURF - 0.25, 0]), 0.4)

        def scene():
            tt = t.get_value(); g = VGroup(); a = stage(tt, 0.1, 0.6)
            c, w, h, m3 = oil(tt)
            g.add(Ellipse(width=w, height=h, stroke_width=0).set_fill(AMBER, 0.9 * a).move_to([*c, 0]))
            ks = stage(tt, 2.4, 0.8)
            m2 = smooth01((tt - S2[0]) / (S2[1] - S2[0]))
            for i in range(N):
                jig = 0.08 * np.array([np.sin(1.3 * tt + PH[i]), np.cos(1.1 * tt + PH[i])])
                th = TH2[i] * (1 - m3) + TH3[i] * m3
                rx, ry = w / 2 + 0.4, h / 2 + 0.4
                tgt = c + np.array([rx * np.cos(th), ry * np.sin(th)])
                p = (P0[i] + jig) * (1 - m2) + tgt * m2 + jig * 0.15 * m2
                ang_t = np.arctan2(c[1] - tgt[1], c[0] - tgt[0])
                ang = (A0[i] + 0.4 * np.sin(0.8 * tt + PH[i])) * (1 - m2) + ang_t * m2
                g.add(molecule(p, ang, a * ks))
            lab = L("grease", 20, BLACK, BOLD).move_to([*c, 0])
            g.add(RoundedRectangle(corner_radius=0.08, width=lab.width + 0.16, height=lab.height + 0.1, stroke_width=0).set_fill(AMBER, a).move_to(lab))
            g.add(fo(lab, a))
            return g
        self.add(fast_redraw(scene))
        leg = VGroup(VGroup(Circle(0.1, stroke_width=0).set_fill(CYAN, 1), L("head: loves water", 18, CYAN)).arrange(RIGHT, buff=0.15),
                     VGroup(VMobject(stroke_color=WHITE, stroke_width=3).set_points_as_corners([[0, 0, 0], [0.1, 0.08, 0], [0.2, 0, 0], [0.3, 0.08, 0], [0.4, 0, 0]]),
                            L("tail: loves grease", 18, WHITE)).arrange(RIGHT, buff=0.15)).arrange(RIGHT, buff=0.7).move_to([0, -2.6, 0])
        self.reveal(leg, 2.6)
