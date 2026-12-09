import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template import *

GC = np.array([0, -10.2, 0]); RG = 8.0; RA = 10.6
SUN = np.array([-3.1, 2.55, 0])
T_SUN, T_IR, T_MOL = 2.6, 4.4, 7.0
D = 19.0
V_SUN, V_IR = 3.4, 2.4
rng = np.random.default_rng(11)


def yg(x): return GC[1] + np.sqrt(RG ** 2 - x ** 2)
def ya(x): return GC[1] + np.sqrt(RA ** 2 - x ** 2)


MOLS = []
for x in np.linspace(-3.0, 3.2, 8):
    lo, hi = yg(x) + 0.75, ya(x) - 0.35
    MOLS.append(np.array([x + rng.uniform(-0.2, 0.2), rng.uniform(lo, hi), 0]))
MOL_T = [T_MOL + i * 0.14 for i in range(len(MOLS))]

PHOT = []          # (t0, [points], speed, kind)
for i, t0 in enumerate(np.arange(T_SUN, D - 1.6, 0.3)):
    xg = rng.uniform(-2.3, 3.3)
    d = np.array([xg, yg(xg), 0]) - SUN; start = SUN + d / np.linalg.norm(d) * 0.45
    PHOT.append((t0, [start, np.array([xg, yg(xg), 0])], V_SUN, "sun"))
for i, t0 in enumerate(np.arange(T_IR, D - 1.4, 0.26)):
    x0 = rng.uniform(-3.0, 3.3); p0 = np.array([x0, yg(x0), 0])
    trapped = t0 > T_MOL + 0.8 and rng.random() < 0.7
    if trapped:
        m = min(range(len(MOLS)), key=lambda j: abs(MOLS[j][0] - x0) + rng.uniform(0, 0.8))
        x1 = np.clip(MOLS[m][0] + rng.uniform(-1.2, 1.2), -3.4, 3.5)
        PHOT.append((t0, [p0, MOLS[m], np.array([x1, yg(x1), 0])], V_IR, "back"))
    else:
        ang = rng.uniform(-0.45, 0.45)
        PHOT.append((t0, [p0, p0 + np.array([np.sin(ang), np.cos(ang), 0]) * 6.5], V_IR, "out"))


def wave(path, s, L, lam, amp):
    segs = [(path[i], path[i + 1]) for i in range(len(path) - 1)]
    lens = [np.linalg.norm(b - a) for a, b in segs]
    tot = sum(lens)
    pts = []
    for u in np.linspace(max(s - L, 0), min(s, tot), 26):
        acc = 0
        for (a, b), l in zip(segs, lens):
            if u <= acc + l or (a is segs[-1][0]):
                d = (b - a) / l; nrm = np.array([-d[1], d[0], 0])
                pts.append(a + d * (u - acc) + nrm * amp * np.sin(TAU * u / lam))
                break
            acc += l
    return pts, tot


