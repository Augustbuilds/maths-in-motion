import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template2 import *

RY = 0.55                                  # height of the light ray
F1, F2 = -1.7, 1.25                       # filter positions
K, WS, AMP = 5.0, 4.0, 0.62                # wave number, speed, amplitude
rng = np.random.default_rng(3)
STAR_X = np.arange(-3.45, F1 - 0.6, 0.55)


def theta2(t):
    """angle of the second filter (radians): 0 until 9.6, turns to 90°, then swings gently 0..90°"""
    if t < 9.6:
        return 0.0
    if t < 12.6:
        return np.pi / 2 * smooth01((t - 9.6) / 3.0)
    return np.pi / 4 + np.pi / 4 * np.cos(0.55 * (t - 12.6))


def filt(x, ang, a, label):
    g = VGroup(Circle(0.62, stroke_color=WHITE, stroke_width=4, stroke_opacity=a).set_fill(WHITE, 0.08 * a).move_to([x, RY, 0]))
    for k in np.linspace(-0.45, 0.45, 7):
        d = np.array([np.sin(ang), np.cos(ang)]); n = np.array([np.cos(ang), -np.sin(ang)])
        h = np.sqrt(max(0.62 ** 2 - k ** 2, 0)) * 0.92
        p0 = np.array([x, RY]) + n * k - d * h; p1 = np.array([x, RY]) + n * k + d * h
        g.add(Line([*p0, 0], [*p1, 0], stroke_color=WHITE, stroke_width=2, stroke_opacity=0.7 * a))
    g.add(fo(L(label, 18, WHITE).move_to([x, RY - 0.95, 0]), a))
    return g


def wave(x0, x1, amp, t, col, a):
    xs = np.linspace(x0, x1, 80)
    pts = [[x, RY + amp * np.sin(K * (x - WS * t)), 0] for x in xs]
    return VMobject(stroke_color=col, stroke_width=5, stroke_opacity=a).set_points_smoothly(pts)


class P135PolarisedLight(WonderLoop2):
    SUBJECT = "Physics"
    TOPIC = "Polarised Light"
    HOOK = ("Polarised light: ordinary light wiggles in every direction at once. A polarising filter only lets one "
            "direction through. Add a second filter and turn it: at 90° almost no light gets past. That's how "
            "sunglasses kill glare and how every LCD screen works.")
    CAPS = [("ordinary light wiggles in every direction", WHITE, 0.3, 4.6),
            ("a polarising filter lets one direction through", CYAN, 4.7, 9.5),
            ("turn a second filter to 90°: darkness", GREEN, 9.6, 99)]
    FACTS = [("polarised sunglasses block glare off water and roads", WHITE),
             ("every LCD screen uses two crossed polarisers", CYAN),
             ("bees navigate using polarised skylight", AMBER)]

    def build(self):
        t = self.t

        def scene():
            tt = t.get_value(); g = VGroup(); a = stage(tt, 0.1, 0.6)
            # unpolarised: little double arrows at shifting angles along the ray
            for i, x in enumerate(STAR_X):
                for j in range(3):
                    ang = (tt * 2.2 + i * 1.3 + j * np.pi / 3) % np.pi
                    d = 0.32 * np.array([np.cos(ang), np.sin(ang)])
                    g.add(Line([x - d[0], RY - d[1], 0], [x + d[0], RY + d[1], 0], stroke_color=AMBER, stroke_width=3, stroke_opacity=0.75 * a))
            g.add(fo(L("unpolarised", 18, AMBER).move_to([-2.95, RY - 0.95, 0]), a))
            k1 = stage(tt, 4.7, 0.7)
            g.add(filt(F1, 0.0, a * max(k1, 0.35), "filter 1"))
            if k1 > 1e-3:
                g.add(wave(F1 + 0.65, F2 - 0.65, AMP, tt, CYAN, k1))
            k2 = stage(tt, 9.6, 0.6)
            th = theta2(tt)
            if k2 > 1e-3:
                g.add(filt(F2, th, k2, f"filter 2: {np.degrees(th):.0f}°"))
                g.add(wave(F2 + 0.65, 3.7, AMP * np.cos(th), tt, CYAN, k2 * max(np.cos(th), 0.05)))
                pct = np.cos(th) ** 2
                bar_w = 2.6
                g.add(Rectangle(width=bar_w, height=0.32, stroke_color=WHITE, stroke_width=2, stroke_opacity=0.6 * k2).move_to([1.6, -1.3, 0]))
                if pct > 0.005:
                    g.add(Rectangle(width=bar_w * pct, height=0.32, stroke_width=0).set_fill(CYAN, 0.9 * k2)
                          .move_to([1.6 - bar_w / 2 + bar_w * pct / 2, -1.3, 0]))
                g.add(fo(L(f"light through: {100 * pct:.0f}%", 19, WHITE).move_to([1.6, -1.8, 0]), k2))
            return g
        self.add(fast_redraw(scene))
        self.reveal(VGroup(L("brightness =", 20, WHITE), M(r"\cos^2\theta", 36, GREEN)).arrange(RIGHT, buff=0.2).move_to([-1.9, -1.55, 0]), 12.8)
