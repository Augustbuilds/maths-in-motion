import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template import *

N = 520                                   # seeds
GOLDEN = 360 * (1 - 2 / (1 + np.sqrt(5)))  # 137.5077...
SWING = 1.3                               # degrees either side
CENTER = np.array([0, 0.5, 0])
C = 0.098                                 # spacing (r = C * sqrt(n))


def angle_at(t, dur):
    # sin^3 lingers near the golden angle, sweeps quickly through the "wrong" angles
    return GOLDEN + SWING * np.sin(TAU * t / dur) ** 3


class P002GoldenAngle(WonderLoop):
    SUBJECT = "Maths"
    TOPIC = "Golden Angle"
    DURATION = 20.0
    HOOK = ("A sunflower turns 137.5° before placing each new seed. Change that angle by even a hair "
            "and the perfect packing breaks into empty spokes. Nature found the golden angle first.")

    def build(self):
        t = self.t
        cols = [interpolate_color(ManimColor(CYAN), ManimColor(GREEN), (n / N) ** 0.7) for n in range(N)]
        seeds = VGroup(*[Dot(radius=0.028 + 0.034 * np.sqrt(n / N), color=cols[n]) for n in range(N)])

        def place(m):
            a = np.deg2rad(angle_at(t.get_value(), self.DURATION))
            for n, d in enumerate(m):
                r = C * np.sqrt(n + 0.5)
                d.move_to(CENTER + r * np.array([np.cos(n * a), np.sin(n * a), 0]))
        seeds.add_updater(place); place(seeds)

        # the turn itself: seed 0 -> seed 1 arc, live
        def turn_arc():
            a = angle_at(t.get_value(), self.DURATION)
            return Arc(radius=0.42, start_angle=0, angle=np.deg2rad(a), arc_center=CENTER,
                       stroke_color=AMBER, stroke_width=3)

        # readout
        num = DecimalNumber(GOLDEN, num_decimal_places=2, unit="^\\circ", font_size=46, color=WHITE)
        num.add_updater(lambda m: m.set_value(angle_at(t.get_value(), self.DURATION)))
        num.move_to([0, -2.28, 0])

        def tag():
            off = abs(angle_at(t.get_value(), self.DURATION) - GOLDEN)
            on = 1 - smooth01(off / 0.6)
            g = T("golden angle", size=22, weight=MEDIUM, color=GREEN).set_opacity(0.25 + 0.75 * on)
            return g.next_to(num, DOWN, buff=0.14)

        formula = MathTex(r"360^\circ\Big(1-\tfrac{1}{\varphi}\Big)\approx 137.5^\circ", r"\quad \varphi=\tfrac{1+\sqrt5}{2}",
                          font_size=30, color=WHITE).set_opacity(0.8)
        formula.move_to([0, -3.35, 0])
        formula[0].set_color(GREEN)

        cap = T("each dot = one seed, turned by the same angle", size=18, opacity=0.6)
        cap.move_to([0, 3.05, 0])
        leg = VGroup(
            VGroup(Line(ORIGIN, RIGHT * 0.3, stroke_color=AMBER, stroke_width=4), T("turn per seed", size=17, opacity=0.85)).arrange(RIGHT, buff=0.12),
        ).move_to([2.55, -2.28, 0])
        leg2 = VGroup(Dot(radius=0.05, color=CYAN), Dot(radius=0.06, color=GREEN),
                      T("new → old seeds", size=17, opacity=0.85)).arrange(RIGHT, buff=0.1).move_to([-2.5, -2.28, 0])

        self.add(seeds, always_redraw(turn_arc), num, always_redraw(tag), formula, cap, leg, leg2)
