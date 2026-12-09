import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template2 import *

BX0, BX1, BY0, BY1 = -3.3, 3.3, 0.05, 2.5
N = 80
KF, KB = 0.17, 0.085            # A -> B and B -> A chances per second
T0 = 1.6
rng = np.random.default_rng(114)
DT = 1 / 60
TS = np.arange(0, 26.5, DT)
# random-walk positions
P0 = np.c_[rng.uniform(BX0 + 0.15, BX1 - 0.15, N), rng.uniform(BY0 + 0.15, BY1 - 0.15, N)]
ANG = rng.uniform(0, 2 * np.pi, N)
pos = P0.copy(); vel = np.c_[np.cos(ANG), np.sin(ANG)] * 0.5
POS = np.zeros((len(TS), N, 2)); STATE = np.zeros((len(TS), N), int); FLIP = []      # (time, particle, new state)
st = np.zeros(N, int)
for i, tt in enumerate(TS):
    POS[i] = pos; STATE[i] = st
    vel += rng.normal(0, 0.6, (N, 2)) * DT; sp = np.linalg.norm(vel, axis=1, keepdims=True); vel = vel / sp * 0.5
    pos = pos + vel * DT
    for d, lo, hi in ((0, BX0 + 0.1, BX1 - 0.1), (1, BY0 + 0.1, BY1 - 0.1)):
        m = pos[:, d] < lo; pos[m, d] = 2 * lo - pos[m, d]; vel[m, d] *= -1
        m = pos[:, d] > hi; pos[m, d] = 2 * hi - pos[m, d]; vel[m, d] *= -1
    if tt >= T0:
        r = rng.uniform(0, 1, N)
        fwd = (st == 0) & (r < KF * DT); bwd = (st == 1) & (r < KB * DT)
        for j in np.nonzero(fwd)[0]:
            FLIP.append((tt, j, 1))
        for j in np.nonzero(bwd)[0]:
            FLIP.append((tt, j, 0))
        st = st.copy(); st[fwd] = 1; st[bwd] = 0
NB = STATE.sum(1)
FT = np.array([f[0] for f in FLIP]); FJ = np.array([f[1] for f in FLIP]); FS = np.array([f[2] for f in FLIP])
GX0, GX1, GY0, GY1 = -3.0, 3.1, -2.85, -0.75
C_A, C_B = rgba(GREEN), rgba(PINK)


