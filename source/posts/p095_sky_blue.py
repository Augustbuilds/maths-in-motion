import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template import *

GROUND, TOP = -1.2, 1.6
OBS = np.array([1.5, GROUND, 0]); EYE = OBS + UP * 0.38
SUN_NOON = np.array([-0.5, 2.45, 0]); SUN_SET = np.array([-3.45, GROUND + 0.38, 0])
T_LIGHT, T_SWITCH, T_SET = 1.8, 8.6, 10.2
D = 18.5
V = 3.0
# colour, wavelength look, scatter prob at noon / sunset
BANDS = [(PINK, 0.20, 0.10, 0.30), (AMBER, 0.16, 0.18, 0.50), (GREEN, 0.13, 0.32, 0.80), (CYAN, 0.10, 0.75, 0.98)]
rng = np.random.default_rng(21)
MOLS = np.c_[rng.uniform(-3.7, 3.7, 26), rng.uniform(GROUND + 0.25, TOP - 0.2, 26), np.zeros(26)]


def sun_pos(t):
    a = smooth01((t - T_SWITCH) / (T_SET - T_SWITCH - 0.2))
    ang0, ang1 = np.arctan2(SUN_NOON[1] - GROUND, SUN_NOON[0] - OBS[0]), PI
    ang = ang0 + (ang1 - ang0) * a
    r0, r1 = np.linalg.norm(SUN_NOON - OBS), np.linalg.norm(SUN_SET - OBS)
    r = r0 + (r1 - r0) * a
    return OBS + r * np.array([np.cos(ang), np.sin(ang), 0]) + UP * 0.38 * a


PH = []   # (t0, [pts], colour, lam, fade_after_scatter)
for i, t0 in enumerate(np.arange(T_LIGHT, T_SWITCH - 1.2, 0.075)):
    c, lam, pn, _ = BANDS[i % 4]
    x0 = SUN_NOON[0] + rng.uniform(-0.2, 0.2); start = np.array([x0, SUN_NOON[1] - 0.4, 0]); end = np.array([x0 + rng.uniform(-0.3, 0.3), GROUND, 0])
    if rng.random() < pn:
        y = rng.uniform(GROUND + 0.3, TOP - 0.1); hit = start + (end - start) * (start[1] - y) / (start[1] - GROUND)
        if c == CYAN and rng.random() < 0.45:
            tgt = EYE
        else:
            a = rng.uniform(0, TAU); tgt = hit + 3.2 * np.array([np.cos(a), np.sin(a), 0])
        PH.append((t0, [start, hit, tgt], c, lam, True))
    else:
        PH.append((t0, [start, end], c, lam, False))
for i, t0 in enumerate(np.arange(T_SET, D - 2.2, 0.06)):
    c, lam, _, ps = BANDS[i % 4]
    y0 = EYE[1] + rng.uniform(-0.12, 0.12); start = np.array([SUN_SET[0] + 0.42, y0, 0]); end = np.array([EYE[0] - 0.05, EYE[1], 0])
    if rng.random() < ps:
        x = SUN_SET[0] + 0.5 + rng.uniform(0.2, 1) ** (2.5 if c == CYAN else 1) * (end[0] - start[0] - 0.4)
        hit = np.array([x, y0, 0]); a = rng.uniform(0, TAU)
        PH.append((t0, [start, hit, hit + 2.6 * np.array([np.cos(a), np.sin(a), 0])], c, lam, True))
    else:
        PH.append((t0, [start, end], c, lam, False))


def wave(path, s, L, lam, amp=0.05):
    segs = list(zip(path, path[1:])); lens = [np.linalg.norm(b - a) for a, b in segs]; tot = sum(lens); pts = []
    for u in np.linspace(max(s - L, 0), min(s, tot), 20):
        acc = 0
        for k, ((a, b), l) in enumerate(zip(segs, lens)):
            if u <= acc + l or k == len(segs) - 1:
                d = (b - a) / max(l, 1e-6); nrm = np.array([-d[1], d[0], 0])
                pts.append(a + d * (u - acc) + nrm * amp * np.sin(TAU * u / lam)); break
            acc += l
    return pts, tot, lens[0]


