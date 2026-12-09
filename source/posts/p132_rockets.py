import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template2 import *

RX, NOZ = -1.2, -0.75               # rocket x, nozzle y
IGN = 1.0
rng = np.random.default_rng(4)
STARS = np.c_[rng.uniform(-3.9, 3.9, 70), rng.uniform(-2.6, 2.7, 70)]
SB = rng.uniform(0.25, 0.9, 70)
NP, PDT = 400, 0.025                  # exhaust puffs
PX = rng.normal(0, 0.09, NP); PV = rng.uniform(3.2, 4.2, NP); PS = rng.normal(0, 0.18, NP)


def pill(m, a, pad=0.14):
    bg = RoundedRectangle(corner_radius=0.1, width=m.width + 2 * pad, height=m.height + 1.4 * pad, stroke_width=0).set_fill(BLACK, 0.8 * a).move_to(m)
    return VGroup(bg, fo(m, a))


def speed(t):            # km/s shown on screen
    return 0.0 if t < IGN else 0.3 * (t - IGN) + 0.004 * (t - IGN) ** 2


def dist(t):            # how far the star field has scrolled
    return 0.0 if t < IGN else 0.08 * (t - IGN) ** 2


class P132Rockets(WonderLoop2):
    SUBJECT = "Physics"
    TOPIC = "How Rockets Push"
    HOOK = ("How do rockets push in empty space, with nothing to push against? They push on their own exhaust. The rocket "
            "throws gas backwards very fast, and the gas pushes the rocket forwards just as hard: Newton's third law.")
    CAPS = [("a rocket throws gas out of the back, fast", WHITE, 0.3, 4.6),
            ("the gas pushes back on the rocket, just as hard", GREEN, 4.7, 9.6),
            ("no air needed: it works in empty space", CYAN, 9.7, 99)]
    FACTS = [("it pushes on its own exhaust, not on the air", WHITE),
             ("Saturn V burned about 13 tonnes of fuel a second at launch", AMBER),
             ("that's Newton's third law: every push has an equal push back", GREEN)]

    def build(self):
        t = self.t

        def sky():
            tt = t.get_value(); g = VGroup(); a = stage(tt, 0.1, 0.6)
            d = dist(tt)
            for (x, y), b in zip(STARS, SB):
                yy = (y - d * b - (-2.6)) % 5.3 + (-2.6)
                g.add(Dot([x, yy, 0], radius=0.025 + 0.02 * b, color=WHITE).set_opacity(a * b))
            return g
        self.add(fast_redraw(sky))

        def rocket():
            tt = t.get_value(); g = VGroup(); a = stage(tt, 0.1, 0.6)
            # exhaust
            if tt > IGN:
                n_now = int((tt - IGN) / PDT)
                for n in range(max(0, n_now - 34), n_now + 1):
                    i = n % NP; te = IGN + n * PDT
                    age = tt - te
                    y = NOZ - 0.1 - PV[i] * age
                    if y < -2.55:
                        continue
                    x = RX + PX[i] + PS[i] * age * 1.5
                    f = max(0, 1 - age / 0.8)
                    g.add(Circle(0.07 + 0.12 * age, stroke_width=0).set_fill(AMBER if age < 0.18 else PINK, 0.75 * f * a).move_to([x, y, 0]))
                fl = 0.55 + 0.1 * np.sin(37 * tt)
                g.add(Polygon([RX - 0.17, NOZ, 0], [RX + 0.17, NOZ, 0], [RX, NOZ - fl, 0], stroke_width=0).set_fill(WHITE, 0.95 * a))
            body = VGroup(
                Polygon([RX - 0.25, 0.9, 0], [RX + 0.25, 0.9, 0], [RX, 1.55, 0], stroke_width=0).set_fill(WHITE, a),
                Rectangle(width=0.5, height=1.55, stroke_width=0).set_fill(WHITE, a).move_to([RX, 0.125, 0]),
                Polygon([RX - 0.25, -0.2, 0], [RX - 0.55, -0.75, 0], [RX - 0.25, -0.55, 0], stroke_width=0).set_fill(PINK, a),
                Polygon([RX + 0.25, -0.2, 0], [RX + 0.55, -0.75, 0], [RX + 0.25, -0.55, 0], stroke_width=0).set_fill(PINK, a),
                Polygon([RX - 0.15, -0.65, 0], [RX + 0.15, -0.65, 0], [RX + 0.2, NOZ, 0], [RX - 0.2, NOZ, 0], stroke_width=0).set_fill(GREY_B, a),
                Circle(0.12, stroke_color=BLACK, stroke_width=3).set_fill(CYAN, a).move_to([RX, 0.55, 0]))
            g.add(body)
            # force arrows: equal and opposite
            kf = stage(tt, 4.9, 0.6)
            if kf > 1e-3:
                g.add(Arrow([RX + 0.75, 0.0, 0], [RX + 0.75, 1.5, 0], buff=0, stroke_width=9, color=GREEN, max_tip_length_to_length_ratio=0.2).set_opacity(kf))
                g.add(pill(L("gas pushes rocket", 19, GREEN, BOLD).move_to([RX + 2.4, 1.0, 0]), kf))
                g.add(Arrow([RX + 0.75, -1.0, 0], [RX + 0.75, -2.5, 0], buff=0, stroke_width=9, color=PINK, max_tip_length_to_length_ratio=0.2).set_opacity(kf))
                g.add(pill(L("rocket pushes gas", 19, PINK, BOLD).move_to([RX + 2.4, -1.9, 0]), kf))
                g.add(pill(L("equal and opposite", 19, WHITE).move_to([RX + 2.4, -0.45, 0]), stage(tt, 6.0, 0.6)))
            ks = stage(tt, 1.6, 0.5)
            if ks > 1e-3:
                g.add(pill(VGroup(L("speed", 18, WHITE), L(f"{speed(tt):.1f} km/s", 26, AMBER, BOLD)).arrange(DOWN, buff=0.1)
                           .move_to([2.6, 2.1, 0]), ks))
            return g
        self.add(fast_redraw(rocket))
        eq = VGroup(L("push", 22, GREEN, BOLD), L("=", 22), L("gas per second", 22, AMBER), L("×", 22), L("gas speed", 22, PINK)).arrange(RIGHT, buff=0.18)
        self.add(fast_redraw(lambda: pill(eq.copy().move_to([0, -2.95, 0]), stage(self.t.get_value(), 11.0, 0.6))))
