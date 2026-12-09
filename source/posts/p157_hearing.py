import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template2 import *

AY = 0.35                         # height of the ear canal / cochlea centre line
SPK = np.array([-3.45, AY])
DRUM_X = -1.55
OVAL_X = -0.15
C0, C1 = 0.05, 3.65               # cochlea, unrolled
T_SWEEP = 9.5


def logf(t):
    if t < T_SWEEP:
        return 3.0
    return 3.0 + 0.9 * np.sin(0.42 * (t - T_SWEEP))


def phase(t):
    """integrated visual oscillation phase (higher pitch -> faster wiggle)."""
    ts = np.linspace(0, max(t, 1e-3), 400)
    w = 2 * np.pi * (2.0 + 2.2 * (np.array([logf(x) for x in ts]) - 2.1) / 1.8)
    return float(np.trapezoid(w, ts))


def peak_x(lf):
    return C0 + 0.25 + (C1 - C0 - 0.5) * (3.9 - lf) / 1.8


def wall(x, side):
    half = 1.0 - 0.42 * (x - C0) / (C1 - C0)
    return AY + side * half


class P157Hearing(WonderLoop2):
    SUBJECT = "Biology"
    TOPIC = "How We Hear"
    HOOK = ("How we hear: sound waves make your eardrum vibrate, and three tiny bones pass the shaking into the cochlea, "
            "a fluid-filled spiral. Inside, a membrane runs its length: high notes shake it near the start, low notes "
            "near the far end, and hair cells there turn the shaking into nerve signals.")
    CAPS = [("sound waves make your eardrum vibrate", WHITE, 0.3, 4.6),
            ("in the cochlea, each pitch shakes a different spot", CYAN, 4.7, 9.4),
            ("high notes near the start, low notes at the far end", GREEN, 9.5, 99)]
    FACTS = [("the stirrup is the smallest bone in your body", WHITE),
             ("about 15,000 hair cells turn shaking into nerve signals", AMBER),
             ("very loud noise can kill hair cells, and they don't grow back", PINK)]

    def build(self):
        t = self.t
        # speaker
        self.reveal(VGroup(Rectangle(width=0.22, height=0.42, stroke_width=0).set_fill(WHITE, 0.85).move_to([SPK[0] - 0.12, AY, 0]),
                           Polygon([SPK[0], AY + 0.2, 0], [SPK[0] + 0.3, AY + 0.42, 0], [SPK[0] + 0.3, AY - 0.42, 0], [SPK[0], AY - 0.2, 0],
                                   stroke_width=0).set_fill(WHITE, 0.85)), 0.2)
        # ear canal
        self.reveal(VGroup(Line([-2.65, AY + 0.55, 0], [DRUM_X, AY + 0.55, 0], stroke_color=WHITE, stroke_width=3),
                           Line([-2.65, AY - 0.55, 0], [DRUM_X, AY - 0.55, 0], stroke_color=WHITE, stroke_width=3)), 0.3)
        # cochlea outline, unrolled
        xs = np.linspace(C0, C1, 40)
        top = [[x, wall(x, 1), 0] for x in xs]; bot = [[x, wall(x, -1), 0] for x in xs[::-1]]
        self.reveal(Polygon(*top, *bot, stroke_color=WHITE, stroke_width=3).set_fill(CYAN, 0.1), 0.5)
        self.reveal(L("cochlea (unrolled)", 19, WHITE, BOLD).move_to([(C0 + C1) / 2, AY + 1.38, 0]), 0.8)
        self.reveal(L("eardrum", 19, PINK, BOLD).move_to([DRUM_X, AY - 0.95, 0]), 0.7)
        self.reveal(L("3 tiny bones", 19, AMBER, BOLD).move_to([-0.95, AY + 0.98, 0]), 1.0)
        self.reveal(VGroup(L("high pitch", 19, WHITE).move_to([C0 + 0.65, AY - 1.35, 0]),
                           L("low pitch", 19, WHITE).move_to([C1 - 0.6, AY - 1.0, 0])), 5.2)

        def scene():
            tt = t.get_value(); g = VGroup(); a = stage(tt, 0.2, 0.6)
            lf = logf(tt); ph = phase(tt)
            # sound wave fronts travelling from the speaker to the eardrum
            lam = 0.55 - 0.18 * (lf - 2.1) / 1.8
            off = (ph / (2 * np.pi)) * lam
            for k in range(8):
                x = SPK[0] + 0.45 + (off + k * lam) % (DRUM_X - SPK[0] - 0.5)
                g.add(Arc(radius=0.5, start_angle=-0.65, angle=1.3, stroke_color=CYAN, stroke_width=3,
                          stroke_opacity=0.85 * a).move_arc_center_to([x - 0.5, AY, 0]))
            # eardrum + bones rock with the sound
            ks = stage(tt, 1.2, 0.6)
            d = 0.07 * np.sin(ph) * ks
            g.add(ArcBetweenPoints([DRUM_X, AY + 0.6, 0], [DRUM_X, AY - 0.6, 0], angle=-0.6 - 4 * d, stroke_color=PINK, stroke_width=6).set_stroke(opacity=a))
            p0 = np.array([DRUM_X + 0.12 + d, AY]); p1 = np.array([-1.1 + 0.6 * d, AY + 0.42]); p2 = np.array([-0.65 + 0.4 * d, AY + 0.3])
            p3 = np.array([OVAL_X - 0.05 + d * 0.5, AY])
            for q0, q1 in ((p0, p1), (p1, p2), (p2, p3)):
                g.add(Line([*q0, 0], [*q1, 0], stroke_color=AMBER, stroke_width=10).set_stroke(opacity=a))
            for q in (p1, p2):
                g.add(Dot([*q, 0], radius=0.11, color=AMBER).set_opacity(a))
            g.add(Line([OVAL_X + d * 0.5, AY - 0.3, 0], [OVAL_X + d * 0.5, AY + 0.3, 0], stroke_color=AMBER, stroke_width=8).set_stroke(opacity=a))
            # membrane wave inside the cochlea
            kw = stage(tt, 4.7, 0.8)
            xp = peak_x(lf)
            xs = np.linspace(C0 + 0.05, C1 - 0.05, 160)
            env = np.where(xs < xp, np.exp(-((xs - xp) / 1.1) ** 2), np.exp(-((xs - xp) / 0.22) ** 2))
            amp = 0.5 * env * kw
            k_wave = 2 * np.pi / (0.25 + 0.5 * np.clip((xs - C0) / (C1 - C0), 0, 1))
            ys = AY + amp * np.sin(np.cumsum(k_wave) * (xs[1] - xs[0]) - ph)
            g.add(VMobject(stroke_color=GREEN, stroke_width=4).set_points_smoothly(np.c_[xs, ys, np.zeros_like(xs)]).set_stroke(opacity=max(a * 0.5, kw)))
            # hair cells light up where it shakes
            for x in np.arange(C0 + 0.15, C1 - 0.1, 0.16):
                e = np.interp(x, xs, env) * kw
                g.add(Dot([x, wall(x, -1) + 0.13, 0], radius=0.055 + 0.05 * e, color=AMBER).set_opacity(0.25 + 0.75 * e))
            # pitch readout
            kr = stage(tt, 5.0, 0.5)
            hz = 10 ** lf
            hz_txt = f"{hz:,.0f} Hz" if hz < 1000 else f"{hz / 1000:.1f} kHz"
            g.add(fo(VGroup(L("pitch:", 24, WHITE), L(hz_txt, 26, GREEN, BOLD)).arrange(RIGHT, buff=0.2).move_to([0.0, -2.45, 0]), kr))
            g.add(fo(Triangle(stroke_width=0).set_fill(GREEN, 1).scale(0.12).rotate(PI).move_to([xp, wall(xp, 1) + 0.18, 0]), kw))
            return g
        self.add(fast_redraw(scene))
