import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template2 import *

rng = np.random.default_rng(3)


def sample(psi, a, n):
    """n points distributed like |psi|^2 inside a cube of half-size a (rejection sampling)."""
    out = []; mx = None
    while sum(len(o) for o in out) < n:
        p = rng.uniform(-a, a, (60000, 3)); p = p[r_(p) < a]; v = psi(p)
        d = v ** 2
        if mx is None:
            mx = d.max() * 1.05
        keep = rng.uniform(0, mx, len(d)) < d
        out.append(np.c_[p[keep], np.sign(v[keep])])
    return np.vstack(out)[:n]


def r_(p):
    return np.linalg.norm(p, axis=1)


S1 = sample(lambda p: np.exp(-r_(p)), 4.5, 4000)
P2 = sample(lambda p: p[:, 0] * np.exp(-r_(p) / 2), 13.0, 4000)
D3 = sample(lambda p: p[:, 0] * p[:, 2] * np.exp(-r_(p) / 3), 24.0, 4000)
ORB = [(S1, 7.5), (P2, 22.0), (D3, 40.0)]       # points, scale (atomic units across the view)
NAMES = [("s", "holds 2 electrons"), ("p", "holds 6"), ("d", "holds 10")]
T_ORB = [0.4, 4.7, 9.5]
C_POS, C_NEG, C_S = rgba(GREEN), rgba(PINK), rgba(CYAN)
PANEL_X = [-2.45, 0.0, 2.45]


def cloud(pts, scale, cx, cy, size, rot, alpha, n=None):
    """project the 3-D cloud (turning about the vertical axis) into an image of `size` units."""
    P = pts[:n] if n else pts
    c, s = np.cos(rot), np.sin(rot)
    x = P[:, 0] * c + P[:, 1] * s; z = P[:, 2]
    px = 90; W = int(size * px)
    img = np.zeros((W, W, 4), np.uint8)
    u = ((x / scale + 0.5) * W).astype(int); v = ((0.5 - z / scale) * W).astype(int)
    ok = (u >= 1) & (u < W - 2) & (v >= 1) & (v < W - 2)
    idx = np.nonzero(ok)[0]
    if pts is S1:
        cols = np.tile(C_S, (len(idx), 1))
    else:
        cols = np.where((P[idx, 3] > 0)[:, None], C_POS, C_NEG)
    cols = cols.copy(); cols[:, 3] = int(235 * alpha)
    for dy in range(2):
        for dx in range(2):
            img[v[idx] + dy, u[idx] + dx] = cols
    im = ImageMobject(img); im.set_resampling_algorithm(RESAMPLING_ALGORITHMS["linear"])
    im.set_width(size)
    return im.move_to([cx, cy, 0])


class P140Orbitals(WonderLoop2):
    SUBJECT = "Chemistry"
    TOPIC = "Electron Orbitals"
    HOOK = ("Electrons don't circle the nucleus like planets. Each one lives in an orbital: a cloud showing where it's "
            "likely to be found. The simplest is a sphere (s), the next a dumbbell (p), then four-leaf clovers (d). "
            "These shapes decide how atoms bond, and so all of chemistry.")
    CAPS = [("electrons don't orbit: they sit in clouds", WHITE, 0.3, 4.6),
            ("each dot: a place the electron might be found", CYAN, 4.7, 9.4),
            ("s, p, d: the shapes that decide how atoms bond", GREEN, 9.5, 99)]
    FACTS = [("green and pink lobes are opposite phases of the wave", WHITE),
             ("these shapes come from Schrödinger's equation (1926)", AMBER),
             ("a carbon atom mixes s and p clouds to make 4 bonds", CYAN)]

    def build(self):
        t = self.t

        def scene():
            tt = t.get_value(); g = Group()
            rot = 0.7 * np.sin(0.35 * tt)
            if tt < 9.5:
                # one big orbital at a time in the middle
                idx = 0 if tt < T_ORB[1] else 1
                pts, sc = ORB[idx]
                fin = stage(tt, T_ORB[idx], 0.6); fout = 1 - stage(tt, T_ORB[idx + 1] - 0.5, 0.5)
                n = int(len(pts) * min(1.0, 0.25 + (tt - T_ORB[idx]) / 2.5))
                g.add(cloud(pts, sc, 0, 0.3, 4.4, rot, fin * fout, n))
                g.add(Dot([0, 0.3, 0], radius=0.07, color=AMBER).set_opacity(fin * fout))
            else:
                k = stage(tt, 9.5, 0.7)
                for j in range(3):
                    kj = stage(tt, 9.5 + 0.35 * j, 0.6)
                    pts, sc = ORB[j]
                    g.add(cloud(pts, sc, PANEL_X[j], 0.6, 2.5, rot, kj))
                    g.add(Dot([PANEL_X[j], 0.6, 0], radius=0.05, color=AMBER).set_opacity(kj))
            return g
        self.add(fast_redraw(scene))

        def labels():
            tt = t.get_value(); g = VGroup()
            if tt < 9.5:
                idx = 0 if tt < T_ORB[1] else 1
                f = stage(tt, T_ORB[idx] + 0.6, 0.5) * (1 - stage(tt, T_ORB[idx + 1] - 0.5, 0.5))
                nm = ["1s orbital: a fuzzy ball", "2p orbital: a dumbbell"][idx]
                g.add(fo(L(nm, 24, WHITE, BOLD).move_to([0, -2.45, 0]), f))
                kn = f * (1 - stage(tt, 3.5, 0.5)) if idx == 0 else 0
                g.add(fo(VGroup(Line([0.12, 0.4, 0], [1.5, 1.6, 0], stroke_color=AMBER, stroke_width=2), L("nucleus", 19, AMBER).move_to([2.0, 1.75, 0])), kn))
            else:
                for j, (s, h) in enumerate(NAMES):
                    kj = stage(tt, 10.0 + 0.35 * j, 0.5)
                    g.add(fo(L(s, 40, AMBER, BOLD).move_to([PANEL_X[j], -1.3, 0]), kj))
                    g.add(fo(L(h, 18, WHITE).move_to([PANEL_X[j], -1.9, 0]), kj))
            return g
        self.add(fast_redraw(labels))
