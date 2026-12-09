import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template2 import *

PAY = {("T", "T"): (3, 3), ("T", "B"): (0, 5), ("B", "T"): (5, 0), ("B", "B"): (1, 1)}
CX = [-1.8, -0.35]; CY = [1.4, 0.5]; CW, CH = 1.4, 0.85
STRATS = [("copycat", GREEN), ("always trust", CYAN), ("always betray", PINK)]


def _evolve():
    # 10-round matches between copycat (tit for tat), always-trust and always-betray, then replicator dynamics
    A = np.array([[30, 30, 9], [30, 30, 0], [14, 50, 10]], float)
    x = np.array([0.15, 0.6, 0.25]); H = [x.copy()]
    for _ in range(34):
        f = A @ x; x = x * f / (x @ f); H.append(x.copy())
    return np.array(H)


HIST = _evolve()
G0, GDT = 11.6, 0.36
GX0, GY0, GC = 0.95, 1.65, 0.27               # population grid (10 x 10)
PX0, PX1, PY0, PY1 = -3.55, -0.2, -2.6, -0.75


def gen(t):
    return int(np.clip((t - G0) / GDT, 0, len(HIST) - 1))


def counts(x):
    c = np.floor(x * 100).astype(int)
    while c.sum() < 100:
        c[np.argmax(x * 100 - c)] += 1
    return c


class P216PrisonersDilemma(WonderLoop2):
    SUBJECT = "Maths"
    TOPIC = "Prisoner's Dilemma"
    HOOK = ("Two players can each trust or betray. Whatever the other does, betraying scores you more, so two "
            "'rational' players both betray and both do worse than if they'd trusted. But play again and again, and "
            "a simple strategy wins: start nice, then copy whatever the other did last time.")
    CAPS = [("whatever they do, betraying scores you more", WHITE, 0.3, 5.0),
            ("so both betray, and both end up worse off", PINK, 5.1, 11.0),
            ("play again and again: the copycat wins", GREEN, 11.1, 99)]
    FACTS = [("copycat is known as 'tit for tat'", WHITE),
             ("it won Robert Axelrod's famous 1980 tournament", AMBER),
             ("it's never the first to betray, and it forgives fast", CYAN)]

    def build(self):
        t = self.t
        m = VGroup(L("they trust", 15, WHITE).move_to([CX[0], 2.1, 0]), L("they betray", 15, WHITE).move_to([CX[1], 2.1, 0]),
                   L("you trust", 15, WHITE).move_to([-3.2, CY[0], 0]), L("you betray", 15, WHITE).move_to([-3.2, CY[1], 0]))
        for i, a in enumerate("TB"):
            for j, b in enumerate("TB"):
                you, them = PAY[(a, b)]
                m.add(Rectangle(width=CW, height=CH, stroke_color=WHITE, stroke_width=2).move_to([CX[j], CY[i], 0]))
                m.add(VGroup(VGroup(L("you", 13, WHITE), L(str(you), 24, AMBER, BOLD)).arrange(DOWN, buff=0.02),
                             VGroup(L("them", 13, WHITE), L(str(them), 24, WHITE, BOLD)).arrange(DOWN, buff=0.02)).arrange(RIGHT, buff=0.3).move_to([CX[j], CY[i], 0]))
        self.reveal(m, 0.1)

        def scene():
            tt = t.get_value(); g = VGroup()
            # phase 1: compare within each column
            for j, (t0, txt) in enumerate(((1.0, "they trust: betray 5 > trust 3"), (3.0, "they betray: betray 1 > trust 0"))):
                k = stage(tt, t0, 0.4) * (1 - stage(tt, 5.0, 0.4))
                g.add(Rectangle(width=CW + 0.1, height=2 * CH + 0.2, stroke_color=AMBER, stroke_width=4).move_to([CX[j], (CY[0] + CY[1]) / 2, 0]).set_stroke(opacity=k * (1 - stage(tt, t0 + 2.0, 0.3)) if j == 0 else k))
                g.add(fo(L(txt, 17, AMBER, BOLD).move_to([-1.35, -0.35 - 0.5 * j, 0]), stage(tt, t0, 0.4) * (1 - stage(tt, 10.8, 0.4))))
            # phase 2: both betray vs both trust
            k2 = stage(tt, 5.3, 0.5)
            g.add(Rectangle(width=CW, height=CH, stroke_color=PINK, stroke_width=5).set_fill(PINK, 0.15).move_to([CX[1], CY[1], 0]).set_stroke(opacity=k2).set_fill(opacity=0.15 * k2))
            g.add(Rectangle(width=CW, height=CH, stroke_color=GREEN, stroke_width=5).move_to([CX[0], CY[0], 0]).set_stroke(opacity=stage(tt, 6.6, 0.5)))
            kt = (1 - stage(tt, 10.8, 0.4))
            g.add(fo(VGroup(L("both betray: 1 each", 17, PINK, BOLD), L("both trust: 3 each", 17, GREEN, BOLD)).arrange(DOWN, buff=0.2).move_to([2.35, -0.4, 0]),
                     stage(tt, 5.6, 0.5) * kt))
            # phase 3: evolution of a population
            k3 = stage(tt, 11.1, 0.6)
            if k3 > 1e-3:
                gi = gen(tt); x = HIST[gi]; c = counts(x)
                cols = [GREEN] * c[0] + [CYAN] * c[1] + [PINK] * c[2]
                order = np.random.default_rng(5).permutation(100)
                for n, idx in enumerate(order):
                    r, q = divmod(idx, 10)
                    g.add(Square(GC * 0.86, stroke_width=0).set_fill(cols[n], 0.9 * k3).move_to([GX0 + (q + 0.5) * GC, GY0 - (r + 0.5) * GC, 0]))
                g.add(fo(VGroup(L("generation", 14, WHITE), L(str(gi), 20, WHITE, BOLD)).arrange(RIGHT, buff=0.12).move_to([GX0 + 5 * GC, GY0 + 0.25, 0]), k3))
                leg = VGroup(*[VGroup(Square(0.16, stroke_width=0).set_fill(c_, 1), L(n_, 14, c_, BOLD)).arrange(RIGHT, buff=0.08) for n_, c_ in STRATS]).arrange(DOWN, aligned_edge=LEFT, buff=0.1)
                g.add(fo(leg.move_to([GX0 + 5 * GC, GY0 - 10 * GC - 0.55, 0]), k3))
                # share plot
                g.add(fo(VGroup(Line([PX0, PY0, 0], [PX1, PY0, 0], stroke_color=WHITE, stroke_width=2), Line([PX0, PY0, 0], [PX0, PY1, 0], stroke_color=WHITE, stroke_width=2),
                                L("share of players", 13, WHITE).move_to([PX0 + 0.7, PY1 + 0.17, 0]), L("generations", 13, WHITE).move_to([PX1 - 0.55, PY0 - 0.18, 0])), k3))
                for s_, (n_, c_) in enumerate(STRATS):
                    pts = [[PX0 + (PX1 - PX0) * j / (len(HIST) - 1), PY0 + (PY1 - PY0) * HIST[j, s_], 0] for j in range(gi + 1)]
                    if len(pts) > 1:
                        g.add(VMobject(stroke_color=c_, stroke_width=4, stroke_opacity=k3).set_points_as_corners(pts))
            return g
        self.add(fast_redraw(scene))
