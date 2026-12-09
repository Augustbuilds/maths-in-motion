import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template import *

BPM = 72; BEAT = 60 / BPM
HC = np.array([-2.35, 1.35, 0])
X0, X1, YE = -0.5, 3.8, 1.25
T_ECG = 2.6
D = 19.0


def ecg(ph):
    """one beat, phase 0..1"""
    g = lambda m, s, a: a * np.exp(-((ph - m) / s) ** 2)
    return g(0.18, 0.035, 0.18) - g(0.33, 0.012, 0.12) + g(0.36, 0.014, 1.0) - g(0.39, 0.013, 0.25) + g(0.62, 0.06, 0.3)


def heart_pts(scale):
    ts = np.linspace(0, TAU, 120)
    x = 16 * np.sin(ts) ** 3; y = 13 * np.cos(ts) - 5 * np.cos(2 * ts) - 2 * np.cos(3 * ts) - np.cos(4 * ts)
    return [HC + np.array([a, b, 0]) * 0.07 * scale for a, b in zip(x, y)]


class P068Heartbeat(WonderLoop):
    SUBJECT = "Biology"
    TOPIC = "Heartbeat"
    DURATION = D
    HOOK = ("Every heartbeat is an electrical wave sweeping through your heart. An ECG draws it: P, QRS, T, "
            "about 100,000 times a day, every day of your life.")

    def build(self):
        t = self.t

        def heart():
            tt = t.get_value(); fk = self.k(0.3, 1.0)
            ph = ((tt - T_ECG) / BEAT) % 1 if tt > T_ECG else 0.0
            pulse = 1 + 0.12 * np.exp(-((ph - 0.37) / 0.06) ** 2)
            pts = heart_pts(pulse)
            h = Polygon(*pts, stroke_color=PINK, stroke_width=4, fill_color=PINK, fill_opacity=0.35 * fk).set_stroke(opacity=fk)
            return VGroup(h.copy().set_stroke(PINK, 14, opacity=0.18 * fk * pulse), h)
        self.add(always_redraw(heart))

        grid = VGroup(*[Line([x, YE - 0.9, 0], [x, YE + 1.3, 0]) for x in np.arange(X0, X1 + 0.01, 0.43)],
                      *[Line([X0, y, 0], [X1, y, 0]) for y in np.arange(YE - 0.9, YE + 1.31, 0.44)]).set_stroke(WHITE, 1, opacity=0.1)
        self.reveal(grid, 1.4)

        def trace():
            tt = t.get_value(); fk = self.kf(); g = VGroup()
            if tt < T_ECG: return g
            span = 3.2 * BEAT
            xs = np.linspace(X0, X1, 400)
            ages = (X1 - xs) / (X1 - X0) * span
            tm = tt - ages
            ok = tm >= T_ECG
            pts = [[x, YE + 1.0 * ecg(((ti - T_ECG) / BEAT) % 1), 0] for x, ti, o in zip(xs, tm, ok) if o]
            if len(pts) > 2:
                c = VMobject(stroke_color=GREEN, stroke_width=4).set_points_as_corners(pts)
                g.add(c.copy().set_stroke(GREEN, 12, opacity=0.18 * fk), c.set_stroke(opacity=fk), Dot(pts[-1], radius=0.07, color=WHITE).set_opacity(fk))
            return g
        self.add(always_redraw(trace))

        waves = [("P", "upper chambers squeeze", CYAN, 0.18), ("QRS", "main pump fires", PINK, 0.36), ("T", "heart resets", AMBER, 0.62)]
        items = VGroup()
        for nm, desc, c, _ in waves:
            items.add(VGroup(T(nm, size=24, color=c, weight=BOLD), T(desc, size=14, opacity=0.75)).arrange(DOWN, buff=0.06))
        items.arrange(RIGHT, buff=0.75).move_to([0.1, -1.0, 0])
        for i, it in enumerate(items): self.reveal(it, T_ECG + 2.0 + 0.6 * i)

        def bpm():
            tt = t.get_value(); fk = self.k(T_ECG + 1.0)
            return VGroup(Integer(BPM, font_size=46, color=PINK), T("beats per minute", size=15, opacity=0.7)).arrange(DOWN, buff=0.05).move_to(HC + DOWN * 1.55).set_opacity(fk)
        self.add(always_redraw(bpm))
        self.reveal(T("ECG: the heart's electrical signal", size=16, color=GREEN).move_to([(X0 + X1) / 2, YE + 1.65, 0]), T_ECG)
        self.reveal(T("≈ 100,000 beats every day", size=18, color=GREEN, weight=MEDIUM).move_to([0, -2.35, 0]), T_ECG + 5.0)
        self.reveal(T("≈ 3 billion in a lifetime", size=15, opacity=0.65).move_to([0, -2.95, 0]), T_ECG + 5.5)
