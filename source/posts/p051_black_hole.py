import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template import *

C0 = np.array([0.0, 0.75]); TE = 1.05; RS = 0.42
XR, YR = (-4.0, 4.0), (-1.55, 3.05)
D = 19.0
T_LENS, T_GAL = 3.2, 7.0
rng = np.random.default_rng(12)
NS = 1400
STARS = np.column_stack([rng.uniform(-6, 6, NS), rng.uniform(YR[0] - 1, YR[1] + 1, NS)])
BR = rng.uniform(0.6, 1, NS)
GAL = rng.normal(0, 0.16, (350, 2))


def lens(src, k):
    """point-lens images of source points (relative to lens centre). k = lens strength 0..1."""
    b = src - C0
    r = np.linalg.norm(b, axis=1) + 1e-9
    te2 = (TE * k) ** 2
    tp = (r + np.sqrt(r ** 2 + 4 * te2)) / 2
    tm = (r - np.sqrt(r ** 2 + 4 * te2)) / 2
    u = b / r[:, None]
    return C0 + u * tp[:, None], C0 + u * tm[:, None]


class P051BlackHole(WonderLoop):
    SUBJECT = "Space"
    TOPIC = "Black Hole"
    DURATION = D
    HOOK = ("A black hole is so heavy it bends light itself. Stars behind it get stretched and doubled, and when "
            "a galaxy lines up perfectly, its light wraps into a glowing ring.")

    def build(self):
        t = self.t

        def sky():
            tt = t.get_value(); fk = self.kf()
            k = stage(tt, T_LENS, 2.0)
            src = STARS + np.array([-0.18 * tt, 0])
            src[:, 0] = (src[:, 0] + 6) % 12 - 6
            a, b = lens(src, k)
            pts = [a, b]; cols = []
            op = stage(tt, 0.3, 1.0) * fk
            c1 = np.array([rgba(WHITE, int(255 * op * v)) for v in BR])
            c2 = np.array([rgba(WHITE, int(255 * op * v * 0.55 * k)) for v in BR])
            allp = np.vstack([a, b]); allc = np.vstack([c1, c2])
            # background galaxy drifting behind the hole
            g = stage(tt, T_GAL - 1.0, 1.0)
            if g > 0:
                gx = -3.2 + 0.55 * (tt - (T_GAL - 1.0))
                gsrc = GAL + np.array([min(gx, 0.0), C0[1] + 0.02])
                ga, gb = lens(gsrc, k)
                gcol = np.array([rgba(CYAN, int(255 * g * fk))] * len(GAL))
                allp = np.vstack([allp, ga, gb]); allc = np.vstack([allc, gcol, gcol])
            keep = (np.linalg.norm(allp - C0, axis=1) > RS * stage(tt, 1.6, 1.0)) & (allp[:, 0] > XR[0]) & (allp[:, 0] < XR[1]) & (allp[:, 1] > YR[0]) & (allp[:, 1] < YR[1])
            return Group(raster(allp[keep], allc[keep], XR, YR, dot=3))
        self.add(redraw_group(sky))

        def hole():
            tt = t.get_value(); fk = self.k(1.6, 1.0)
            c = np.array([C0[0], C0[1], 0])
            ring = Circle(radius=RS * 1.5, stroke_color=AMBER, stroke_width=3).move_to(c)
            return VGroup(ring.copy().set_stroke(AMBER, 16, opacity=0.18 * fk), ring.set_stroke(opacity=0.9 * fk),
                          Circle(radius=RS, stroke_width=0, fill_color=BLACK, fill_opacity=fk).move_to(c))
        self.add(always_redraw(hole))
        self.reveal(T("event horizon: nothing escapes", size=15, color=AMBER).move_to([2.1, C0[1] + 1.05, 0]), 2.4)
        self.reveal(T("light bends around it", size=17, opacity=0.8).move_to([0, 3.05, 0]), T_LENS)
        self.reveal(T("a galaxy behind it becomes a ring", size=16, color=CYAN).move_to([0, -1.9, 0]), T_GAL + 3.0)
        eq = MathTex(r"r_s", "=", r"\frac{2GM}{c^2}", font_size=40, color=WHITE)
        eq[0].set_color(AMBER)
        eq.move_to([-1.6, -2.95, 0])
        self.reveal(eq, T_GAL + 4.0)
        self.reveal(T("the size of the point of no return", size=15, opacity=0.6).move_to([1.5, -2.95, 0]), T_GAL + 4.3)
