import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template2 import *

COLS, ROWS, SP = 40, 25, 0.152
X0, Y1 = -(COLS - 1) * SP / 2, 2.4
PTS = np.array([[X0 + (i % COLS) * SP, Y1 - (i // COLS) * SP] for i in range(COLS * ROWS)])
rng = np.random.default_rng(12)
idx = rng.permutation(1000)
SICK = idx[:10]; HEALTHY = idx[10:]
POS_SICK = SICK[:9]; POS_HEALTHY = HEALTHY[:99]
IS_SICK = np.zeros(1000, bool); IS_SICK[SICK] = True
IS_POS = np.zeros(1000, bool); IS_POS[POS_SICK] = True; IS_POS[POS_HEALTHY] = True
PX = 135
XR, YR = (-3.3, 3.3), (Y1 - ROWS * SP, Y1 + SP)


def disk(r, R=None):
    R = R or r
    yy, xx = np.mgrid[-R:R + 1, -R:R + 1]
    return (xx ** 2 + yy ** 2 <= r * r + r)


D_IN, D_BIG, D_RING = disk(5), disk(7), disk(10) & ~disk(8, 10)


def dots_image(cols_in, ring_mask, ring_col):
    w = int((XR[1] - XR[0]) * PX); h = int((YR[1] - YR[0]) * PX)
    img = np.zeros((h, w, 4), np.uint8)
    xs = ((PTS[:, 0] - XR[0]) * PX).astype(int); ys = ((YR[1] - PTS[:, 1]) * PX).astype(int)
    for i in range(len(PTS)):
        x, y = xs[i], ys[i]
        if ring_mask[i]:
            sub = img[y - 10:y + 11, x - 10:x + 11]; sub[D_RING] = ring_col
        if IS_SICK[i]:
            sub = img[y - 7:y + 8, x - 7:x + 8]; sub[D_BIG] = cols_in[i]
        else:
            sub = img[y - 5:y + 6, x - 5:x + 6]; sub[D_IN] = cols_in[i]
    im = ImageMobject(img); im.set_resampling_algorithm(RESAMPLING_ALGORITHMS["linear"])
    im.stretch_to_fit_width(XR[1] - XR[0]).stretch_to_fit_height(YR[1] - YR[0])
    return im.move_to([(XR[0] + XR[1]) / 2, (YR[0] + YR[1]) / 2, 0])


class P126Bayes(WonderLoop2):
    SUBJECT = "Maths"
    TOPIC = "Bayes' Theorem"
    HOOK = ("Bayes' theorem: a disease affects 1 in 100 people and a test is 90% accurate. You test positive. Chance you're "
            "sick? Not 90%: only about 8%. In 1,000 people the test flags 9 sick people but also 99 healthy ones.")
    CAPS = [("1,000 people: 10 have a rare disease", PINK, 0.3, 4.6),
            ("a 90%-accurate test flags 108 of them", AMBER, 4.7, 9.6),
            ("test positive? Only 9 of those 108 are sick", GREEN, 9.7, 99)]
    FACTS = [("rare things stay fairly rare, even after a positive test", WHITE),
             ("that's why doctors retest before a diagnosis", CYAN),
             ("Thomas Bayes worked this out in the 1700s", AMBER)]

    def build(self):
        t = self.t

        def scene():
            tt = t.get_value(); g = Group(); a = stage(tt, 0.1, 0.8)
            ks = stage(tt, 1.4, 0.8); kp = stage(tt, 5.0, 0.8); kd = stage(tt, 10.0, 0.8)
            base = np.array([0xF4, 0xF4, 0xF5]); pink = np.array([0xFF, 0x4D, 0x8D]); amber = np.array([0xFF, 0xB0, 0x20])
            cols = np.zeros((1000, 4), np.uint8)
            for i in range(1000):
                if IS_SICK[i]:
                    c = base * (1 - ks) + pink * ks; al = 1.0
                elif IS_POS[i]:
                    c = base * (1 - kp) + amber * kp; al = 0.5 + 0.5 * kp
                else:
                    c = base; al = 0.5
                if kd > 0 and not IS_POS[i]:
                    al *= (1 - 0.8 * kd)
                cols[i] = [*c.astype(np.uint8), int(255 * al * a)]
            ring = rgba(AMBER, int(255 * kp))
            g.add(dots_image(cols, (IS_POS & IS_SICK) if kp > 1e-3 else np.zeros(1000, bool), ring))
            return g
        self.add(fast_redraw(scene))
        leg = VGroup(VGroup(Dot(radius=0.07, color=PINK), L("sick", 18, PINK)).arrange(RIGHT, buff=0.1),
                     VGroup(Dot(radius=0.07, color=WHITE).set_opacity(0.6), L("healthy", 18, WHITE)).arrange(RIGHT, buff=0.1),
                     VGroup(Dot(radius=0.07, color=AMBER), L("tests positive", 18, AMBER)).arrange(RIGHT, buff=0.1)
                     ).arrange(RIGHT, buff=0.5).move_to([0, -1.6, 0])
        self.reveal(leg[0], 1.4); self.reveal(leg[1], 0.6); self.reveal(leg[2], 5.0)
        row = VGroup(L("positive & sick:", 20, WHITE), L("9", 26, PINK, BOLD), L("positive & healthy:", 20, WHITE), L("99", 26, AMBER, BOLD)
                     ).arrange(RIGHT, buff=0.18).move_to([0, -2.15, 0])
        self.reveal(row, 7.2)
        res = VGroup(L("9 ÷ 108 ≈", 26, WHITE, BOLD), L("8%", 34, GREEN, BOLD), L("chance you're sick", 20, WHITE)).arrange(RIGHT, buff=0.2).move_to([0, -2.8, 0])
        self.reveal(res, 10.6)
