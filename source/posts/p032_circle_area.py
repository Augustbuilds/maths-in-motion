import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template import *

R = 1.35
O = np.array([0, 1.25, 0])
N = 16
DA = TAU / N
W = PI * R / (N / 2)             # arc length per slice
YB = -1.05                        # bottom of the rearranged strip
X0 = -PI * R / 2 + W / 2
T_MOVE, MOVE = 5.2, 2.6
D = 18.0


def lerp_ang(a, b, s):
    d = (b - a + PI) % TAU - PI
    return a + d * s


def slice_state(i, m):
    """apex position and direction (apex -> arc) for slice i at mix m."""
    d0 = i * DA + DA / 2
    j = i // 2
    if i % 2 == 0:   # points down: apex on top
        apex1 = np.array([X0 + j * W, YB + R, 0]); d1 = -PI / 2
    else:            # points up: apex at the bottom
        apex1 = np.array([X0 + j * W + W / 2, YB, 0]); d1 = PI / 2
    mm = smooth01((m - 0.02 * i) / (1 - 0.02 * N) if m > 0 else 0)
    return O * (1 - mm) + apex1 * mm, lerp_ang(d0, d1, mm)


class P032CircleArea(WonderLoop):
    SUBJECT = "Maths"
    TOPIC = "Area of a Circle"
    DURATION = D
    HOOK = ("Why is a circle's area πr²? Cut it into thin slices and lay them head to tail. They form a "
            "rectangle, half the circumference wide and one radius tall.")

    def build(self):
        t = self.t
        ring = Circle(radius=R, stroke_color=WHITE, stroke_width=3).move_to(O)
        self.draw(ring, 0.3, 1.0)
        ring.add_updater(lambda m: m.set_stroke(opacity=m.get_stroke_opacity() * (1 - stage(t.get_value(), T_MOVE, 0.5))))

        def radius():
            tt = t.get_value(); f = self.k(1.3) * (1 - stage(tt, T_MOVE, 0.4))
            return VGroup(Line(O, O + RIGHT * R, stroke_color=AMBER, stroke_width=4),
                          MathTex("r", font_size=34, color=AMBER).move_to(O + RIGHT * R / 2 + UP * 0.25)).set_opacity(f)
        self.add(always_redraw(radius))

        def slices():
            tt = t.get_value(); fk = self.kf(); g = VGroup()
            m = np.clip((tt - T_MOVE) / MOVE, 0, 1)
            for i in range(N):
                a = stage(tt, 2.0 + 0.1 * i, 0.4) * fk
                if a < 1e-3: continue
                apex, d = slice_state(i, m)
                col = CYAN if i % 2 == 0 else PINK
                g.add(Sector(radius=R, angle=DA, start_angle=d - DA / 2, arc_center=apex, fill_color=col, fill_opacity=0.85 * a,
                             stroke_color=BLACK, stroke_width=1.5))
            return g
        self.add(always_redraw(slices))
        self.reveal(T("cut into 16 slices", size=17, opacity=0.75).move_to([0, 3.05, 0]), 2.2)

        after = T_MOVE + MOVE + 0.3
        width = VGroup(DoubleArrow([X0 - W / 2, YB - 0.3, 0], [X0 + 7 * W + W, YB - 0.3, 0], buff=0, stroke_width=3, color=GREEN,
                                   max_tip_length_to_length_ratio=0.04),
                       MathTex(r"\pi r", font_size=36, color=GREEN).move_to([0, YB - 0.65, 0]))
        self.reveal(width, after)
        self.reveal(T("half the circumference", size=15, color=GREEN).move_to([0, YB - 1.05, 0]), after + 0.3)
        height = VGroup(DoubleArrow([X0 - W / 2 - 0.3, YB, 0], [X0 - W / 2 - 0.3, YB + R, 0], buff=0, stroke_width=3, color=AMBER,
                                    max_tip_length_to_length_ratio=0.1),
                        MathTex("r", font_size=36, color=AMBER).move_to([X0 - W / 2 - 0.6, YB + R / 2, 0]))
        self.reveal(height, after + 0.5)
        self.reveal(T("≈ a rectangle", size=17, opacity=0.75).move_to([2.9, YB + R / 2, 0]), after + 0.8)
        eq = MathTex(r"\text{Area}", "=", r"\pi r", r"\times", "r", "=", r"\pi r^2", font_size=46, color=WHITE)
        eq[2].set_color(GREEN); eq[4].set_color(AMBER); eq[6].set_color(GREEN)
        eq.move_to([0, -3.15, 0])
        self.reveal(eq, after + 1.3)
