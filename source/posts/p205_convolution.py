import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template2 import *

N = 10; CS = 0.25; GS = N * CS
GY = 0.15
IX, OX = -2.3, 2.3                       # grid centres
yy, xx = np.mgrid[0:N, 0:N]
IMG = np.full((N, N), 0.08)
IMG[2:7, 1:5] = 0.95
IMG[((yy - 6.2) ** 2 + (xx - 6.6) ** 2) < 2.3 ** 2] = 0.7
K_BLUR = np.full((3, 3), 1 / 9)
K_EDGE = np.array([[-1, -1, -1], [-1, 8, -1], [-1, -1, -1]], float)
K_V = np.array([[-1, 0, 1], [-2, 0, 2], [-1, 0, 1]], float)
K_H = K_V.T
K_D = np.array([[0, 1, 2], [-1, 0, 1], [-2, -1, 0]], float)


def conv(img, k):
    p = np.pad(img, 1)
    out = np.zeros_like(img)
    for i in range(N):
        for j in range(N):
            out[i, j] = np.sum(p[i:i + 3, j:j + 3] * k)
    return out


def norm(a):
    a = np.abs(a)
    return a / a.max()


OUT_BLUR = conv(IMG, K_BLUR) / IMG.max()
OUT_EDGE = norm(conv(IMG, K_EDGE))
MINIS = [(norm(conv(IMG, K_V)), AMBER, "up-down edges"), (norm(conv(IMG, K_H)), PINK, "side edges"), (norm(conv(IMG, K_D)), GREEN, "diagonals")]
SCANS = [(1.0, 4.8, OUT_BLUR, K_BLUR), (5.6, 9.6, OUT_EDGE, K_EDGE)]


def scanned(t, t0, t1):
    """how many output cells are done (first row slow, then fast)."""
    if t < t0:
        return 0
    slow = (t1 - t0) * 0.4
    if t < t0 + slow:
        return int(10 * (t - t0) / slow)
    return min(N * N, 10 + int((N * N - 10) * (t - t0 - slow) / (t1 - t0 - slow)))


def grid_img(vals, col, mask=None):
    c = np.array(ManimColor(col).to_rgb()) * 255
    v = np.clip(vals, 0, 1) if mask is None else np.clip(vals, 0, 1) * mask
    img = np.zeros((N, N, 4), np.uint8)
    img[..., :3] = (v[..., None] * c).astype(np.uint8)
    img[..., 3] = 255
    big = np.kron(img, np.ones((8, 8, 1), np.uint8))
    im = ImageMobject(big); im.set_resampling_algorithm(RESAMPLING_ALGORITHMS["nearest"])
    return im


def cell_xy(cx, i, j):
    return np.array([cx - GS / 2 + (j + 0.5) * CS, GY + GS / 2 - (i + 0.5) * CS])


def frame(cx):
    g = VGroup(Rectangle(width=GS, height=GS, stroke_color=WHITE, stroke_width=2.5).move_to([cx, GY, 0]))
    for k in range(1, N):
        g.add(Line([cx - GS / 2 + k * CS, GY - GS / 2, 0], [cx - GS / 2 + k * CS, GY + GS / 2, 0], stroke_color=WHITE, stroke_width=0.8, stroke_opacity=0.25))
        g.add(Line([cx - GS / 2, GY - GS / 2 + k * CS, 0], [cx + GS / 2, GY - GS / 2 + k * CS, 0], stroke_color=WHITE, stroke_width=0.8, stroke_opacity=0.25))
    return g


def kern_tex(k):
    g = VGroup()
    for i in range(3):
        for j in range(3):
            v = k[i, j]
            s = "1/9" if abs(v - 1 / 9) < 1e-6 else f"{v:g}"
            col = AMBER if v > 0 else (PINK if v < 0 else WHITE)
            g.add(VGroup(Square(0.42, stroke_color=AMBER, stroke_width=2), L(s, 13 if len(s) > 2 else 16, col, BOLD)).move_to([(j - 1) * 0.44, (1 - i) * 0.44, 0]))
    return g


