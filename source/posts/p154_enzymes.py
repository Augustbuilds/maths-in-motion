import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template2 import *
from manim.mobject.geometry.boolean_ops import Union, Intersection, Difference

EC, ER = np.array([0.0, -0.85]), 1.6
KW, KR = 1.0, 0.5                                    # key: a 1.0-wide block with a round bottom
TOP = EC[1] + ER                                     # top of the enzyme
NC = np.array([0.0, TOP - 0.2])                      # where the molecule sits


def key_shape(scale=1.0):
    rect = Rectangle(width=KW * scale, height=0.4 * scale).move_to([0, 0.0, 0])
    circ = Circle(KR * scale).move_to([0, -0.2 * scale, 0])
    return Union(rect, circ)


ENZ = Difference(Circle(ER).move_to([*EC, 0]), key_shape(1.06).shift([NC[0], NC[1] + 0.05, 0]).add(Rectangle(width=KW * 1.06, height=0.6).move_to([NC[0], NC[1] + 0.35, 0])),
                 stroke_color=PINK, stroke_width=4).set_fill(PINK, 0.55)
_K = key_shape(1.0)
KEY_L = Intersection(_K, Rectangle(width=1.0, height=2).move_to([-0.5, 0, 0]), stroke_width=0).set_fill(CYAN, 0.95)
KEY_R = Intersection(_K, Rectangle(width=1.0, height=2).move_to([0.5, 0, 0]), stroke_width=0).set_fill(CYAN, 0.95)
START_L, OUT = np.array([-3.3, 2.3]), 3.4
# reaction cycles: (start, approach, hold, split, away)
CYCLES = [(1.6, 1.4, 1.6, 0.3, 1.3)] + [(9.6 + 1.6 * k, 0.8, 0.25, 0.2, 0.9) for k in range(10)]
WRONG = (6.6, 1.0, 0.25, 1.2)                         # start, approach, bounce, leave


def halves(t):
    """list of (left centre, right centre, opacity, joined)"""
    out = []
    for s, ap, ho, sp, aw in CYCLES:
        if t < s or t > s + ap + ho + sp + aw:
            continue
        u = t - s
        if u < ap:
            c = START_L + (NC - START_L) * smooth01(u / ap); out.append((c, c, 1.0, True)); continue
        u -= ap
        if u < ho:
            out.append((NC, NC, 1.0, True)); continue
        u -= ho
        if u < sp:
            d = 0.18 * smooth01(u / sp); out.append((NC - [d, 0], NC + [d, 0], 1.0, False)); continue
        u -= sp; m = smooth01(u / aw)
        l = NC - [0.18, 0] + (np.array([-2.6, 2.45]) - NC) * m; r = NC + [0.18, 0] + (np.array([2.6, 2.45]) - NC) * m
        out.append((l, r, 1 - smooth01((u - aw * 0.6) / (aw * 0.4)), False))
    return out


def done_count(t):
    return sum(1 for s, ap, ho, sp, aw in CYCLES if t >= s + ap + ho + sp * 0.5)


class P154Enzymes(WonderLoop2):
    SUBJECT = "Biology"
    TOPIC = "Enzymes: Lock & Key"
    HOOK = ("Enzymes are your body's tiny machines. Each one has a pocket shaped to fit just one kind of molecule, like a "
            "lock and key. The right molecule clicks in and gets split apart; the wrong shape can't even get in. Then the "
            "enzyme does it again, thousands of times a second.")
    CAPS = [("an enzyme has a pocket of one exact shape", PINK, 0.3, 4.5),
            ("the right molecule fits, and gets split apart", CYAN, 4.6, 6.5),
            ("the wrong shape doesn't fit: no reaction", AMBER, 6.6, 9.5),
            ("free again, it repeats thousands of times a second", GREEN, 9.6, 99)]
    FACTS = [("enzymes in your saliva start digesting bread as you chew", WHITE),
             ("they speed reactions up millions of times", GREEN),
             ("too hot and the pocket loses its shape: the enzyme 'denatures'", PINK)]

    def build(self):
        t = self.t
        self.reveal(ENZ.copy(), 0.2)
        self.reveal(L("enzyme", 22, PINK, BOLD).move_to([EC[0], EC[1] - 0.2, 0]), 0.4)
        self.reveal(VGroup(L("active site", 18, WHITE).move_to([1.75, NC[1] - 0.15, 0]), Arrow([1.05, NC[1] - 0.15, 0], [0.62, NC[1] - 0.15, 0], buff=0, stroke_width=3, color=WHITE, max_tip_length_to_length_ratio=0.3)), 0.8)

        def scene():
            tt = t.get_value(); g = VGroup()
            for l, r, op, joined in halves(tt):
                g.add(KEY_L.copy().shift([l[0] - 0.01, l[1], 0]).set_fill(CYAN, 0.95 * op))
                g.add(KEY_R.copy().shift([r[0] + 0.01, r[1], 0]).set_fill(CYAN, 0.95 * op))
                if joined:
                    g.add(Line([l[0], l[1] - 0.6, 0], [l[0], l[1] + 0.16, 0], stroke_color=WHITE, stroke_width=5, stroke_opacity=op))
            # the wrong-shaped molecule
            s, ap, bo, lv = WRONG
            if s <= tt <= s + ap + bo + lv:
                u = tt - s; tgt = NC + np.array([0.0, 0.75]); st = np.array([3.3, 2.3])
                if u < ap:
                    p = st + (tgt - st) * smooth01(u / ap); op = 1.0
                elif u < ap + bo:
                    k = (u - ap) / bo; p = tgt + np.array([0.0, 0.18 * np.sin(np.pi * k)]); op = 1.0
                else:
                    m = smooth01((u - ap - bo) / lv); p = tgt + (np.array([3.4, 2.4]) - tgt) * m; op = 1 - smooth01((u - ap - bo - lv * 0.6) / (lv * 0.4))
                g.add(Triangle(stroke_width=0).set_fill(AMBER, 0.95 * op).scale(0.55).move_to([*p, 0]))
                if ap <= u < ap + bo + 0.6:
                    g.add(fo(L("doesn't fit!", 20, AMBER, BOLD).move_to([p[0] + 1.55, p[1], 0]), op))
            n = done_count(tt)
            kc = stage(tt, 4.8, 0.5)
            g.add(fo(VGroup(L("molecules split:", 19, WHITE), L(str(n), 30, GREEN, BOLD)).arrange(RIGHT, buff=0.2).move_to([0, -2.9, 0]), kc))
            return g
        self.add(fast_redraw(scene))
