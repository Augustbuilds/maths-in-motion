import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template2 import *
from scipy import ndimage

# a made-up map: nearest-seed regions inside a blob-shaped "continent"
X0, X1, Y0, Y1, PXU = -3.5, 3.5, -1.85, 2.65, 100
W, H = int((X1 - X0) * PXU), int((Y1 - Y0) * PXU)
rng = np.random.default_rng(31)
NS = 30
SEEDS = np.c_[rng.uniform(X0 + 0.3, X1 - 0.3, NS), rng.uniform(Y0 + 0.3, Y1 - 0.3, NS)]
yy, xx = np.mgrid[0:H, 0:W]
px = X0 + (xx + 0.5) / PXU; py = Y1 - (yy + 0.5) / PXU
d = (px[..., None] - SEEDS[:, 0]) ** 2 * 1.0 + (py[..., None] - SEEDS[:, 1]) ** 2
LAB = d.argmin(-1)
ang = np.arctan2(py - 0.4, px / 1.5)
rad = np.hypot(px / 3.35, (py - 0.4) / 2.15)
MASK = rad < 1 + 0.07 * np.sin(5 * ang) + 0.04 * np.sin(9 * ang + 1)
LAB[~MASK] = -1
present = [k for k in range(NS) if (LAB == k).sum() > 400]
# neighbours (share a border, not just a point)
adj = {k: set() for k in present}
for a_, b_ in ((LAB[:, :-1], LAB[:, 1:]), (LAB[:-1, :], LAB[1:, :])):
    m = (a_ != b_) & (a_ >= 0) & (b_ >= 0)
    for p, q in set(zip(a_[m].tolist(), b_[m].tolist())):
        if p in adj and q in adj:
            adj[p].add(q); adj[q].add(p)
order = sorted(present, key=lambda k: -len(adj[k]))
COL = {}


def solve(i=0):
    if i == len(order):
        return True
    k = order[i]
    for c in range(4):
        if all(COL.get(n) != c for n in adj[k]):
            COL[k] = c
            if solve(i + 1):
                return True
            del COL[k]
    return False


solve()
PAL = [rgba(GREEN), rgba(CYAN), rgba(AMBER), rgba(PINK)]
BORDER = np.zeros((H, W), bool)
BORDER[:, 1:] |= LAB[:, 1:] != LAB[:, :-1]; BORDER[1:, :] |= LAB[1:, :] != LAB[:-1, :]
BORDER = ndimage.binary_dilation(BORDER, iterations=1)
SWEEP = sorted(present, key=lambda k: SEEDS[k, 0] + 0.3 * SEEDS[k, 1])
SPOT = sorted(present, key=lambda k: -len(adj[k]))[:10]
T_IN = {k: 1.0 + 7.5 * i / len(SWEEP) for i, k in enumerate(SWEEP)}


def map_image(t):
    img = np.zeros((H, W, 4), np.uint8)
    img[MASK] = [0xF4, 0xF4, 0xF5, 28]
    for k in present:
        f = stage(t, T_IN[k], 0.5)
        if f > 0:
            c = PAL[COL[k]].copy(); c[3] = int(225 * f)
            img[LAB == k] = c
    img[BORDER & (MASK | ndimage.binary_dilation(MASK, iterations=2))] = [0, 0, 0, 255]
    if t > 12.4:       # spotlight one region at a time: none of its neighbours shares its colour
        j = int((t - 12.4) / 1.7)
        k = SPOT[j % len(SPOT)]
        f = np.sin(np.pi * min(((t - 12.4) / 1.7) % 1.0, 1.0))
        ring = ndimage.binary_dilation(LAB == k, iterations=5) & ~ndimage.binary_dilation(LAB == k, iterations=1)
        img[ring] = [0xF4, 0xF4, 0xF5, int(255 * f)]
    edge = ndimage.binary_dilation(MASK, iterations=3) & ~MASK
    img[edge] = [0xF4, 0xF4, 0xF5, 200]
    im = ImageMobject(img); im.set_resampling_algorithm(RESAMPLING_ALGORITHMS["linear"])
    im.stretch_to_fit_width(X1 - X0).stretch_to_fit_height(Y1 - Y0)
    return im.move_to([(X0 + X1) / 2, (Y0 + Y1) / 2, 0])


class P119FourColour(WonderLoop2):
    SUBJECT = "Maths"
    TOPIC = "Four Colour Theorem"
    HOOK = ("The four colour theorem: colour any map so that neighbouring regions never share a colour, and you'll never "
            "need more than four colours. Easy to say, so hard to prove that in 1976 it became the first major proof "
            "checked by computer.")
    CAPS = [("colour a map so no neighbours match", WHITE, 0.3, 4.7),
            ("you never need more than 4 colours", GREEN, 4.8, 10.0),
            ("proved in 1976, with a computer's help", AMBER, 10.1, 99)]
    FACTS = [("it was first guessed in 1852, colouring England's counties", WHITE),
             ("the proof checked nearly 2,000 cases by computer", CYAN),
             ("touching at a single corner doesn't count as neighbours", PINK)]

    def build(self):
        t = self.t
        self.add(fast_redraw(lambda: Group(map_image(t.get_value()))))

        def inset():
            tt = t.get_value(); k = stage(tt, 10.6, 0.7); g = VGroup()
            if k < 1e-3:
                return g
            c = np.array([-2.35, -2.55]); R = 0.48
            cols = [GREEN, CYAN, AMBER]
            for i in range(3):
                g.add(AnnularSector(inner_radius=0.2, outer_radius=R, angle=2 * np.pi / 3, start_angle=np.pi / 2 + i * 2 * np.pi / 3,
                                    stroke_color=BLACK, stroke_width=3).set_fill(cols[i], k).move_to([0, 0, 0]).shift([*c, 0])
                      if False else AnnularSector(inner_radius=0.2, outer_radius=R, angle=2 * np.pi / 3, start_angle=np.pi / 2 + i * 2 * np.pi / 3,
                                                  arc_center=[*c, 0], stroke_color=BLACK, stroke_width=3).set_fill(cols[i], k).set_stroke(opacity=k))
            g.add(Circle(0.2, stroke_color=BLACK, stroke_width=3).set_fill(PINK, k).move_to([*c, 0]).set_stroke(opacity=k))
            g.add(fo(L("every region touches the other 3:", 18, WHITE).move_to([0.75, -2.38, 0]), k))
            g.add(fo(L("this map needs all 4 colours", 18, PINK, BOLD).move_to([0.75, -2.72, 0]), k))
            return g
        self.add(fast_redraw(inset))