class P205Convolution(WonderLoop2):
    SUBJECT = "Computer Science"
    TOPIC = "Image Convolution"
    HOOK = ("How does a computer find edges in a photo? It slides a tiny 3×3 grid of numbers, a filter, across every "
            "pixel, multiplying and adding up the neighbourhood. Equal weights blur the image. A big centre minus its "
            "neighbours lights up only where brightness changes: the edges. Neural networks that drive cars learn "
            "thousands of these filters on their own.")
    CAPS = [("slide a 3×3 filter over every pixel: equal weights blur", WHITE, 0.3, 5.3),
            ("centre minus neighbours: only the edges light up", CYAN, 5.4, 11.4),
            ("a neural network learns its own filters", GREEN, 11.5, 99)]
    FACTS = [("each output pixel is a weighted sum of 9 input pixels", WHITE),
             ("the filters in early layers learn edges, much like these", AMBER),
             ("deeper layers combine them into wheels, faces, signs", CYAN)]

    def build(self):
        t = self.t
        self.reveal(Group(grid_img(IMG, WHITE).set(width=GS, height=GS).move_to([IX, GY, 0]), frame(IX)), 0.1)
        self.reveal(VGroup(L("image", 16, WHITE, BOLD).move_to([IX, GY + GS / 2 + 0.42, 0])), 0.2)
        self.reveal(VGroup(frame(OX), L("output", 16, CYAN, BOLD).move_to([OX, GY + GS / 2 + 0.42, 0])), 0.3)

        def pics():
            tt = t.get_value(); g = Group()
            if tt < 10.9:
                t0, t1, out, _ = SCANS[0] if tt < 5.3 else SCANS[1]
                n = scanned(tt, t0, t1)
                mask = (np.arange(N * N) < n).reshape(N, N).astype(float)
            else:
                out, mask = OUT_EDGE, np.ones((N, N))
            g.add(grid_img(out, CYAN, mask).set(width=GS, height=GS).move_to([OX, GY, 0]))
            km = stage(tt, 11.5, 0.6)
            if km > 1e-3:
                for i, (m, col, name) in enumerate(MINIS):
                    g.add(grid_img(m, col).set(width=1.0, height=1.0).move_to([-1.3 + 1.7 * i, -2.0, 0]).set_opacity(km))
            return g
        self.add(fast_redraw(pics))

        def scene():
            tt = t.get_value(); g = VGroup()
            for t0, t1, out, k in SCANS:
                if t0 - 0.4 <= tt < t1 + 0.6:
                    n = scanned(tt, t0, t1)
                    idx = min(max(n - 1, 0), N * N - 1)
                    i, j = divmod(idx, N)
                    c = cell_xy(IX, i, j); co = cell_xy(OX, i, j)
                    kw = stage(tt, t0 - 0.4, 0.3) * (1 - stage(tt, t1 + 0.2, 0.3))
                    g.add(Square(3 * CS, stroke_color=AMBER, stroke_width=4).move_to([*c, 0]).set_stroke(opacity=kw))
                    g.add(Square(CS, stroke_color=AMBER, stroke_width=4).move_to([*co, 0]).set_stroke(opacity=kw))
            kk = K_BLUR if tt < 5.3 else K_EDGE
            ka = stage(tt, 0.5, 0.5)
            g.add(fo(VGroup(L("filter", 16, AMBER, BOLD), kern_tex(kk)).arrange(DOWN, buff=0.18).move_to([0, GY + 0.1, 0]), ka))
            g.add(fo(L("blur" if tt < 5.3 else "edges", 17, WHITE, BOLD).move_to([0, GY - 0.95, 0]), ka))
            km = stage(tt, 11.5, 0.6)
            for i, (m, col, name) in enumerate(MINIS):
                g.add(fo(Rectangle(width=1.0, height=1.0, stroke_color=col, stroke_width=2).move_to([-1.3 + 1.7 * i, -2.0, 0]), km))
                g.add(fo(L(name, 15, col, BOLD).move_to([-1.3 + 1.7 * i, -2.75, 0]), km))
            g.add(fo(L("learned\nfilters", 16, WHITE).move_to([-2.95, -2.0, 0]), km))
            return g
        self.add(fast_redraw(scene))
