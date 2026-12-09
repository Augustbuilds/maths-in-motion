import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template2 import *

BOX = [np.array([-1.2 + 1.2 * (i % 3), 1.75 - 1.15 * (i // 3)]) for i in range(9)]
BW, BH = 1.0, 0.95
NP = 10
T_ARR = [0.9 + 0.55 * i for i in range(9)] + [6.6]
FLY = 0.65
# later: re-shuffle every 2.4 s, always 10 pigeons in 9 boxes
rng = np.random.default_rng(5)
SHUF_T = [12.0 + 2.4 * k for k in range(7)]
ARR = [list(range(9)) + [4]]
for _ in SHUF_T:
    while True:
        a = rng.integers(0, 9, NP).tolist()
        if max(a.count(b) for b in range(9)) == 2:
            break
    ARR.append(a)
START = np.array([-3.9, -1.9])


def slots(assign):
    """position of each pigeon given its box: pigeons sharing a box sit side by side."""
    pos = [None] * NP; crowd = {}
    for p, b in enumerate(assign):
        crowd.setdefault(b, []).append(p)
    for b, ps in crowd.items():
        n = len(ps)
        for j, p in enumerate(ps):
            off = (j - (n - 1) / 2) * min(0.42, 0.84 / n)
            pos[p] = BOX[b] + np.array([off, -0.05])
    return pos, crowd


def pigeon(c, s, op):
    body = Ellipse(width=0.42 * s, height=0.3 * s, stroke_width=0).set_fill(WHITE, op).move_to([c[0], c[1], 0])
    head = Circle(0.11 * s, stroke_width=0).set_fill(WHITE, op).move_to([c[0] + 0.2 * s, c[1] + 0.12 * s, 0])
    beak = Triangle(stroke_width=0).set_fill(AMBER, op).scale(0.05 * s).rotate(-PI / 2).move_to([c[0] + 0.33 * s, c[1] + 0.11 * s, 0])
    eye = Dot([c[0] + 0.22 * s, c[1] + 0.15 * s, 0], radius=0.022 * s, color=BLACK).set_opacity(op)
    wing = Ellipse(width=0.24 * s, height=0.12 * s, stroke_width=0).set_fill(CYAN, op * 0.9).move_to([c[0] - 0.03 * s, c[1] + 0.01 * s, 0])
    return VGroup(body, wing, head, beak, eye)


class P123Pigeonhole(WonderLoop2):
    SUBJECT = "Maths"
    TOPIC = "Pigeonhole Principle"
    HOOK = ("The pigeonhole principle: put 10 pigeons into 9 boxes and at least one box must hold two. It sounds "
            "obvious, yet it proves surprising things, like two people in London having exactly the same number of "
            "hairs on their heads.")
    CAPS = [("9 boxes, 9 pigeons: one in each", WHITE, 0.3, 6.4),
            ("a 10th pigeon arrives: it has to share", PINK, 6.5, 11.6),
            ("however you place them, some box gets 2", GREEN, 11.7, 99)]
    FACTS = [("among 367 people, two must share a birthday", WHITE),
             ("two Londoners have exactly the same number of hairs", CYAN),
             ("take 4 socks from 3 colours: you're sure of a pair", AMBER)]

    def build(self):
        t = self.t

        def scene():
            tt = t.get_value(); g = VGroup()
            # which arrangement and how far into the move to it
            k = sum(1 for s in SHUF_T if tt >= s)
            cur_pos, crowd = slots(ARR[k])
            if k > 0:
                prev_pos, _ = slots(ARR[k - 1])
                m = smooth01((tt - SHUF_T[k - 1]) / 0.8)
                pos = [p0 + (p1 - p0) * m for p0, p1 in zip(prev_pos, cur_pos)]
                hl = m
            else:
                pos = cur_pos
                # before the 10th lands, the centre box holds only pigeon 4
                if tt < T_ARR[9] + FLY:
                    pos = list(pos); pos[4] = BOX[4] + np.array([0, -0.05])
                    m10 = smooth01((tt - T_ARR[9] - FLY + 0.25) / 0.25)
                    pos[4] = BOX[4] + np.array([-0.21 * m10, -0.05])
                hl = stage(tt, T_ARR[9] + FLY, 0.4)
            # boxes
            for b in range(9):
                full = len(crowd.get(b, [])) > 1
                col = PINK if full else CYAN
                f = hl if full else 1.0
                g.add(Rectangle(width=BW, height=BH, stroke_color=CYAN, stroke_width=3)
                      .set_fill(BLACK, 0).set_stroke(opacity=stage(tt, 0.2 + 0.05 * b, 0.4)).move_to([*BOX[b], 0]))
                if full and f > 1e-3:
                    g.add(Rectangle(width=BW, height=BH, stroke_color=PINK, stroke_width=6)
                          .set_fill(PINK, 0.22 * f).set_stroke(opacity=f).move_to([*BOX[b], 0]))
            # pigeons
            for p in range(NP):
                if tt < T_ARR[p]:
                    continue
                u = (tt - T_ARR[p]) / FLY
                if k == 0 and u < 1:
                    m = smooth01(u)
                    tgt = BOX[4] + np.array([0.21, -0.05]) if p == 9 else BOX[p] + np.array([0, -0.05])
                    c = START + (tgt - START) * m + np.array([0, 1.2 * np.sin(np.pi * m)])
                    g.add(pigeon(c, 1.0, min(1, u * 4)))
                else:
                    n = len(crowd.get(ARR[k][p], [])) if k > 0 else (2 if p in (4, 9) else 1)
                    g.add(pigeon(pos[p], 1.0 if n < 3 else 0.8, 1.0))
            # the count
            kc = stage(tt, 1.0, 0.5)
            n_in = min(NP, sum(1 for p in range(NP) if tt >= T_ARR[p] + FLY))
            g.add(fo(VGroup(L(f"pigeons: {n_in}", 24, WHITE, BOLD), L("·", 24, WHITE), L("boxes: 9", 24, CYAN, BOLD))
                     .arrange(RIGHT, buff=0.2).move_to([0, -1.45, 0]), kc))
            kk = stage(tt, 7.6, 0.5)
            g.add(fo(L("more pigeons than boxes → some box holds 2", 21, PINK, BOLD).move_to([0, -2.2, 0]), kk))
            return g
        self.add(fast_redraw(scene))
