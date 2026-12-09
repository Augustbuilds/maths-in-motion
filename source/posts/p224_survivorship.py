import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template2 import *

PX = -0.85                                  # plane centre line (nose up)
FUS = [[PX - 0.28, -2.15], [PX - 0.3, 1.35], [PX - 0.18, 1.85], [PX, 2.05], [PX + 0.18, 1.85], [PX + 0.3, 1.35], [PX + 0.28, -2.15], [PX, -2.35]]
WING = [[PX - 0.28, 0.85], [PX - 2.75, 0.35], [PX - 2.75, 0.0], [PX - 0.28, 0.05], [PX + 0.28, 0.05], [PX + 2.75, 0.0], [PX + 2.75, 0.35], [PX + 0.28, 0.85]]
TAIL = [[PX - 0.25, -1.55], [PX - 1.1, -1.95], [PX - 1.1, -2.15], [PX + 1.1, -2.15], [PX + 1.1, -1.95], [PX + 0.25, -1.55]]
ENG = [np.array([PX + s * d, 0.48]) for s in (-1, 1) for d in (0.95, 1.85)]
COCK = np.array([PX, 1.55])


def inside(poly, p):
    x, y = p; n = len(poly); c = False
    for i in range(n):
        x1, y1 = poly[i]; x2, y2 = poly[(i + 1) % n]
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1 + 1e-12) + x1:
            c = not c
    return c


rng = np.random.default_rng(24)
HOLES = []
while len(HOLES) < 150:
    p = np.array([rng.uniform(PX - 2.8, PX + 2.8), rng.uniform(-2.3, 2.0)])
    if not (inside(WING, p) or inside(FUS, p) or inside(TAIL, p)):
        continue
    if any(np.linalg.norm(p - e) < 0.36 for e in ENG) or np.linalg.norm(p - COCK) < 0.42:
        continue
    HOLES.append(p)
HOLES = np.array(HOLES); HT = np.linspace(0.6, 6.0, len(HOLES)) + rng.uniform(0, 0.3, len(HOLES))


class P224Survivorship(WonderLoop2):
    SUBJECT = "Maths"
    TOPIC = "Survivorship Bias"
    HOOK = ("In World War II, planes came back riddled with bullet holes on the wings and body, so the plan was to add "
            "armour there. The statistician Abraham Wald said no: armour the places with no holes. Planes hit in the "
            "engines or cockpit never made it back to be counted. The missing data was the real story.")
    CAPS = [("bombers came back covered in bullet holes", WHITE, 0.3, 5.0),
            ("so add armour where the holes are?", AMBER, 5.1, 11.0),
            ("no: planes hit here never came back", GREEN, 11.1, 99)]
    FACTS = [("Abraham Wald worked this out in the 1940s", WHITE),
             ("we only see the ones that survived to be counted", AMBER),
             ("the same trap hides in success stories and old buildings", CYAN)]

    def build(self):
        t = self.t
        plane = VGroup(Polygon(*[[*p, 0] for p in WING], stroke_color=WHITE, stroke_width=3).set_fill(WHITE, 0.08),
                       Polygon(*[[*p, 0] for p in TAIL], stroke_color=WHITE, stroke_width=3).set_fill(WHITE, 0.08),
                       Polygon(*[[*p, 0] for p in FUS], stroke_color=WHITE, stroke_width=3).set_fill(BLACK, 1))
        for e in ENG:
            plane.add(Ellipse(width=0.42, height=0.62, stroke_color=WHITE, stroke_width=3).set_fill(BLACK, 1).move_to([*e, 0]))
        plane.add(Ellipse(width=0.34, height=0.5, stroke_color=WHITE, stroke_width=2.5).set_fill(CYAN, 0.25).move_to([*COCK, 0]))
        self.reveal(plane, 0.1)

        def scene():
            tt = t.get_value(); g = VGroup()
            # holes
            for p, ht in zip(HOLES, HT):
                k = stage(tt, ht, 0.15)
                if k > 1e-3:
                    g.add(Dot([*p, 0], radius=0.055, color=PINK).set_opacity(k))
            kc = stage(tt, 0.6, 0.4)
            n = int(np.sum(HT <= tt))
            g.add(fo(VGroup(L("holes counted", 15, WHITE), L(str(n), 26, PINK, BOLD)).arrange(DOWN, buff=0.05).move_to([3.1, 1.75, 0]), kc))
            # wrong idea: armour the holes
            ka = stage(tt, 5.3, 0.5) * (1 - stage(tt, 10.9, 0.5))
            if ka > 1e-3:
                for poly in (WING, TAIL):
                    g.add(Polygon(*[[*p, 0] for p in poly], stroke_color=AMBER, stroke_width=5).set_fill(AMBER, 0.18).set_stroke(opacity=ka).set_fill(opacity=0.18 * ka))
                g.add(fo(VGroup(L("armour", 18, AMBER, BOLD), L("the holes?", 18, AMBER, BOLD)).arrange(DOWN, buff=0.05).move_to([3.1, 0.35, 0]), ka))
            # right idea: armour where there are no holes
            kr = stage(tt, 11.3, 0.5)
            if kr > 1e-3:
                pulse = 1 + 0.06 * np.sin(5 * tt)
                for c, w, h in [(e, 0.62, 0.84) for e in ENG] + [(COCK, 0.56, 0.72)]:
                    g.add(Ellipse(width=w * pulse, height=h * pulse, stroke_color=GREEN, stroke_width=5).set_fill(GREEN, 0.25).move_to([*c, 0])
                          .set_stroke(opacity=kr).set_fill(opacity=0.25 * kr))
                g.add(fo(VGroup(L("armour", 18, GREEN, BOLD), L("the clean", 18, GREEN, BOLD), L("spots", 18, GREEN, BOLD)).arrange(DOWN, buff=0.05).move_to([3.15, 0.3, 0]), kr))
                kl = stage(tt, 13.0, 0.6)
                ghosts = VGroup()
                for j, (gx, gy) in enumerate(((2.8, -1.15), (3.5, -1.45), (3.0, -1.9))):
                    ghosts.add(VGroup(Polygon([gx - 0.32, gy, 0], [gx + 0.32, gy, 0], [gx, gy + 0.08, 0], stroke_color=PINK, stroke_width=2),
                                      Line([gx, gy - 0.28, 0], [gx, gy + 0.22, 0], stroke_color=PINK, stroke_width=3)).rotate(0.4 * (j - 1)))
                g.add(fo(ghosts, kl * 0.7))
                g.add(fo(VGroup(L("hit there:", 15, PINK, BOLD), L("never returned", 15, PINK, BOLD)).arrange(DOWN, buff=0.04).move_to([3.1, -2.65, 0]), kl))
            return g
        self.add(fast_redraw(scene))
