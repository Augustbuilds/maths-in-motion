import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template2 import *

SRC = np.array([-3.5, 0.0]); BX = -1.1; SX = 2.6        # source, barrier, screen
D, LAM, A = 1.0, 0.16, 0.12                             # slit gap, wavelength, slit width
SY = [D / 2, -D / 2]
Y0, Y1 = -2.45, 2.4
LSCR = SX - BX


def intensity(y):
    b = np.pi * A * y / (LAM * LSCR)
    return np.cos(np.pi * D * y / (LAM * LSCR)) ** 2 * np.sinc(b / np.pi) ** 2


rng = np.random.default_rng(14)
NH = 5000
cand = rng.uniform(Y0 + 0.05, Y1 - 0.05, NH * 6)
keep = cand[rng.uniform(0, 1, len(cand)) < intensity(cand)][:NH]
HY = keep; HX = SX + rng.uniform(-0.12, 0.12, NH)
# arrival times: a slow trickle, then a flood
u = np.arange(NH)
HT = np.where(u < 14, 0.8 + u * 0.32, 0.8 + 14 * 0.32 + 15.0 * ((u - 14) / (NH - 14)) ** 0.55)
BINS = np.linspace(Y0, Y1, 50)

PX = 55
GX, GY = np.meshgrid(np.linspace(BX + 0.05, SX - 0.15, int((SX - 0.2 - BX) * PX)), np.linspace(Y1, Y0, int((Y1 - Y0) * PX)))
R1 = np.hypot(GX - BX, GY - SY[0]); R2 = np.hypot(GX - BX, GY - SY[1])


def waves(t, k):
    w = 2 * np.pi * 0.9
    f = np.cos(2 * np.pi * R1 / LAM - w * t) / np.sqrt(R1 + 0.3) + np.cos(2 * np.pi * R2 / LAM - w * t) / np.sqrt(R2 + 0.3)
    v = np.clip(f / 2.2, 0, 1)
    img = np.zeros(GX.shape + (4,), np.uint8)
    img[..., 0], img[..., 1], img[..., 2] = 0x22, 0xD3, 0xEE
    img[..., 3] = (200 * v * k).astype(np.uint8)
    im = ImageMobject(img); im.set_resampling_algorithm(RESAMPLING_ALGORITHMS["linear"])
    return im.stretch_to_fit_width(SX - 0.2 - BX).stretch_to_fit_height(Y1 - Y0).move_to([(BX + 0.05 + SX - 0.15) / 2, (Y0 + Y1) / 2, 0])


class P214DoubleSlit(WonderLoop2):
    SUBJECT = "Physics"
    TOPIC = "Double-Slit Experiment"
    HOOK = ("Fire single particles of light or electrons at a wall with two slits, one at a time. Each lands as one dot, "
            "seemingly at random. But after thousands, the dots form stripes, the pattern of two waves interfering. "
            "Each particle somehow went through both slits as a wave, and interfered with itself.")
    CAPS = [("fire particles at two slits, one at a time", WHITE, 0.3, 5.0),
            ("after thousands of hits, stripes appear", AMBER, 5.1, 11.0),
            ("each one passed through both slits, as a wave", CYAN, 11.1, 99)]
    FACTS = [("it works with electrons, atoms, even big molecules", WHITE),
             ("dark stripes are where the two waves cancel out", CYAN),
             ("Feynman called it the heart of quantum mechanics", AMBER)]

    def build(self):
        t = self.t
        bar = VGroup()
        cuts = sorted([Y0 - 0.1] + [s - A / 2 for s in SY] + [s + A / 2 for s in SY] + [Y1 + 0.1])
        for lo, hi in zip(cuts[0::2], cuts[1::2]):
            bar.add(Rectangle(width=0.14, height=hi - lo, stroke_width=0).set_fill(WHITE, 0.85).move_to([BX, (lo + hi) / 2, 0]))
        bar.add(Rectangle(width=0.06, height=Y1 - Y0, stroke_width=0).set_fill(WHITE, 0.25).move_to([SX + 0.18, (Y0 + Y1) / 2, 0]))
        bar.add(VGroup(Circle(0.2, stroke_width=0).set_fill(AMBER, 1), Circle(0.36, stroke_width=0).set_fill(AMBER, 0.25)).move_to([*SRC, 0]))
        self.reveal(bar, 0.1)
        self.reveal(VGroup(L("source", 15, AMBER).move_to([SRC[0], -0.55, 0]), L("two slits", 15, WHITE).move_to([BX, Y1 + 0.2, 0]).shift(DOWN * 0.0),
                           L("screen", 15, WHITE).move_to([SX, Y1 + 0.2, 0])), 0.3)

        def pics():
            tt = t.get_value(); g = Group()
            kw = stage(tt, 11.1, 1.0)
            if kw > 1e-3:
                g.add(waves(tt, kw))
            n = int(np.searchsorted(HT, tt))
            if n:
                g.add(raster(np.c_[HX[:n], HY[:n]], rgba(GREEN, 230), (SX - 0.2, SX + 0.2), (Y0, Y1), px_per_unit=90, dot=3))
            return g
        self.add(fast_redraw(pics))

        def scene():
            tt = t.get_value(); g = VGroup()
            n = int(np.searchsorted(HT, tt))
            # flying particles for the first slow hits
            for i in range(min(n + 1, 14)):
                f = (tt - (HT[i] - 0.45)) / 0.45
                if 0 <= f < 1:
                    sl = np.array([BX, SY[0] if HY[i] > 0 else SY[1]]); hit = np.array([HX[i], HY[i]])
                    p = SRC + (sl - SRC) * (f / 0.5) if f < 0.5 else sl + (hit - sl) * ((f - 0.5) / 0.5)
                    g.add(Dot([*p, 0], radius=0.07, color=AMBER))
                fl = (tt - HT[i]) / 0.4
                if 0 <= fl < 1:
                    g.add(Circle(0.05 + 0.25 * fl, stroke_color=GREEN, stroke_width=3).move_to([HX[i], HY[i], 0]).set_stroke(opacity=1 - fl))
            # histogram
            kh = stage(tt, 5.1, 0.5)
            if n > 20 and kh > 1e-3:
                h, _ = np.histogram(HY[:n], BINS)
                h = h / max(h.max(), 1)
                for j, v in enumerate(h):
                    if v > 0.01:
                        y = (BINS[j] + BINS[j + 1]) / 2
                        g.add(Rectangle(width=0.95 * v, height=(BINS[1] - BINS[0]) * 0.85, stroke_width=0).set_fill(GREEN, 0.75 * kh).move_to([SX + 0.32 + 0.475 * v, y, 0]))
            g.add(fo(VGroup(L("hits", 15, WHITE), L(f"{n:,}", 22, GREEN, BOLD)).arrange(DOWN, buff=0.05).move_to([-2.85, 1.6, 0]), stage(tt, 0.6, 0.4)))
            return g
        self.add(fast_redraw(scene))