class P095SkyBlue(WonderLoop):
    SUBJECT = "Physics"
    TOPIC = "Why the Sky Is Blue"
    DURATION = D
    HOOK = ("Sunlight is every colour mixed. Air molecules bounce blue light around far more than red, so blue reaches "
            "your eyes from every direction of the sky. At sunset the light crosses so much air the blue is gone, leaving red.")

    def build(self):
        t = self.t

        def air():
            tt = t.get_value(); fk = self.k(0.3)
            a = smooth01((tt - T_SWITCH) / (T_SET - T_SWITCH))
            glow_b = 0.04 + 0.1 * stage(tt, T_LIGHT + 1.5, 2.5)
            c = interpolate_color(ManimColor(CYAN), ManimColor(AMBER), a)
            r = Rectangle(width=8, height=TOP - GROUND, stroke_width=0).set_fill(c, glow_b * fk * (1 - 0.3 * a)).move_to([0, (TOP + GROUND) / 2, 0])
            return VGroup(r, Line([-4, TOP, 0], [4, TOP, 0], stroke_color=CYAN, stroke_width=1, stroke_opacity=0.3 * fk))
        self.add(always_redraw(air))
        self.reveal(Line([-4, GROUND, 0], [4, GROUND, 0], stroke_color=GREEN, stroke_width=3), 0.3)
        self.reveal(VGroup(*[Dot(m, radius=0.035, color=WHITE).set_opacity(0.45) for m in MOLS]), 0.8)
        self.reveal(T("air molecules", size=13, opacity=0.6).move_to([3.0, TOP - 0.2, 0]), 1.0)
        person = VGroup(Dot(EYE + UP * 0.05, radius=0.07, color=WHITE), Line(OBS, EYE - UP * 0.04, stroke_color=WHITE, stroke_width=3))
        self.reveal(person, 0.6)
        self.reveal(T("you", size=13, opacity=0.7).move_to(OBS + DOWN * 0.22), 0.8)

        def sun():
            tt = t.get_value(); fk = self.k(1.2); p = sun_pos(tt)
            a = smooth01((tt - T_SWITCH) / (T_SET - T_SWITCH))
            c = interpolate_color(ManimColor(AMBER), ManimColor(PINK), 0.5 * a)
            return VGroup(Dot(p, radius=0.55, color=c).set_opacity(0.1 * fk), Dot(p, radius=0.42, color=c).set_opacity(0.2 * fk), Dot(p, radius=0.3, color=c).set_opacity(fk))
        self.add(always_redraw(sun))

        def photons():
            tt = t.get_value(); fk = self.kf(); g = VGroup()
            for t0, path, c, lam, sc in PH:
                if tt < t0: continue
                s = (tt - t0) * V
                pts, tot, l0 = wave(path, s, 0.5, lam)
                if s - 0.5 > tot or len(pts) < 2: continue
                op = 1.0
                if sc and s > l0: op = 1 - smooth01((s - l0) / 2.6) * (0 if np.allclose(path[-1], EYE) else 1)
                g.add(VMobject(stroke_color=c, stroke_width=2.6).set_points_as_corners(pts).set_stroke(opacity=0.95 * op * fk))
            return g
        self.add(always_redraw(photons))

        def cap():
            tt = t.get_value()
            c1 = self.k(T_LIGHT) * (1 - stage(tt, T_SWITCH - 0.2, 0.5))
            c2 = self.k(T_SET)
            return VGroup(T("midday: blue light bounces all over the sky", size=16, color=CYAN).move_to([0, 3.07, 0]).set_opacity(c1),
                          T("sunset: the long path scatters the blue away", size=16, color=AMBER).move_to([0, 3.07, 0]).set_opacity(c2))
        self.add(always_redraw(cap))

        def seen():
            tt = t.get_value()
            c1 = self.k(T_LIGHT + 2.5) * (1 - stage(tt, T_SWITCH - 0.2, 0.5)); c2 = self.k(T_SET + 2.0)
            return VGroup(T("you see a blue sky", size=15, color=CYAN, weight=MEDIUM).move_to(OBS + RIGHT * 1.35 + UP * 0.25).set_opacity(c1),
                          T("you see a red sun", size=15, color=PINK, weight=MEDIUM).move_to(OBS + RIGHT * 1.35 + UP * 0.25).set_opacity(c2))
        self.add(always_redraw(seen))

        lg = VGroup(*[VGroup(Line(ORIGIN, RIGHT * 0.3, stroke_color=c, stroke_width=4), T(n, size=13, opacity=0.85)).arrange(RIGHT, buff=0.1)
                      for c, n in ((PINK, "red 700 nm"), (AMBER, "yellow 580"), (GREEN, "green 530"), (CYAN, "blue 450"))]).arrange(RIGHT, buff=0.35)
        self.reveal(lg.move_to([0, -1.75, 0]), T_LIGHT + 0.5)
        eq = MathTex(r"\text{scattering}", r"\;\propto\;", r"\frac{1}{\lambda^{4}}", font_size=40, color=WHITE)
        eq[0].set_color(CYAN)
        eq.move_to([-2.0, -2.65, 0])
        self.reveal(eq, T_LIGHT + 3.5)
        self.reveal(VGroup(T("λ = wavelength", size=14, opacity=0.65), T("blue scatters ~5× more than red", size=14, color=CYAN, opacity=0.9)
                           ).arrange(DOWN, aligned_edge=LEFT, buff=0.1).move_to([1.45, -2.65, 0]), T_LIGHT + 3.9)
        self.reveal(T("at sunset, light crosses about 40× more air", size=14, opacity=0.6).move_to([0, -3.45, 0]), T_SET + 1.0)
