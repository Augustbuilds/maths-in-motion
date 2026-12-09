import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template2 import *
from scipy.optimize import brentq
from skimage import measure

MU = 0.04                                   # Earth's share of the mass, exaggerated so the pattern is visible
D = 2.35                                     # Sun-Earth distance on screen
CEN = np.array([0.0, 0.05])
SUN = CEN + np.array([-MU * D, 0]); EARTH = CEN + np.array([(1 - MU) * D, 0])


def omega(x, y):
    r1 = np.hypot(x + MU, y); r2 = np.hypot(x - 1 + MU, y)
    return 0.5 * (x * x + y * y) + (1 - MU) / r1 + MU / r2


def dOx(x):
    return x - (1 - MU) * (x + MU) / abs(x + MU) ** 3 - MU * (x - 1 + MU) / abs(x - 1 + MU) ** 3


LP = {"L1": (brentq(dOx, 0.2, 1 - MU - 1e-3), 0.0), "L2": (brentq(dOx, 1 - MU + 1e-3, 2.0), 0.0),
      "L3": (brentq(dOx, -2.0, -MU - 1e-3), 0.0), "L4": (0.5 - MU, np.sqrt(3) / 2), "L5": (0.5 - MU, -np.sqrt(3) / 2)}


def scr(p):
    return CEN + np.array(p) * D


# contour lines of the effective potential (in normalised units), converted to screen paths
xs = np.linspace(-1.7, 1.7, 420); ys = np.linspace(-1.25, 1.25, 320)
X, Y = np.meshgrid(xs, ys)
Z = np.clip(omega(X, Y), 0, 2.2)
O4 = omega(*LP["L4"])
LEVELS = [O4 + 0.006, O4 + 0.02, O4 + 0.045, omega(*LP["L3"]), omega(*LP["L2"]), omega(*LP["L1"])]
PATHS = []
for lv in LEVELS:
    for c in measure.find_contours(Z, lv):
        if len(c) < 12:
            continue
        pts = np.c_[np.interp(c[:, 1], np.arange(len(xs)), xs), np.interp(c[:, 0], np.arange(len(ys)), ys)]
        P = np.array([scr(p) for p in pts[::3]])
        ok = (np.abs(P[:, 0]) < 3.95) & (P[:, 1] > -2.95) & (P[:, 1] < 2.45)
        start = None
        for i, o in enumerate(list(ok) + [False]):
            if o and start is None:
                start = i
            if not o and start is not None:
                if i - start > 3:
                    PATHS.append(P[start:i])
                start = None


