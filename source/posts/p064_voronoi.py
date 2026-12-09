import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template import *

XR, YR = (-3.8, 3.8), (-1.6, 2.95)
PX = 80
NS = 22
rng = np.random.default_rng(14)
SEEDS = np.column_stack([rng.uniform(XR[0] + 0.3, XR[1] - 0.3, NS), rng.uniform(YR[0] + 0.3, YR[1] - 0.3, NS)])
DRIFT = rng.normal(0, 0.06, (NS, 2))
PALC = [CYAN, PINK, AMBER, GREEN]
CC = np.array([np.array(ManimColor(PALC[i % 4]).to_rgb()) * 255 for i in range(NS)])
T_SEED, T_GROW, GROW, T_DRIFT = 0.5, 2.8, 4.5, 9.0
D = 19.0
xs = np.linspace(XR[0], XR[1], int((XR[1] - XR[0]) * PX)); ys = np.linspace(YR[1], YR[0], int((YR[1] - YR[0]) * PX))
GX, GY = np.meshgrid(xs, ys)


def seeds_at(t):
    return SEEDS + DRIFT * max(t - T_DRIFT, 0) * smooth01((t - T_DRIFT) / 1.0)


class P064Voronoi(WonderLoop):
    SUBJECT = "Maths"
    TOPIC = "Voronoi Diagram"
    DURATION = D
    HOOK = ("Scatter some seeds and let each one claim every point closer to it than to any other. The borders "
            "form a Voronoi diagram, the same pattern on giraffe skin, dragonfly wings and cracked mud.")

    def build(self):
        t = self.t

        def cells():
            tt = t.get_value(); fk = self.kf(); S = seeds_at(tt)
            d = np.sqrt((GX[..., None] - S[:, 0]) ** 2 + (GY[..., None] - S[:, 1]) ** 2)
            idx = np.argsort(d, axis=2)
            d1 = np.take_along_axis(d, idx[..., :1], 2)[..., 0]; d2 = np.take_along_axis(d, idx[..., 1:2], 2)[..., 0]
            near = idx[..., 0]
            R = 4.5 * smooth01((tt - T_GROW) / GROW)
            inside = d1 < R
            img = np.zeros(GX.shape + (4,), np.uint8)
            img[..., :3] = CC[near].astype(np.uint8)
            img[..., 3] = (inside * 60 * fk).astype(np.uint8)
            s1 = S[idx[..., 0]]; s2 = S[idx[..., 1]]
            sep = np.linalg.norm(s1 - s2, axis=-1) + 1e-6
            edge = inside & (((d2 ** 2 - d1 ** 2) / (2 * sep)) < 0.022)
            img[edge, :3] = 245; img[edge, 3] = int(230 * fk)
            ring = (np.abs(d1 - R) < 0.02) & (R < 4.4) & (R > 0)
            img[ring & ~edge, :3] = 245; img[ring & ~edge, 3] = int(120 * fk)
            im = ImageMobject(img); im.stretch_to_fit_width(XR[1] - XR[0]).stretch_to_fit_height(YR[1] - YR[0])
            return Group(im.move_to([(XR[0] + XR[1]) / 2, (YR[0] + YR[1]) / 2, 0]))
        self.add(redraw_group(cells))

        def seeds():
            tt = t.get_value(); S = seeds_at(tt); g = VGroup()
            for i, s in enumerate(S):
                a = self.k(T_SEED + 0.07 * i, 0.3)
                g.add(Dot([s[0], s[1], 0], radius=0.07, color=WHITE).set_opacity(a))
            return g
        self.add(always_redraw(seeds))
        self.reveal(T("each seed grows until it meets its neighbours", size=16, opacity=0.8).move_to([0, 3.2, 0]), T_GROW)
        self.reveal(T("every point in a cell is closest to that cell's seed", size=16, color=GREEN).move_to([0, -2.1, 0]), T_GROW + GROW)
        self.reveal(T("giraffe skin · dragonfly wings · cracked mud · city maps", size=15, opacity=0.6).move_to([0, -2.75, 0]), T_DRIFT + 0.5)
        self.reveal(T("move the seeds: the borders follow", size=15, color=AMBER).move_to([0, -3.35, 0]), T_DRIFT + 1.0)
