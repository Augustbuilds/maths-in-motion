import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template2 import *

# intelligent-driver model on a ring: 22 cars on a 230 m loop (like the 2008 Nagoya experiment)
N, LR, V0, TH, AA, BB, S0, LN = 22, 230.0, 20.0, 0.8, 0.8, 1.5, 1.0, 4.5
DT = 0.05; SCALE = 4.2; TPERT = 5.1 * SCALE


def _sim():
    x = np.linspace(0, LR, N, endpoint=False)
    s = LR / N - LN; ve = np.linspace(0, V0, 4000)
    se = (S0 + ve * TH) / np.sqrt(np.maximum(1 - (ve / V0) ** 4, 1e-9)); veq = ve[np.argmin(abs(se - s))]
    v = np.full(N, veq); X, V = [], []
    for k in range(int(26 * SCALE / DT) + 2):
        t = k * DT
        X.append(x.copy()); V.append(v.copy())
        gap = (np.roll(x, -1) - x) % LR - LN; dv = v - np.roll(v, -1)
        ss = S0 + np.maximum(0, v * TH + v * dv / (2 * np.sqrt(AA * BB)))
        acc = AA * (1 - (v / V0) ** 4 - (ss / np.maximum(gap, 0.1)) ** 2)
        if TPERT <= t < TPERT + 2.5:
            acc[0] = min(acc[0], -3.0)
        v = np.maximum(v + acc * DT, 0); x = (x + v * DT) % LR
    return np.array(X), np.array(V)


XS, VS = _sim()
RC = np.array([-1.5, -0.35]); RR = 2.05
PX0, PX1, PY0, PY1 = 1.3, 3.85, -2.55, 1.55
WIN = 45.0                                         # seconds of history in the space-time plot


def k_of(t):
    return int(np.clip(t * SCALE / DT, 0, len(XS) - 1))


def vcol(v):
    f = np.clip(v / 9.0, 0, 1)
    return interpolate_color(ManimColor(PINK), ManimColor(AMBER), f * 2) if f < 0.5 else interpolate_color(ManimColor(AMBER), ManimColor(GREEN), (f - 0.5) * 2)


def vrgb(v):
    return np.array(vcol(v).to_rgb()) * 255


class P215PhantomJam(WonderLoop2):
    SUBJECT = "Maths"
    TOPIC = "Phantom Traffic Jams"
    HOOK = ("Ever crawled through a traffic jam, then found no crash, no roadworks, nothing? One driver taps the "
            "brakes, the car behind brakes a little harder, and the next harder still. The slowdown grows into a jam "
            "that lives on by itself, drifting backwards against the traffic long after its cause has gone.")
    CAPS = [("22 cars flowing smoothly round a ring", WHITE, 0.3, 5.0),
            ("one driver brakes for a moment…", AMBER, 5.1, 10.9),
            ("…and a jam forms and drifts backwards", PINK, 11.0, 99)]
    FACTS = [("Japanese scientists filmed this with 22 real cars in 2008", WHITE),
             ("the jam wave travels backwards, against the traffic", AMBER),
             ("keeping a steady gap, not tailgating, helps dissolve it", CYAN)]

    def build(self):
        t = self.t
        self.reveal(VGroup(Annulus(inner_radius=RR - 0.22, outer_radius=RR + 0.22, stroke_width=0).set_fill(WHITE, 0.1).move_to([*RC, 0]),
                           DashedVMobject(Circle(RR, stroke_color=WHITE, stroke_width=1.5, stroke_opacity=0.35).move_to([*RC, 0]), num_dashes=60)), 0.1)
        ax = VGroup(Line([PX0, PY0, 0], [PX1, PY0, 0], stroke_color=WHITE, stroke_width=2), Line([PX0, PY0, 0], [PX0, PY1, 0], stroke_color=WHITE, stroke_width=2),
                    L("position round the ring", 14, WHITE).move_to([(PX0 + PX1) / 2, PY0 - 0.22, 0]),
                    L("time", 14, WHITE).rotate(np.pi / 2).move_to([PX0 - 0.2, (PY0 + PY1) / 2, 0]))
        self.reveal(ax, 0.3)

        def pics():
            tt = t.get_value(); k = k_of(tt)
            ts = np.arange(max(0.0, tt * SCALE - WIN), tt * SCALE, 0.6)
            if len(ts) < 2:
                return Group()
            idx = (ts / DT).astype(int)
            xs = XS[idx] / LR; vs = VS[idx]
            px = PX0 + 0.04 + xs * (PX1 - PX0 - 0.08)
            py = PY1 - (tt * SCALE - ts)[:, None] / WIN * (PY1 - PY0) + 0 * xs
            pts = np.c_[px.ravel(), py.ravel()]
            cols = np.array([[*vrgb(v), 255] for v in vs.ravel()], np.uint8)
            return Group(raster(pts, cols, (PX0, PX1), (PY0, PY1), px_per_unit=70, dot=3))
        self.add(fast_redraw(pics))

        def scene():
            tt = t.get_value(); g = VGroup(); a = stage(tt, 0.1, 0.5); k = k_of(tt)
            x, v = XS[k], VS[k]
            for i in range(N):
                ang = 2 * np.pi * x[i] / LR + np.pi / 2
                p = RC + RR * np.array([np.cos(ang), np.sin(ang)])
                car = RoundedRectangle(corner_radius=0.04, width=0.3, height=0.17, stroke_width=0).set_fill(vcol(v[i]), 1).rotate(ang + np.pi / 2).move_to([*p, 0])
                g.add(fo(car, a))
                if i == 0:
                    km = stage(tt, 4.6, 0.3) * (1 - stage(tt, 9.5, 0.5))
                    g.add(Circle(0.3, stroke_color=WHITE, stroke_width=3).move_to([*p, 0]).set_stroke(opacity=km))
                    g.add(fo(L("this driver brakes", 15, WHITE, BOLD).move_to([*(RC + (RR + 0.0) * np.array([np.cos(ang), np.sin(ang)]) * 0 + p + np.array([0, 0.45])), 0]), km))
            g.add(fo(Arrow([RC[0] + 0.6, RC[1] - 0.5, 0], [RC[0] + 0.6, RC[1] + 0.5, 0], buff=0, stroke_width=3, color=WHITE, max_tip_length_to_length_ratio=0.2)
                     .rotate(0).set_opacity(0), 0))
            g.add(fo(VGroup(L("slowest car", 15, WHITE), L(f"{v.min() * 3.6:.0f} km/h", 24, vcol(v.min()), BOLD)).arrange(DOWN, buff=0.05).move_to([RC[0], RC[1] + 0.35, 0]), a))
            g.add(fo(VGroup(L("average", 15, WHITE), L(f"{v.mean() * 3.6:.0f} km/h", 20, WHITE, BOLD)).arrange(DOWN, buff=0.05).move_to([RC[0], RC[1] - 0.55, 0]), a))
            g.add(fo(VGroup(L("now", 13, WHITE)).move_to([PX1 - 0.2, PY1 + 0.15, 0]), a))
            g.add(fo(VGroup(Square(0.16, stroke_width=0).set_fill(GREEN, 1), L("moving", 13, GREEN), Square(0.16, stroke_width=0).set_fill(PINK, 1), L("stopped", 13, PINK))
                     .arrange(RIGHT, buff=0.08).move_to([(PX0 + PX1) / 2 - 0.2, PY1 + 0.15, 0]), a))
            return g
        self.add(fast_redraw(scene))
