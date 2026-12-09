import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template2 import *

R, PY, LS, A, P = 0.3, 2.25, 2.85, 0.6, 1.5
XS = [-1.2, -0.6, 0.0, 0.6, 1.2]
REL1, REL2 = 1.6, 9.0          # release times (one ball, then two)
END1 = REL1 + 4 * P            # one-ball mode ends with the left ball raised again


def swing(t):
    """(n_moving, signed angle): negative = left group out, positive = right group out."""
    if t < REL1:
        return 1, -A * smooth01((t - 0.8) / 0.8)
    if t < END1:
        return 1, -A * np.cos(2 * np.pi * (t - REL1) / P)
    if t < REL2 - 1.0:
        return 1, -A * (1 - smooth01((t - END1) / 0.6))
    if t < REL2:
        return 2, -A * smooth01((t - (REL2 - 0.8)) / 0.8)
    return 2, -A * np.cos(2 * np.pi * (t - REL2) / P)


def impact(t):
    """0..1 flash just after each collision"""
    for rel, end in ((REL1, END1), (REL2, 99)):
        if rel <= t < end:
            ph = ((t - rel) / P) % 0.5           # collisions every half period, at 1/4 and 3/4
            d = (ph - 0.25) * P
            return float(np.clip(1 - d / 0.25, 0, 1)) if d >= 0 else 0.0
    return 0.0


class P128NewtonsCradle(WonderLoop2):
    SUBJECT = "Physics"
    TOPIC = "Newton's Cradle"
    HOOK = ("Newton's cradle: lift one ball and exactly one flies out the other side. Lift two and two fly out, never "
            "one going twice as fast. Momentum and energy both have to be conserved, and this is the only way to do both.")
    CAPS = [("lift one ball: exactly one flies out", AMBER, 0.3, 7.9),
            ("lift two: two fly out, every time", CYAN, 8.0, 12.4),
            ("the only way to keep momentum AND energy", GREEN, 12.5, 99)]
    FACTS = [("the 'click' is the impact running through the balls as a wave", WHITE),
             ("real cradles slowly stop: energy leaks out as sound and heat", AMBER),
             ("named after Newton's laws of motion", CYAN)]

    def build(self):
        t = self.t
        self.reveal(Line([-2.3, PY, 0], [2.3, PY, 0], stroke_color=WHITE, stroke_width=7), 0.1)
        for x in (-2.3, 2.3):
            self.reveal(Line([x, PY, 0], [x, PY - 3.6, 0], stroke_color=WHITE, stroke_width=4, stroke_opacity=0.5), 0.1)
        self.reveal(Line([-2.7, PY - 3.6, 0], [2.7, PY - 3.6, 0], stroke_color=WHITE, stroke_width=5, stroke_opacity=0.5), 0.1)

        def scene():
            tt = t.get_value(); g = VGroup(); a = stage(tt, 0.1, 0.6)
            n, th = swing(tt)
            col = AMBER if n == 1 else CYAN
            for i, x in enumerate(XS):
                ang = 0.0
                if th < 0 and i < n:
                    ang = th
                if th > 0 and i >= 5 - n:
                    ang = th
                piv = np.array([x, PY])
                c = piv + LS * np.array([np.sin(ang), -np.cos(ang)])
                moving = (i < n) or (i >= 5 - n)
                g.add(Line([*piv, 0], [*c, 0], stroke_color=WHITE, stroke_width=2, stroke_opacity=0.7 * a))
                g.add(Circle(R, stroke_color=WHITE, stroke_width=2).set_fill(col if moving else WHITE, (0.95 if moving else 0.75) * a).move_to([*c, 0]))
                g.add(Circle(R * 0.28, stroke_width=0).set_fill(WHITE, 0.6 * a).move_to([c[0] - 0.09, c[1] + 0.1, 0]))
            f = impact(tt)
            if f > 0:      # a small spark above the middle ball at each click
                c0 = np.array([0, PY - LS + R + 0.12])
                for ang in (60, 90, 120):
                    d = np.array([np.cos(np.radians(ang)), np.sin(np.radians(ang))])
                    g.add(Line([*(c0 + d * 0.05), 0], [*(c0 + d * (0.12 + 0.18 * (1 - f))), 0], stroke_color=WHITE,
                               stroke_width=3, stroke_opacity=0.9 * f))
            return g
        self.add(fast_redraw(scene))

        def counter():
            tt = t.get_value(); n, _ = swing(tt); a = stage(tt, 1.2, 0.5)
            c = AMBER if n == 1 else CYAN
            return fo(VGroup(L(f"{n} in", 26, c, BOLD), L("→", 26, WHITE), L(f"{n} out", 26, c, BOLD)).arrange(RIGHT, buff=0.3)
                      .move_to([0, -1.75, 0]), a)
        self.add(fast_redraw(counter))
        r1 = VGroup(L("momentum in = momentum out", 20, AMBER), M(r"\checkmark", 36, GREEN)).arrange(RIGHT, buff=0.2).move_to([0, -2.45, 0])
        r2 = VGroup(L("energy in = energy out", 20, CYAN), M(r"\checkmark", 36, GREEN)).arrange(RIGHT, buff=0.2).move_to([0, -2.95, 0])
        self.reveal(r1, 12.7)
        self.reveal(r2, 13.4)
