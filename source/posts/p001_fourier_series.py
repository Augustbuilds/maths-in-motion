import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template import *

PERIOD = 2.5                     # one full turn of the big circle (s)
HARM = [1, 3, 5, 7]              # odd harmonics -> square wave
COLS = [CYAN, AMBER, PINK, WHITE]
R1 = 1.1                        # radius of first circle
CENTER = np.array([-2.1, 0.8, 0])
X0, W = -0.2, 3.85                # wave starts at X0, shows exactly one period over width W
AMP = R1 * PI / 4                # square-wave height


def envelope(n, t):
    """How 'present' harmonic n is at time t (0..1). 9-period cycle, starts & ends pure sine."""
    if n == 1:
        return 1.0
    p = (t % (9 * PERIOD)) / PERIOD
    k = {3: 1, 5: 2, 7: 3}[n]            # grow-in period
    out = {3: 7, 5: 6, 7: 5}[n]          # shrink-out period
    return smooth01(p - k) * (1 - smooth01(p - out))


def tip_y(t):
    th = TAU * t / PERIOD
    return sum(envelope(n, t) * (R1 / n) * np.sin(n * th) for n in HARM)


class P001FourierSeries(WonderLoop):
    SUBJECT = "Maths"
    TOPIC = "Fourier Series"
    DURATION = 9 * PERIOD
    HOOK = ("Spin a few circles, add them up, and a smooth wave turns into a sharp square. "
            "That's a Fourier series, and the same idea is inside every MP3, JPEG and Wi-Fi signal.")

    def build(self):
        t = self.t

        # --- epicycles ---
        def epicycles():
            tt = t.get_value(); th = TAU * tt / PERIOD
            g = VGroup(); p = CENTER.copy()
            for n, c in zip(HARM, COLS):
                r = envelope(n, tt) * R1 / n
                if r < 1e-3: continue
                q = p + r * np.array([np.cos(n * th), np.sin(n * th), 0])
                g.add(Circle(radius=r, stroke_color=c, stroke_width=2.5, stroke_opacity=0.8).move_to(p))
                g.add(Line(p, q, stroke_color=c, stroke_width=3.5))
                g.add(Dot(p, radius=0.03, color=c))
                p = q
            g.add(Dot(p, radius=0.07, color=GREEN))
            g.add(DashedLine(p, [X0, p[1], 0], dash_length=0.06, stroke_color=WHITE,
                             stroke_width=1.5, stroke_opacity=0.45))
            return g

        # --- wave: pure function of history, so the loop is seamless ---
        def wave_pts():
            tt = t.get_value()
            xs = np.linspace(0, W, 360)
            return [[X0 + x, CENTER[1] + tip_y(tt - x / W * PERIOD), 0] for x in xs]

        def wave():
            return VMobject(stroke_color=GREEN, stroke_width=5).set_points_as_corners(wave_pts())

        def wave_glow():
            return VGroup(*[VMobject(stroke_color=GREEN, stroke_width=5 + 7 * i, stroke_opacity=0.28 / i)
                            .set_points_as_corners(wave_pts()) for i in (1, 2, 3)])

        # target square wave (dashed), phase-locked to the wave
        def target():
            tt = t.get_value(); g = VGroup()
            xs = np.linspace(0, W, 721)
            ys = [AMP * np.sign(np.sin(TAU * (tt - x / W * PERIOD) / PERIOD)) for x in xs]
            pts = [[X0 + x, CENTER[1] + y, 0] for x, y in zip(xs, ys)]
            path = VMobject().set_points_as_corners(pts)
            return DashedVMobject(path.set_stroke(WHITE, 1.6, opacity=0.35), num_dashes=70)

        axis = Line([X0, CENTER[1], 0], [X0 + W, CENTER[1], 0], stroke_color=WHITE,
                    stroke_width=1, stroke_opacity=0.18)

        # --- formula: each term lights up with its circle ---
        f = MathTex(r"f(t)=\tfrac{4}{\pi}\Big(", r"\sin t", "+", r"\tfrac{1}{3}\sin 3t", "+",
                    r"\tfrac{1}{5}\sin 5t", "+", r"\tfrac{1}{7}\sin 7t", r"+\cdots\Big)",
                    font_size=40, color=WHITE)
        f.scale_to_fit_width(min(f.width, 7.0)).move_to([0, -2.35, 0])
        terms = [f[1], f[3], f[5], f[7]]
        for term, c in zip(terms, COLS): term.set_color(c)

        def light(term, n):
            term.add_updater(lambda m: m.set_opacity(0.22 + 0.78 * envelope(n, t.get_value())))
        for term, n in zip(terms, HARM): light(term, n)
        pluses = [f[2], f[4], f[6]]
        for pl, n in zip(pluses, HARM[1:]):
            light(pl, n)

        name = T("each circle = one sine wave", size=19, opacity=0.6).move_to([CENTER[0], CENTER[1] - R1 - 1.0, 0])
        sumlbl = T("their sum", size=19, color=GREEN).move_to([X0 + W / 2, CENTER[1] + 1.65, 0])

        leg = legend((CYAN, "sine waves"), (GREEN, "sum"), (WHITE, "square wave", True), size=19)
        leg.move_to([0, -3.35, 0])

        self.add(axis, always_redraw(target), always_redraw(wave_glow), always_redraw(wave),
                 always_redraw(epicycles), f, name, sumlbl, leg)
