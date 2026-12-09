import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template2 import *

BX0, BX1, BY0, BY1 = -3.3, 3.3, -1.45, 2.45
rng = np.random.default_rng(8)
cols, rows = 8, 6
SLOTS = np.array([[BX0 + (i + 0.5) * (BX1 - BX0) / cols + rng.uniform(-0.18, 0.18),
                   BY0 + (j + 0.5) * (BY1 - BY0) / rows + rng.uniform(-0.12, 0.12)] for j in range(rows) for i in range(cols)])
NS = len(SLOTS); ANG = rng.uniform(-0.5, 0.5, NS); PH = rng.uniform(0, 6.28, NS)
G0, GD, NG = 2.6, 1.45, 6
TR = [rng.uniform(0, 1, NS)]; DOOM = []
for g in range(NG):
    tr = TR[-1]
    p = 0.02 + 0.95 * tr                     # light moths stand out on dark bark
    doom = rng.uniform(0, 1, NS) < p
    surv = np.where(~doom)[0]
    child = tr.copy()
    for i in np.where(doom)[0]:
        child[i] = np.clip(tr[rng.choice(surv)] + rng.normal(0, 0.04), 0, 1)
    DOOM.append(doom); TR.append(child)


def moth(p, ang, tr, a, flap):
    br = 0.16 + 0.84 * tr
    g = VGroup()
    for s in (-1, 1):
        g.add(Ellipse(width=0.2, height=0.3 * flap, stroke_width=0).set_fill(WHITE, br * a).move_to([s * 0.1, 0, 0]))
    g.add(Line([0, -0.12, 0], [0, 0.14, 0], stroke_color=BLACK, stroke_width=3, stroke_opacity=a))
    return g.rotate(ang).move_to([*p, 0])


def state(t):
    """(traits shown, generation index, phase inside generation)"""
    if t < G0:
        return 0, None
    g = int((t - G0) / GD)
    if g >= NG:
        return NG, None
    return g, (t - G0) / GD - g


class P159NaturalSelection(WonderLoop2):
    SUBJECT = "Biology"
    TOPIC = "Natural Selection"
    HOOK = ("Natural selection in six generations: moths on dark, sooty bark come in light and dark. Birds spot the light "
            "ones first, so dark moths survive and have the next generation. Nobody chooses: the population just turns dark.")
    CAPS = [("moths on dark bark: some light, some dark", WHITE, 0.3, 2.5),
            ("birds spot the light ones first", PINK, 2.6, 6.9),
            ("survivors pass their colour to their young", CYAN, 7.0, 11.4),
            ("generation 7: the moths match the bark", GREEN, 11.5, 99)]
    FACTS = [("this really happened to peppered moths in industrial England", WHITE),
             ("nobody designs it: survival does the choosing", GREEN),
             ("the same process shaped every living thing on Earth", AMBER)]

    def build(self):
        t = self.t
        self.reveal(RoundedRectangle(corner_radius=0.15, width=BX1 - BX0 + 0.2, height=BY1 - BY0 + 0.2, stroke_width=0)
                    .set_fill(WHITE, 0.07).move_to([(BX0 + BX1) / 2, (BY0 + BY1) / 2, 0]), 0.1)

        def scene():
            tt = t.get_value(); g = VGroup(); a = stage(tt, 0.2, 0.7)
            gi, ph = state(tt)
            for i in range(NS):
                flap = 0.85 + 0.15 * np.sin(5 * tt + PH[i])
                if ph is None:
                    g.add(moth(SLOTS[i], ANG[i], TR[gi][i], a, flap)); continue
                old, new, doomed = TR[gi][i], TR[gi + 1][i], DOOM[gi][i]
                if not doomed:
                    g.add(moth(SLOTS[i], ANG[i], old, a, flap)); continue
                if ph < 0.62:
                    g.add(moth(SLOTS[i], ANG[i], old, a * (1 - smooth01((ph - 0.42) / 0.2)), flap))
                    kr = smooth01((ph - 0.05) / 0.2) * (1 - smooth01((ph - 0.45) / 0.15))
                    if kr > 1e-3:
                        g.add(Circle(0.24, stroke_color=PINK, stroke_width=4, stroke_opacity=kr).move_to([*SLOTS[i], 0]))
                else:
                    g.add(moth(SLOTS[i], ANG[i], new, a * smooth01((ph - 0.7) / 0.25), flap))
            # generation + average colour meter
            gen = 1 + (gi if ph is None else gi + (ph > 0.7))
            kg = stage(tt, 2.4, 0.5)
            if kg > 1e-3:
                g.add(fo(VGroup(L("generation", 17, WHITE), L(str(min(gen, NG + 1)), 30, AMBER, BOLD)).arrange(DOWN, buff=0.06)
                         .move_to([-2.65, -2.4, 0]), kg))
            mean = TR[gi].mean() if ph is None else TR[gi].mean() * (1 - smooth01((ph - 0.7) / 0.25)) + TR[gi + 1].mean() * smooth01((ph - 0.7) / 0.25)
            x0, w = -1.6, 4.6
            for k in range(24):
                g.add(Rectangle(width=w / 24 + 0.005, height=0.3, stroke_width=0).set_fill(WHITE, (0.16 + 0.84 * k / 23) * a)
                      .move_to([x0 + w * (k + 0.5) / 24, -2.35, 0]))
            xm = x0 + w * mean
            g.add(Triangle(color=GREEN).scale(0.13).rotate(np.pi).set_fill(GREEN, a).set_stroke(width=0).move_to([xm, -2.08, 0]))
            g.add(fo(L("average colour", 17, GREEN).move_to([xm, -1.85, 0]), a))
            g.add(fo(L("dark", 17, WHITE).move_to([x0 + 0.3, -2.72, 0]), a * 0.8), fo(L("light", 17, WHITE).move_to([x0 + w - 0.3, -2.72, 0]), a * 0.8))
            return g
        self.add(fast_redraw(scene))

        def claim():
            k = stage(self.t.get_value(), 11.9, 0.7)
            m = VGroup(L("light", 30, WHITE, BOLD), L("→", 30, WHITE), L("dark", 30, GREEN, BOLD), L("in 6 generations", 24, WHITE)).arrange(RIGHT, buff=0.2).move_to([0, 0.5, 0])
            bg = RoundedRectangle(corner_radius=0.15, width=m.width + 0.5, height=m.height + 0.4, stroke_color=GREEN, stroke_width=2).set_fill(BLACK, 0.85)
            return fade_group(VGroup(bg.move_to(m), m), k)
        self.add(fast_redraw(claim))
