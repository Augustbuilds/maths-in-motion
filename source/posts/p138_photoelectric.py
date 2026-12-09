import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template2 import *

PLY = -1.0                                    # metal surface
SRC = np.array([-3.6, 1.95])
RED = (0.3, 5.0, 0.045, PINK, 0.55)            # start, end, spacing, colour, wavelength
BLUE = (5.1, 99, 0.42, CYAN, 0.22)
rng = np.random.default_rng(9)
HX = rng.uniform(-2.4, 0.3, 400)              # where each photon lands
SPD = 3.2


def photons(t, spec, a):
    st, en, dt, col, lam = spec; g = VGroup(); hits = []
    if t < st:
        return g, hits
    n0 = max(0, int((t - st - 1.6) / dt)); n1 = int((t - st) / dt)
    for n in range(n0, n1 + 1):
        te = st + n * dt
        if te > en:
            break
        tgt = np.array([HX[n % 400], PLY]); d = tgt - SRC; L0 = np.linalg.norm(d); u = d / L0; nv = np.array([-u[1], u[0]])
        s = (t - te) * SPD
        if s > L0:
            hits.append((te + L0 / SPD, tgt)); continue
        k = np.linspace(0, 0.55, 18)
        pts = [SRC + u * (s - q) + nv * 0.07 * np.sin(2 * np.pi * q / lam) for q in k if s - q > 0]
        if len(pts) > 2:
            g.add(VMobject(stroke_color=col, stroke_width=3.5, stroke_opacity=a).set_points_smoothly([[*p, 0] for p in pts]))
    return g, hits


class P138Photoelectric(WonderLoop2):
    SUBJECT = "Physics"
    TOPIC = "Photoelectric Effect"
    HOOK = ("The photoelectric effect: shine bright red light on a metal and nothing happens. Shine even a dim blue light "
            "and electrons fly out. Light comes in packets, and only a blue packet carries enough energy to knock an "
            "electron free. Einstein won his Nobel Prize for this.")
    CAPS = [("bright red light: no electrons come out", PINK, 0.3, 5.0),
            ("dim blue light: electrons fly out!", CYAN, 5.1, 9.8),
            ("light comes in packets: blue ones pack more punch", GREEN, 9.9, 99)]
    FACTS = [("this won Einstein his 1921 Nobel Prize", AMBER),
             ("solar panels and camera sensors work this way", WHITE),
             ("those packets of light are called photons", GREEN)]

    def build(self):
        t = self.t
        self.reveal(Rectangle(width=4.0, height=0.4, stroke_width=0).set_fill(WHITE, 0.55).move_to([-1.3, PLY - 0.2, 0]), 0.1)
        self.reveal(L("metal", 19, BLACK, BOLD).move_to([-1.3, PLY - 0.2, 0]), 0.2)

        def scene():
            tt = t.get_value(); g = VGroup(); a = stage(tt, 0.2, 0.5)
            ar = 1 - stage(tt, RED[1] - 0.2, 0.4)
            gr, _ = photons(tt, RED, a * ar)
            gb, hits = photons(tt, BLUE, a)
            g.add(gr, gb)
            for th, p in hits:          # each blue photon frees one electron
                age = tt - th
                if age > 1.6:
                    continue
                d = np.array([0.55, 1.0]); d /= np.linalg.norm(d)
                q = p + d * 2.2 * age
                f = 1 - smooth01((age - 1.1) / 0.5)
                g.add(Line([*(p + d * max(2.2 * age - 0.5, 0)), 0], [*q, 0], stroke_color=GREEN, stroke_width=3, stroke_opacity=0.6 * f))
                g.add(Dot([*q, 0], radius=0.08, color=GREEN).set_opacity(f))
            lab = [("red light, very bright", PINK, ar * a), ("blue light, dim", CYAN, stage(tt, BLUE[0], 0.5))]
            for k, (s, c, f) in enumerate(lab):
                if f > 1e-3:
                    g.add(fo(L(s, 20, c, BOLD).move_to([-2.0, 2.45, 0]), f))
            ke = stage(tt, 5.8, 0.5)
            if ke > 1e-3:
                g.add(fo(VGroup(Dot(radius=0.08, color=GREEN), L("electron", 18, GREEN)).arrange(RIGHT, buff=0.12).move_to([-1.3, PLY - 0.68, 0]), ke))
            return g
        self.add(fast_redraw(scene))

        # energy per packet vs the energy needed to free an electron
        x1, x2, base = 2.2, 3.25, -1.2
        bars = VGroup(Rectangle(width=0.6, height=0.9, stroke_width=0).set_fill(PINK, 0.9).move_to([x1, base + 0.45, 0]),
                      Rectangle(width=0.6, height=1.75, stroke_width=0).set_fill(CYAN, 0.9).move_to([x2, base + 0.875, 0]),
                      Line([1.75, base, 0], [3.7, base, 0], stroke_color=WHITE, stroke_width=3),
                      L("red", 18, PINK, BOLD).move_to([x1, base - 0.28, 0]), L("blue", 18, CYAN, BOLD).move_to([x2, base - 0.28, 0]))
        thr = VGroup(DashedLine([1.75, base + 1.45, 0], [3.7, base + 1.45, 0], dash_length=0.1, stroke_color=WHITE, stroke_width=3),
                     L("needed to free", 16, WHITE).move_to([2.72, base + 2.17, 0]), L("an electron", 16, WHITE).move_to([2.72, base + 1.94, 0]))
        self.reveal(L("energy per packet", 18, AMBER, BOLD).move_to([2.72, base + 2.65, 0]), 10.1)
        self.reveal(bars, 10.3)
        self.reveal(thr, 11.0)
        self.reveal(VGroup(L("packet energy = h × frequency", 20, WHITE), M(r"E=hf", 36, GREEN)).arrange(RIGHT, buff=0.4).move_to([0, -2.4, 0]), 12.0)
