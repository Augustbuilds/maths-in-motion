import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template import *

D = 16.0
BASE = np.array([-1.15, -0.5, 0])      # leaf base (stem joins here)
TIP = np.array([2.0, 2.2, 0])
LEAF_C = (BASE + TIP) / 2
SUN = np.array([-3.05, 2.75, 0])


def fade(s, a=0.12, b=0.16):
    return smooth01(s / a) * smooth01((1 - s) / b)


def stream(path, n, laps, t, make, spin=0.0):
    """n particles evenly spaced along path; 'laps' whole trips per loop -> seamless."""
    g = VGroup()
    for i in range(n):
        s = (i / n + laps * t / D) % 1
        m = make(s, i)
        m.rotate(spin * TAU * (s + i * 0.37))
        m.move_to(path.point_from_proportion(s))
        m.set_opacity(fade(s) * (m.base_op if hasattr(m, "base_op") else 1))
        g.add(m)
    return g


# ---- molecules (one colour each; same colours as the equation) ----
def co2(*_):
    return VGroup(Dot(LEFT * 0.13, radius=0.055, color=WHITE), Dot(radius=0.075, color=WHITE),
                  Dot(RIGHT * 0.13, radius=0.055, color=WHITE))


def h2o(*_):
    o = Dot(radius=0.075, color=CYAN)
    h1 = Dot(np.array([-0.1, -0.08, 0]), radius=0.045, color=CYAN)
    h2 = Dot(np.array([0.1, -0.08, 0]), radius=0.045, color=CYAN)
    return VGroup(o, h1, h2)


def o2(*_):
    return VGroup(Dot(LEFT * 0.06, radius=0.065, color=PINK), Dot(RIGHT * 0.06, radius=0.065, color=PINK))


def glucose(*_):
    return RegularPolygon(6, radius=0.13, stroke_color=GREEN, stroke_width=3,
                          fill_color=GREEN, fill_opacity=0.25)


def photon(direction):
    def make(*_):
        xs = np.linspace(-0.2, 0.2, 30)
        pts = [[x, 0.05 * np.sin(x * 40), 0] for x in xs]
        w = VMobject(stroke_color=AMBER, stroke_width=3).set_points_smoothly(pts)
        w.rotate(np.arctan2(direction[1], direction[0]))
        return w
    return make


