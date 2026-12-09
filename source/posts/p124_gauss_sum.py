import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template2 import *

N, U = 10, 0.3
X0, Y0 = -1.5, -1.2                       # bottom-left of the 10 x 11 rectangle
CEN = np.array([X0 + N * U / 2, Y0 + (N + 1) * U / 2])
AMB = [(i, r) for i in range(N) for r in range(i + 1)]           # column i has i+1 squares
CYN = [(i, r) for i in range(N) for r in range(i + 1, N + 1)]    # the flipped copy fills the rest


def sq_pos(i, r):
    return np.array([X0 + (i + 0.5) * U, Y0 + (r + 0.5) * U])


def rot(v, a):
    c, s = np.cos(a), np.sin(a)
    return np.array([c * v[0] - s * v[1], s * v[0] + c * v[1]])


class P124GaussSum(WonderLoop2):
    SUBJECT = "Maths"
    TOPIC = "Gauss's Sum Trick"
    HOOK = ("Gauss's sum trick: legend says young Gauss added 1 to 100 in seconds. Pair the numbers from both ends and "
            "every pair makes 101. The staircase picture shows why: two copies make a rectangle, so 1 + 2 + … + 100 = 5,050.")
    CAPS = [("add 1 + 2 + 3 + … + 10 as a staircase", AMBER, 0.3, 4.2),
            ("make a copy, flip it, slide it in", CYAN, 4.3, 7.9),
            ("two staircases = one 10 × 11 rectangle", WHITE, 8.0, 11.2),
            ("so for 1 to 100, no adding needed", GREEN, 11.3, 99)]
    FACTS = [("the rule for any n: 1 + 2 + … + n = n × (n + 1) ÷ 2", WHITE),
             ("Gauss was about 9 years old in the story", AMBER),
             ("1, 3, 6, 10, 15… are called 'triangular numbers'", CYAN)]

    def build(self):
        t = self.t

        def scene():
            tt = t.get_value(); g = VGroup()
            gx = -1.7 * smooth01((tt - 4.3) / 0.7) * (1 - smooth01((tt - 6.6) / 1.0))
            off = np.array([gx, 0])
            for i, r in AMB:
                k = stage(tt, 0.3 + 0.36 * i, 0.4)
                if k > 1e-3:
                    g.add(Square(U * 0.88, stroke_width=0).set_fill(AMBER, 0.9 * k).move_to([*(sq_pos(i, r) + off), 0]))
            kc = stage(tt, 4.6, 0.5)
            if kc > 1e-3:
                ang = np.pi * (1 - smooth01((tt - 5.3) / 1.1))      # flip beside the original
                cc = CEN + np.array([3.4 * (1 - smooth01((tt - 6.6) / 1.0)), 0])   # then slide in
                for i, r in CYN:
                    p = cc + rot(sq_pos(i, r) - CEN, ang) + off
                    g.add(Square(U * 0.88, stroke_width=0).set_fill(CYAN, 0.9 * kc).move_to([*p, 0]))
            kn = stage(tt, 0.5, 0.5) * (1 - stage(tt, 7.6, 0.4))
            if kn > 1e-3:
                for i in range(N):
                    g.add(fo(L(str(i + 1), 17, AMBER).move_to([X0 + (i + 0.5) * U + gx, Y0 - 0.25, 0]), kn * stage(tt, 0.3 + 0.36 * i, 0.4)))
            kb = stage(tt, 8.1, 0.6)
            if kb > 1e-3:
                g.add(Brace(Line([X0, Y0, 0], [X0 + N * U, Y0, 0]), DOWN, buff=0.08, color=WHITE).set_opacity(kb))
                g.add(fo(L("10", 22, WHITE, BOLD).move_to([0, Y0 - 0.55, 0]), kb))
                g.add(Brace(Line([X0, Y0, 0], [X0, Y0 + (N + 1) * U, 0]), LEFT, buff=0.08, color=WHITE).set_opacity(kb))
                g.add(fo(L("11", 22, WHITE, BOLD).move_to([X0 - 0.6, CEN[1], 0]), kb))
            return g
        self.add(fast_redraw(scene))

        l1 = VGroup(L("1 + 2 + … + 10  =  10 × 11 ÷ 2  =", 22, WHITE), L("55", 26, AMBER, BOLD)).arrange(RIGHT, buff=0.2).move_to([0, -2.4, 0])
        self.reveal(l1, 9.4)
        l2 = VGroup(L("1 + 2 + … + 100  =  100 × 101 ÷ 2  =", 22, WHITE), L("5,050", 28, GREEN, BOLD)).arrange(RIGHT, buff=0.2).move_to([0, -2.95, 0])
        self.reveal(l2, 11.6)