class P088Greenhouse(WonderLoop):
    SUBJECT = "Earth Science"
    TOPIC = "Greenhouse Effect"
    DURATION = D
    HOOK = ("Without greenhouse gases Earth would average about −18 °C, a frozen ball. A thin blanket of CO₂ and "
            "water vapour catches the heat the ground gives off and sends part of it back down. Too thick, and we overheat.")

    def build(self):
        t = self.t
        ground = Circle(RG, stroke_color=GREEN, stroke_width=3).set_fill(GREEN, 0.1).move_to(GC)
        atm = Annulus(inner_radius=RG, outer_radius=RA, stroke_width=0).set_fill(CYAN, 0.07).move_to(GC)
        atm_edge = Circle(RA, stroke_color=CYAN, stroke_width=1.2, stroke_opacity=0.35).move_to(GC)
        self.reveal(ground, 0.3)
        self.reveal(VGroup(atm, atm_edge), 1.0)
        self.reveal(T("atmosphere", size=14, color=CYAN, opacity=0.7).move_to([3.0, ya(3.0) - 0.28, 0]), 1.3)
        self.reveal(T("space", size=14, opacity=0.45).move_to([3.1, 1.9, 0]), 1.4)
        sun = VGroup(Dot(SUN, radius=0.62, color=AMBER).set_opacity(0.1), Dot(SUN, radius=0.5, color=AMBER).set_opacity(0.2), Dot(SUN, radius=0.38, color=AMBER))
        self.reveal(sun, 1.8)

        def mols():
            tt = t.get_value(); fk = self.kf(); g = VGroup()
            for j, (m, st) in enumerate(zip(MOLS, MOL_T)):
                a = stage(tt, st, 0.5)
                if a < 1e-3: continue
                hit = 0
                for t0, path, v, kind in PHOT:
                    if kind != "back": continue
                    ta = t0 + np.linalg.norm(path[1] - path[0]) / v
                    if np.allclose(path[1], m) and 0 <= tt - ta < 0.4: hit = max(hit, 1 - (tt - ta) / 0.4)
                g.add(Dot(m, radius=0.2 + 0.1 * hit, color=CYAN).set_opacity((0.12 + 0.35 * hit) * a * fk),
                      Line(m + LEFT * 0.14, m + RIGHT * 0.14, stroke_color=WHITE, stroke_width=2, stroke_opacity=0.6 * a * fk),
                      Dot(m + LEFT * 0.15, radius=0.055, color=CYAN).set_opacity(a * fk), Dot(m, radius=0.065, color=WHITE).set_opacity(a * fk),
                      Dot(m + RIGHT * 0.15, radius=0.055, color=CYAN).set_opacity(a * fk))
            return g
        self.add(always_redraw(mols))

        def photons():
            tt = t.get_value(); fk = self.kf(); g = VGroup()
            for t0, path, v, kind in PHOT:
                if tt < t0: continue
                s = (tt - t0) * v
                L, lam, amp, c = (0.55, 0.12, 0.05, AMBER) if kind == "sun" else (0.7, 0.26, 0.07, PINK)
                pts, tot = wave(path, s, L, lam, amp)
                if s - L > tot or len(pts) < 2: continue
                op = 1.0
                if kind == "out": op = 1 - smooth01((s - 4.2) / 1.2)
                g.add(VMobject(stroke_color=c, stroke_width=3).set_points_as_corners(pts).set_stroke(opacity=0.95 * op * fk))
            return g
        self.add(always_redraw(photons))

        def cap():
            tt = t.get_value()
            c1 = self.k(T_SUN) * (1 - stage(tt, T_IR + 0.2, 0.5))
            c2 = self.k(T_IR + 0.4) * (1 - stage(tt, T_MOL - 0.2, 0.5))
            c3 = self.k(T_MOL)
            return VGroup(T("sunlight passes straight through the air", size=16, color=AMBER).move_to([0.35, 3.07, 0]).set_opacity(c1),
                          T("the warm ground glows with invisible heat", size=16, color=PINK).move_to([0.35, 3.07, 0]).set_opacity(c2),
                          T("greenhouse gases catch it and send it back", size=16, color=CYAN).move_to([0.35, 3.07, 0]).set_opacity(c3))
        self.add(always_redraw(cap))

        def temp():
            tt = t.get_value(); fk = self.k(T_IR + 0.8)
            a = smooth01((tt - (T_MOL + 1.0)) / 5.5)
            v = -18 + 33 * a
            c = interpolate_color(ManimColor(CYAN), ManimColor(AMBER), a)
            return VGroup(T("average surface temperature", size=14, opacity=0.7),
                          DecimalNumber(v, num_decimal_places=0, include_sign=True, font_size=34, color=c), T("°C", size=16, color=c)
                          ).arrange(RIGHT, buff=0.12).move_to([0, -2.75, 0]).set_opacity(fk)
        self.add(always_redraw(temp))
        lg = legend((AMBER, "sunlight"), (PINK, "heat (infrared)"), (CYAN, "greenhouse gas"), size=14, buff=0.35)
        self.reveal(lg.move_to([0, -3.5, 0]), T_MOL + 0.8)