class P005Photosynthesis(WonderLoop):
    SUBJECT = "Science"
    TOPIC = "Photosynthesis"
    DURATION = D
    HOOK = ("Every leaf is a solar-powered kitchen. It takes in light, air and water and turns them "
            "into sugar, then breathes out the oxygen you're breathing right now.")

    def build(self):
        t = self.t

        # ---- leaf ----
        axis = (TIP - BASE) / np.linalg.norm(TIP - BASE); nrm = np.array([-axis[1], axis[0], 0])
        Lf = np.linalg.norm(TIP - BASE)
        us = np.linspace(0, 1, 60)
        half = lambda u: 0.95 * np.sin(PI * u) ** 0.85 * (1 - 0.25 * u)
        side1 = [BASE + axis * Lf * u + nrm * half(u) for u in us]
        side2 = [BASE + axis * Lf * u - nrm * half(u) for u in us[::-1]]
        leaf = VMobject(stroke_color=GREEN, stroke_width=4, fill_color=GREEN, fill_opacity=0.10)
        leaf.set_points_smoothly(side1 + side2[1:])
        rib = Line(BASE, TIP, stroke_color=GREEN, stroke_width=2.5, stroke_opacity=0.6)
        veins = VGroup()
        for f in (0.25, 0.45, 0.65):
            p = BASE + f * (TIP - BASE)
            for sgn in (1, -1):
                w = half(f + 0.12) * 0.8
                veins.add(Line(p, p + axis * 0.45 + sgn * nrm * w, stroke_color=GREEN,
                               stroke_width=1.8, stroke_opacity=0.4))
        leaf_glow = leaf.copy().set_fill(opacity=0).set_stroke(GREEN, 14, opacity=0.15)
        stem = CubicBezier(BASE, BASE + np.array([0.05, -0.6, 0]), np.array([-0.85, -1.6, 0]),
                           np.array([-0.88, -2.3, 0]), stroke_color=GREEN, stroke_width=6, stroke_opacity=0.7)

        # ---- sun (rays turn exactly 1/8 turn per loop -> seamless) ----
        def sun():
            a = (TAU / 8) * t.get_value() / D
            core = Dot(SUN, radius=0.3, color=AMBER)
            halo = Dot(SUN, radius=0.48, color=AMBER).set_opacity(0.15)
            rays = VGroup(*[Line(SUN + 0.42 * np.array([np.cos(a + k * TAU / 8), np.sin(a + k * TAU / 8), 0]),
                                 SUN + 0.62 * np.array([np.cos(a + k * TAU / 8), np.sin(a + k * TAU / 8), 0]),
                                 stroke_color=AMBER, stroke_width=3) for k in range(8)])
            return VGroup(halo, rays, core)

        # ---- paths ----
        light_targets = [LEAF_C + np.array([-0.55, 0.35, 0]), LEAF_C + np.array([-0.05, 0.05, 0]),
                         LEAF_C + np.array([0.35, 0.5, 0])]
        light_paths = [Line(SUN + 0.55 * (tg - SUN) / np.linalg.norm(tg - SUN), tg) for tg in light_targets]
        co2_paths = [CubicBezier(np.array([3.9, -0.35 + dy, 0]), np.array([2.6, -0.35 + dy, 0]),
                                 np.array([1.8, 0.2 + dy, 0]), LEAF_C + np.array([0.3, -0.1 + dy, 0]))
                     for dy in (0.0, 0.42)]
        o2_paths = [CubicBezier(LEAF_C + np.array([-0.1 + dx, 0.6, 0]), LEAF_C + np.array([-0.3 + dx, 1.5, 0]),
                                np.array([1.9 + dx, 2.55, 0]), np.array([3.0 + dx, 2.75, 0])) for dx in (0.0, -0.45)]
        h2o_path = CubicBezier(np.array([-1.08, -2.25, 0]), np.array([-1.03, -1.6, 0]),
                               BASE + np.array([-0.14, -0.6, 0]), LEAF_C + np.array([-0.4, -0.25, 0]))
        glu_path = CubicBezier(LEAF_C + np.array([-0.15, -0.35, 0]), BASE + np.array([0.2, -0.55, 0]),
                               np.array([-0.63, -1.6, 0]), np.array([-0.68, -2.25, 0]))

        def flows():
            tt = t.get_value(); g = VGroup()
            for k, pth in enumerate(light_paths):
                d = pth.get_end() - pth.get_start()
                g.add(stream(pth, 3, 4, tt + k * 0.9, photon(d)))
            for k, pth in enumerate(co2_paths):
                g.add(stream(pth, 3, 3, tt + k * 1.7, co2, spin=0.5))
            for k, pth in enumerate(o2_paths):
                g.add(stream(pth, 3, 3, tt + k * 2.1, o2, spin=0.6))
            g.add(stream(h2o_path, 4, 3, tt, h2o, spin=0.4))
            g.add(stream(glu_path, 3, 2, tt, glucose, spin=0.3))
            return g

        # ---- labels (say only what each thing is) ----
        lab = lambda s, c, pos: T(s, size=18, color=c, weight=MEDIUM, opacity=0.9).move_to(pos)
        labels = VGroup(
            lab("sunlight", AMBER, SUN + np.array([0, -0.85, 0])),
            lab("CO₂ from air", WHITE, [3.05, -0.85, 0]),
            lab("O₂ released", PINK, [3.05, 2.3, 0]),
            lab("H₂O from roots", CYAN, [-2.35, -2.2, 0]),
            lab("glucose · food", GREEN, [0.55, -2.2, 0]),
        )
        cap = T("a leaf turns light, air and water into food", size=17, opacity=0.6).move_to([0, 3.1, 0])

        eq = MathTex(r"6\,\mathrm{CO_2}", "+", r"6\,\mathrm{H_2O}", r"\xrightarrow{\ \text{light}\ }", r"\mathrm{C_6H_{12}O_6}", "+", r"6\,\mathrm{O_2}",
                     font_size=38, color=WHITE)
        eq[2].set_color(CYAN); eq[3].set_color(AMBER); eq[4].set_color(GREEN); eq[6].set_color(PINK)
        eq[1].set_opacity(0.6); eq[5].set_opacity(0.6)
        eq.move_to([0, -3.1, 0])

        self.add(stem, leaf_glow, leaf, rib, veins, always_redraw(sun), always_redraw(flows), labels, cap, eq)
