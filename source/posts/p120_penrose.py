import os, sys, cmath
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template2 import *
from PIL import Image, ImageDraw

PHI = (1 + 5 ** 0.5) / 2
LEVELS = [[]]
for i in range(10):
    B = cmath.rect(1, (2 * i - 1) * cmath.pi / 10); C = cmath.rect(1, (2 * i + 1) * cmath.pi / 10)
    if i % 2 == 0:
        B, C = C, B
    LEVELS[0].append((0, 0j, B, C))
for _ in range(6):
    out = []
    for col, A, B, C in LEVELS[-1]:
        if col == 0:
            P = A + (B - A) / PHI
            out += [(0, C, P, B), (1, P, C, A)]
        else:
            Q = B + (A - B) / PHI; R = B + (C - B) / PHI
            out += [(1, R, C, A), (1, Q, R, B), (0, R, Q, A)]
    LEVELS.append(out)
T_LEV = [0.6, 1.9, 3.2, 4.5, 5.8, 7.1, 8.4]
SIZE, RAD = 900, 2.45            # pixels, radius in scene units
CEN = np.array([0.0, 0.3])
C_THICK, C_THIN = (0xFF, 0xB0, 0x20), (0x22, 0xD3, 0xEE)


def tiling_image(level, rot, alpha):
    img = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0)); dr = ImageDraw.Draw(img)
    s = SIZE / 2 * 0.98; e = cmath.exp(1j * rot)
    tp = lambda z: ((z * e).real * s + SIZE / 2, -(z * e).imag * s + SIZE / 2)
    lw = max(1, int(4 - 0.5 * level))
    for col, A, B, C in LEVELS[level]:
        fill = C_THIN if col == 0 else C_THICK
        dr.polygon([tp(A), tp(B), tp(C)], fill=fill + (int(215 * alpha),))
    for col, A, B, C in LEVELS[level]:
        dr.line([tp(C), tp(A), tp(B)], fill=(0, 0, 0, int(255 * alpha)), width=lw)
    im = ImageMobject(np.array(img)); im.set_resampling_algorithm(RESAMPLING_ALGORITHMS["linear"])
    im.set_width(2 * RAD * 0.98 / 0.98)
    return im.move_to([*CEN, 0])


class P120Penrose(WonderLoop2):
    SUBJECT = "Maths"
    TOPIC = "Penrose Tiling"
    HOOK = ("Penrose tiling: just two diamond shapes, a fat one and a thin one, can cover a floor forever without the "
            "pattern ever repeating. Roger Penrose found it in 1974, and the ratio of fat to thin tiles is the golden "
            "ratio, 1.618…")
    CAPS = [("two tiles: a fat diamond and a thin one", WHITE, 0.3, 4.4),
            ("split them again and again: it keeps fitting", CYAN, 4.5, 9.4),
            ("it fills the plane forever, never repeating", GREEN, 9.5, 99)]
    FACTS = [("fat tiles ÷ thin tiles → the golden ratio, 1.618…", AMBER),
             ("nature does it too: 'quasicrystals' won a Nobel Prize in 2011", CYAN),
             ("Penrose later won a Nobel Prize for his work on black holes", WHITE)]

    def build(self):
        t = self.t

        def scene():
            tt = t.get_value(); g = Group()
            lev = max(i for i, s in enumerate(T_LEV) if tt >= s) if tt >= T_LEV[0] else 0
            f = stage(tt, T_LEV[lev], 0.6)
            rot = 0.04 * max(tt - 9.5, 0)
            if lev > 0 and f < 1:
                g.add(tiling_image(lev - 1, rot, 1 - f))
            g.add(tiling_image(lev, rot, f * stage(tt, 0.3, 0.6) if lev == 0 else f))
            return g
        self.add(fast_redraw(scene))

        def counts():
            tt = t.get_value(); k = stage(tt, 9.8, 0.6)
            if k < 1e-3:
                return VGroup()
            lv = LEVELS[6]
            thick = sum(1 for c, *_ in lv if c == 1) / 2; thin = sum(1 for c, *_ in lv if c == 0) / 2
            return fo(VGroup(L(f"{thick:.0f} fat", 22, AMBER, BOLD), L("÷", 22, WHITE), L(f"{thin:.0f} thin", 22, CYAN, BOLD),
                             L(f"= {thick / thin:.3f}", 22, GREEN, BOLD)).arrange(RIGHT, buff=0.2).move_to([0, -2.6, 0]), k)
        self.add(fast_redraw(counts))
