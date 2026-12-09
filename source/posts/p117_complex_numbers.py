import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template2 import *

U, O = 1.15, np.array([0.0, 0.2])
TURNS = [2.0, 3.7, 5.4, 7.1]                  # each "× i"
EQS = [("1 × i = i", WHITE), ("i × i = −1", AMBER), ("−1 × i = −i", WHITE), ("−i × i = 1", WHITE)]
SP0, SPN, SPDT = 8.8, 13, 0.36                 # spiral: start, steps, time per step
W = 0.88 * np.exp(1j * np.pi / 6)


def P(z):
    return [O[0] + U * z.real, O[1] + U * z.imag, 0]


def z_now(t):
    if t < SP0 - 0.4:
        ang = sum(smooth01((t - s) / 0.9) for s in TURNS) * np.pi / 2
        return np.exp(1j * ang), None
    k = (t - SP0) / SPDT
    if k < 0:
        return 2.0 + 0j, 0
    kk = min(k, SPN); n = int(kk); f = smooth01(kk - n)
    z = 2.0 * W ** n * (W ** f if n < SPN else 1)
    return z, kk


def spin(t):
    return np.exp(1j * np.radians(12) * max(t - (SP0 + SPN * SPDT + 0.4), 0))


class P117ComplexNumbers(WonderLoop2):
    SUBJECT = "Maths"
    TOPIC = "Complex Numbers"
    HOOK = ("Complex numbers are rotations. Multiplying by i turns a number 90°. Do it twice and you've turned 180°, "
            "which is exactly why i × i = −1. Multiply by anything else and it turns and stretches, which is why "
            "engineers use them for every wave and signal.")
    CAPS = [("multiplying by i turns a number 90°", CYAN, 0.3, 5.2),
            ("twice is 180°: that's why i × i = −1", AMBER, 5.3, 8.6),
            ("turn a bit and shrink a bit, again and again", GREEN, 8.7, 99)]
    FACTS = [("every AC circuit and radio signal is maths like this", WHITE),
             ("'imaginary' started as an insult (Descartes, 1637)", AMBER),
             ("quantum physics is written in complex numbers", CYAN)]

    def build(self):
        t = self.t
        ax = VGroup(Arrow([-3.0, O[1], 0], [3.1, O[1], 0], buff=0, stroke_width=3, color=WHITE, max_tip_length_to_length_ratio=0.03),
                    Arrow([0, -2.0, 0], [0, 2.55, 0], buff=0, stroke_width=3, color=WHITE, max_tip_length_to_length_ratio=0.04)).set_opacity(0.6)
        self.reveal(ax, 0.1)
        self.reveal(L("real", 18, WHITE).move_to([2.75, O[1] - 0.3, 0]), 0.3)
        self.reveal(L("imaginary", 18, WHITE).move_to([0.75, 2.4, 0]), 0.3)
        self.reveal(DashedVMobject(Circle(U).move_to([*O, 0]), num_dashes=48).set_stroke(WHITE, 2, 0.4), 0.4)
        labs = [(1 + 0j, "1", DR), (1j, "i", UR), (-1 + 0j, "−1", UL), (-1j, "−i", DL)]

        def scene():
            tt = t.get_value(); g = VGroup()
            z, kk = z_now(tt)
            ks = 1 - stage(tt, SP0 - 0.4, 0.4)
            # labels for 1, i, -1, -i appear as the arrow reaches them
            for j, (zz, s, d) in enumerate(labs):
                tin = 0.5 if j == 0 else TURNS[j - 1] + 0.8
                f = stage(tt, tin, 0.4) * ks
                if f > 1e-3:
                    g.add(fo(L(s, 26, AMBER if s == "−1" else WHITE, BOLD).move_to(np.array(P(zz)) + d * 0.32), f))
                    g.add(Dot(P(zz), radius=0.06, color=WHITE).set_opacity(f))
            if kk is None:
                # trail arc of the latest quarter turn
                ang = np.angle(z) % (2 * np.pi)
                for s in TURNS:
                    m = smooth01((tt - s) / 0.9)
                    if 0 < m:
                        a0 = TURNS.index(s) * np.pi / 2
                        fa = 1 - stage(tt, s + 1.2, 0.4)
                        if fa > 1e-3:
                            g.add(Arc(radius=U * 0.45, start_angle=a0, angle=m * np.pi / 2, arc_center=[*O, 0],
                                      stroke_color=CYAN, stroke_width=5, stroke_opacity=fa))
                            g.add(fo(L("90°", 18, CYAN, BOLD).move_to([*(O + 0.8 * U * np.array([np.cos(a0 + np.pi / 4), np.sin(a0 + np.pi / 4)])), 0]), fa * m))
                g.add(Arrow([*O, 0], P(z), buff=0, stroke_width=7, color=GREEN, max_tip_length_to_length_ratio=0.18).set_opacity(stage(tt, 0.4, 0.5)))
                # current equation
                for j, s in enumerate(TURNS):
                    f = stage(tt, s + 0.5, 0.4) * (1 - stage(tt, (TURNS[j + 1] + 0.4) if j < 3 else SP0 - 0.5, 0.3))
                    if f > 1e-3:
                        txt, c = EQS[j]
                        g.add(fo(L(txt, 34, c, BOLD).move_to([0, -2.55, 0]), f))
            else:
                n = int(min(kk, SPN)); sp = spin(tt)
                pts = [P(2.0 * W ** j * sp) for j in range(n + 1)] + [P(z * sp)]
                if len(pts) > 1:
                    g.add(VMobject(stroke_color=GREEN, stroke_width=3, stroke_opacity=0.8).set_points_as_corners(pts))
                for j in range(n + 1):
                    g.add(Dot(pts[j], radius=0.06, color=AMBER))
                g.add(Arrow([*O, 0], P(z * sp), buff=0, stroke_width=6, color=GREEN, max_tip_length_to_length_ratio=0.15))
            return g
        self.add(fast_redraw(scene))
        self.reveal(L("× 0.88, turned 30°, each step", 19, AMBER).move_to([0, -2.2, 0]), SP0 + 0.2)
        self.reveal(M(r"e^{i\theta}=\cos\theta+i\,\sin\theta", 38, WHITE).move_to([0, -2.8, 0]), 12.6)