class P183Lagrange(WonderLoop2):
    SUBJECT = "Space"
    TOPIC = "Lagrange Points"
    HOOK = ("Lagrange points are five spots where the pulls of the Sun and Earth balance with the circling motion, so a "
            "spacecraft placed there keeps its position relative to both. Space telescopes park at L2, a million and a "
            "half kilometres beyond Earth, and swarms of asteroids gather at the L4 and L5 points of Jupiter.")
    CAPS = [("the Sun and Earth circle together", WHITE, 0.3, 4.7),
            ("5 points where gravity and the circling balance", CYAN, 4.8, 9.6),
            ("L2 hosts telescopes; L4 and L5 collect asteroids", GREEN, 9.7, 99)]
    FACTS = [("the Webb telescope circles the Sun–Earth L2 point", WHITE),
             ("L2 is about 1.5 million km beyond Earth", AMBER),
             ("Jupiter's L4 and L5 hold thousands of 'Trojan' asteroids", CYAN)]

    def build(self):
        t = self.t
        self.reveal(VGroup(Circle(0.32, stroke_width=0).set_fill(AMBER, 1).move_to([*SUN, 0]),
                           L("Sun", 17, BLACK, BOLD).move_to([*SUN, 0])), 0.1)
        self.reveal(DashedVMobject(Circle(np.linalg.norm(EARTH - CEN)).move_to([*CEN, 0]), num_dashes=70).set_stroke(WHITE, 2, opacity=0.35), 0.3)
        self.reveal(VGroup(*[VMobject(stroke_color=CYAN, stroke_width=1.6, stroke_opacity=0.55).set_points_as_corners([[*p, 0] for p in P]) for P in PATHS]), 4.8, 1.2)

        def scene():
            tt = t.get_value(); g = VGroup()
            # Earth, with an orbit arrow showing the circling
            g.add(Circle(0.14, stroke_width=0).set_fill(CYAN, 1).move_to([*EARTH, 0]))
            g.add(L("Earth", 16, CYAN, BOLD).move_to([*(EARTH + np.array([0.0, -0.35])), 0]))
            ka = stage(tt, 0.8, 0.5) * (1 - 0.6 * stage(tt, 4.8, 0.5))
            ang = 0.25 + 0.15 * np.sin(1.5 * tt)
            R = np.linalg.norm(EARTH - CEN)
            g.add(fo(VGroup(Arc(radius=R, start_angle=0.08, angle=0.55, arc_center=[*CEN, 0], stroke_color=WHITE, stroke_width=4),
                            Arrow([*(CEN + R * np.array([np.cos(0.55), np.sin(0.55)])), 0], [*(CEN + R * np.array([np.cos(0.68), np.sin(0.68)])), 0],
                                  buff=0, stroke_width=4, color=WHITE, max_tip_length_to_length_ratio=1)), ka))
            # the five points
            for i, (name, p) in enumerate(LP.items()):
                k = stage(tt, 5.2 + 0.6 * i, 0.4)
                if k < 1e-3:
                    continue
                s = scr(p)
                g.add(VGroup(Line([s[0] - 0.1, s[1] - 0.1, 0], [s[0] + 0.1, s[1] + 0.1, 0], stroke_color=AMBER, stroke_width=4),
                             Line([s[0] - 0.1, s[1] + 0.1, 0], [s[0] + 0.1, s[1] - 0.1, 0], stroke_color=AMBER, stroke_width=4)).set_opacity(k))
                off = {"L1": (-0.05, 0.32), "L2": (0.0, 0.32), "L3": (0, 0.32), "L4": (0, 0.32), "L5": (0, -0.32)}[name]
                g.add(fo(L(name, 20, AMBER, BOLD).move_to([s[0] + off[0], s[1] + off[1], 0]), k))
            # telescope circling L2, trojans swaying around L4 and L5
            kt = stage(tt, 10.0, 0.6)
            if kt > 1e-3:
                s = scr(LP["L2"])
                q = s + np.array([0.12 * np.cos(1.6 * tt), 0.28 * np.sin(1.6 * tt)])
                g.add(Ellipse(width=0.24, height=0.56, stroke_color=GREEN, stroke_width=1.5).move_to([*s, 0]).set_stroke(opacity=0.6 * kt))
                g.add(Square(0.1, stroke_width=0).set_fill(GREEN, kt).move_to([*q, 0]))
                g.add(fo(L("telescope", 16, GREEN, BOLD).move_to([s[0] - 0.05, s[1] + 0.62, 0]), kt))
                rng = np.random.default_rng(3)
                for name in ("L4", "L5"):
                    c = scr(LP[name])
                    for j in range(16):
                        a0 = rng.uniform(0, 2 * np.pi); r0 = rng.uniform(0.08, 0.38)
                        ph = rng.uniform(0, 2 * np.pi)
                        tang = np.array([-(c - CEN)[1], (c - CEN)[0]]); tang /= np.linalg.norm(tang)
                        p = c + r0 * np.array([np.cos(a0), np.sin(a0)]) * 0.5 + tang * 0.25 * np.sin(0.8 * tt + ph)
                        g.add(Dot([*p, 0], radius=0.035, color=WHITE).set_opacity(0.85 * kt))
            return g
        self.add(fast_redraw(scene))