class P146Equilibrium(WonderLoop2):
    SUBJECT = "Chemistry"
    TOPIC = "Chemical Equilibrium"
    HOOK = ("Chemical equilibrium: many reactions run both ways at once. Green molecules turn pink, and pink turn back "
            "to green. At first the forward reaction wins, but soon both happen at the same rate, so the amounts stop "
            "changing, even though the molecules never stop reacting.")
    CAPS = [("green turns into pink… and pink turns back", WHITE, 0.3, 5.4),
            ("at first, more go forward than back", CYAN, 5.5, 10.4),
            ("then both rates match: the amounts stop changing", GREEN, 10.5, 99)]
    FACTS = [("it's 'dynamic': molecules keep switching, the totals don't", WHITE),
             ("the ⇌ sign means a reaction runs both ways", AMBER),
             ("ammonia for fertiliser is made by pushing an equilibrium", CYAN)]

    def build(self):
        t = self.t
        self.reveal(Rectangle(width=BX1 - BX0 + 0.1, height=BY1 - BY0 + 0.1, stroke_color=WHITE, stroke_width=3)
                    .move_to([(BX0 + BX1) / 2, (BY0 + BY1) / 2, 0]), 0.1)
        self.reveal(VGroup(Arrow([GX0, GY0, 0], [GX1, GY0, 0], buff=0, stroke_width=3, color=WHITE, max_tip_length_to_length_ratio=0.03),
                           Arrow([GX0, GY0, 0], [GX0, GY1 + 0.2, 0], buff=0, stroke_width=3, color=WHITE, max_tip_length_to_length_ratio=0.1),
                           L("time", 17, WHITE).move_to([GX1 - 0.3, GY0 - 0.25, 0])), 0.5)

        def gas():
            tt = t.get_value(); i = min(int(tt / DT), len(TS) - 1); P = POS[i]; S = STATE[i]
            px = 100; w = int((BX1 - BX0) * px); h = int((BY1 - BY0) * px); R = 7
            img = np.zeros((h, w, 4), np.uint8)
            yy, xx = np.mgrid[-R:R + 1, -R:R + 1]; disk = (xx ** 2 + yy ** 2) <= R * R
            ring = disk & ((xx ** 2 + yy ** 2) >= (R - 2) ** 2)
            a = int(255 * stage(tt, 0.2, 0.5))
            # recent switches get a white flash ring
            recent = (FT <= tt) & (FT > tt - 0.45)
            flash = {int(j): 1 - (tt - ft) / 0.45 for ft, j in zip(FT[recent], FJ[recent])}
            for j in range(N):
                cx = int((P[j, 0] - BX0) * px); cy = int((BY1 - P[j, 1]) * px)
                if cx - R < 0 or cy - R < 0 or cx + R + 1 > w or cy + R + 1 > h:
                    continue
                c = (C_B if S[j] else C_A).copy(); c[3] = a
                img[cy - R:cy + R + 1, cx - R:cx + R + 1][disk] = c
                if j in flash:
                    big = np.zeros((h, w), bool)
                    RR = 13; y2, x2 = np.mgrid[-RR:RR + 1, -RR:RR + 1]
                    rg = ((x2 ** 2 + y2 ** 2) <= RR * RR) & ((x2 ** 2 + y2 ** 2) >= (RR - 3) ** 2)
                    x0, y0 = cx - RR, cy - RR
                    if x0 >= 0 and y0 >= 0 and x0 + 2 * RR + 1 <= w and y0 + 2 * RR + 1 <= h:
                        img[y0:y0 + 2 * RR + 1, x0:x0 + 2 * RR + 1][rg] = [0xF4, 0xF4, 0xF5, int(255 * flash[j])]
            im = ImageMobject(img); im.set_resampling_algorithm(RESAMPLING_ALGORITHMS["linear"])
            im.stretch_to_fit_width(BX1 - BX0).stretch_to_fit_height(BY1 - BY0)
            return Group(im.move_to([(BX0 + BX1) / 2, (BY0 + BY1) / 2, 0]))
        self.add(fast_redraw(gas))

        def graph():
            tt = t.get_value(); g = VGroup(); kg = stage(tt, 0.5, 0.6)
            i = min(int(tt / DT), len(TS) - 1)
            idx = np.arange(0, i + 1, 6)
            if len(idx) > 1:
                xs = GX0 + TS[idx] / 26.0 * (GX1 - GX0 - 0.3)
                for vals, col in ((N - NB[idx], GREEN), (NB[idx], PINK)):
                    ys = GY0 + 0.05 + vals / N * (GY1 - GY0 - 0.1)
                    g.add(VMobject(stroke_color=col, stroke_width=4).set_points_as_corners(np.c_[xs, ys, np.zeros_like(xs)]).set_stroke(opacity=kg))
                    g.add(Dot([xs[-1], ys[-1], 0], radius=0.07, color=col).set_opacity(kg))
            na, nb = N - NB[i], NB[i]
            g.add(fo(VGroup(L(f"green {na}", 20, GREEN, BOLD), L(f"pink {nb}", 20, PINK, BOLD)).arrange(RIGHT, buff=0.5)
                     .move_to([1.95, GY1 + 0.3, 0]), kg))
            # rate meters: switches in the last 2 s, each way
            kr = stage(tt, 5.6, 0.5)
            if kr > 1e-3:
                win = (FT <= tt) & (FT > tt - 2.0)
                f_ = int(np.sum(FS[win] == 1)); b_ = int(np.sum(FS[win] == 0))
                g.add(fo(VGroup(L("→", 22, PINK, BOLD), L(f"{f_}", 22, WHITE, BOLD), L("  ←", 22, GREEN, BOLD), L(f"{b_}", 22, WHITE, BOLD),
                                L("switches", 17, WHITE)).arrange(RIGHT, buff=0.15).move_to([-1.6, GY1 + 0.3, 0]), kr))
            return g
        self.add(fast_redraw(graph))
