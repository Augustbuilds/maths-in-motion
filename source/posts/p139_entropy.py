import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template2 import *

BX0, BX1, BY0, BY1 = -3.3, 3.3, -0.35, 2.5
T_OPEN = 3.6
N = 70                                  # per colour
R_P = 0.075
# precompute the gas: free flight + wall bounces, a wall in the middle until T_OPEN
rng = np.random.default_rng(11)
DT = 1 / 120
TS = np.arange(0, 26.5, DT)
pos = np.c_[np.r_[rng.uniform(BX0 + 0.1, -0.1, N), rng.uniform(0.1, BX1 - 0.1, N)], rng.uniform(BY0 + 0.1, BY1 - 0.1, 2 * N)]
ang = rng.uniform(0, 2 * np.pi, 2 * N); spd = rng.uniform(0.7, 1.5, 2 * N)
vel = np.c_[np.cos(ang), np.sin(ang)] * spd[:, None]
side = np.r_[-np.ones(N), np.ones(N)]
POS = np.zeros((len(TS), 2 * N, 2))
for i, tt in enumerate(TS):
    POS[i] = pos
    pos = pos + vel * DT
    for d, lo, hi in ((0, BX0 + R_P, BX1 - R_P), (1, BY0 + R_P, BY1 - R_P)):
        m = pos[:, d] < lo; pos[m, d] = 2 * lo - pos[m, d]; vel[m, d] *= -1
        m = pos[:, d] > hi; pos[m, d] = 2 * hi - pos[m, d]; vel[m, d] *= -1
    if tt < T_OPEN:
        m = (side < 0) & (pos[:, 0] > -R_P); pos[m, 0] = -2 * R_P - pos[m, 0]; vel[m, 0] *= -1
        m = (side > 0) & (pos[:, 0] < R_P); pos[m, 0] = 2 * R_P - pos[m, 0]; vel[m, 0] *= -1


def mixing(P):
    """0 = fully sorted, 1 = fully mixed: mixing entropy over 8 vertical strips."""
    xs = np.clip(((P[:, 0] - BX0) / (BX1 - BX0) * 8).astype(int), 0, 7)
    S = 0.0
    for k in range(8):
        g = np.sum((xs == k) & (side < 0)); p = np.sum((xs == k) & (side > 0)); n = g + p
        if n:
            for c in (g, p):
                if c:
                    S -= n / (2 * N) * (c / n) * np.log(c / n)
    return S / np.log(2)


SAMPLE = np.arange(0, len(TS), 6)
ENT = np.array([mixing(POS[i]) for i in SAMPLE]); ENT_T = TS[SAMPLE]
ENT = np.convolve(np.r_[[ENT[0]] * 4, ENT, [ENT[-1]] * 4], np.ones(9) / 9, mode="valid")
GX0, GX1, GY0, GY1 = -2.9, 3.1, -2.75, -1.15
C_G, C_P = rgba(GREEN), rgba(PINK)


class P139Entropy(WonderLoop2):
    SUBJECT = "Physics"
    TOPIC = "Entropy"
    HOOK = ("Entropy: keep two gases apart and they stay neatly sorted. Take the wall away and they mix, and they never "
            "unmix by themselves. Not because a law forbids it, but because there are vastly more mixed arrangements "
            "than sorted ones. That one-way slide is why time seems to run forwards.")
    CAPS = [("two gases kept apart: perfectly sorted", WHITE, 0.3, 3.5),
            ("take the wall away and they mix", CYAN, 3.6, 9.4),
            ("they never unmix: entropy only goes up", GREEN, 9.5, 99)]
    FACTS = [("there are vastly more mixed arrangements than sorted ones", WHITE),
             ("it's why time seems to run in only one direction", AMBER),
             ("a hot cup of tea cools down, but never heats itself up", PINK)]

    def build(self):
        t = self.t
        self.reveal(Rectangle(width=BX1 - BX0 + 0.1, height=BY1 - BY0 + 0.1, stroke_color=WHITE, stroke_width=3)
                    .move_to([(BX0 + BX1) / 2, (BY0 + BY1) / 2, 0]), 0.1)
        self.reveal(VGroup(Arrow([GX0, GY0, 0], [GX1, GY0, 0], buff=0, stroke_width=3, color=WHITE, max_tip_length_to_length_ratio=0.03),
                           Arrow([GX0, GY0, 0], [GX0, GY1 + 0.15, 0], buff=0, stroke_width=3, color=WHITE, max_tip_length_to_length_ratio=0.12),
                           L("time", 17, WHITE).move_to([GX1 - 0.3, GY0 - 0.25, 0]),
                           L("mixed-ness (entropy)", 17, AMBER).move_to([GX0 + 1.3, GY1 + 0.25, 0])), 0.5)

        def gas():
            tt = t.get_value(); i = min(int(tt / DT), len(TS) - 1)
            cols = np.r_[[C_G] * N, [C_P] * N]
            im = raster(POS[i], cols, (BX0, BX1), (BY0, BY1), px_per_unit=110, dot=1)
            return Group(im)
        self.add(fast_redraw(lambda: Group(*[self._dots(t.get_value())])))

        def wall_and_graph():
            tt = t.get_value(); g = VGroup()
            kw = 1 - stage(tt, T_OPEN - 0.3, 0.5)
            if kw > 1e-3:
                g.add(Line([0, BY0, 0], [0, BY1, 0], stroke_color=WHITE, stroke_width=6, stroke_opacity=kw))
            kg = stage(tt, 0.5, 0.6)
            m = ENT_T <= tt
            if m.sum() > 1:
                xs = GX0 + (ENT_T[m] / 26.0) * (GX1 - GX0 - 0.25); ys = GY0 + 0.08 + ENT[m] * (GY1 - GY0 - 0.15)
                g.add(VMobject(stroke_color=AMBER, stroke_width=4).set_points_as_corners(np.c_[xs, ys, np.zeros_like(xs)]).set_stroke(opacity=kg))
                g.add(Dot([xs[-1], ys[-1], 0], radius=0.07, color=AMBER).set_opacity(kg))
            return g
        self.add(fast_redraw(wall_and_graph))

    def _dots(self, tt):
        i = min(int(tt / DT), len(TS) - 1); P = POS[i]
        S = 6
        w = int((BX1 - BX0) * 100); h = int((BY1 - BY0) * 100)
        img = np.zeros((h * 1, w * 1, 4), np.uint8)
        yy, xx = np.mgrid[-S:S + 1, -S:S + 1]; disk = (xx ** 2 + yy ** 2) <= S * S
        a = int(255 * stage(tt, 0.2, 0.5))
        for j in range(2 * N):
            cx = int((P[j, 0] - BX0) * 100); cy = int((BY1 - P[j, 1]) * 100)
            x0, x1, y0, y1 = cx - S, cx + S + 1, cy - S, cy + S + 1
            if x0 < 0 or y0 < 0 or x1 > w or y1 > h:
                continue
            c = (C_G if side[j] < 0 else C_P).copy(); c[3] = a
            img[y0:y1, x0:x1][disk] = c
        im = ImageMobject(img); im.set_resampling_algorithm(RESAMPLING_ALGORITHMS["linear"])
        im.stretch_to_fit_width(BX1 - BX0).stretch_to_fit_height(BY1 - BY0)
        return im.move_to([(BX0 + BX1) / 2, (BY0 + BY1) / 2, 0])
