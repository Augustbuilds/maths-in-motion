import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template import *

X0, X1 = -3.3, 3.3
A = 0.36
LOOPS = 4
K = LOOPS * PI / (X1 - X0)        # fixed ends are nodes
W = TAU / 2.4                      # 2.4 s per cycle
LANES = [2.35, 1.05, -0.65]       # right-moving, left-moving, sum
D = 18.0


def y_r(x, t): return A * np.sin(K * (x - X0) - W * t)
def y_l(x, t): return A * np.sin(K * (x - X0) + W * t)


class P010StandingWaves(WonderLoop):
    SUBJECT = "Physics"
    TOPIC = "Standing Waves"
    DURATION = D
    HOOK = ("Two waves running in opposite directions add up to one that doesn't travel at all. Some points "
            "never move. That's how every guitar string, flute and violin makes its note.")

    def build(self):
        t = self.t
        xs = np.linspace(X0, X1, 260)

        def lane(fn, y, col, width, st, glow=False):
            def mk():
                tt = t.get_value(); f = self.k(st)
                g = VGroup()
                if f < 1e-3: return g
                c = VMobject(stroke_color=col, stroke_width=width).set_points_smoothly(
                    [[x, y + fn(x, tt), 0] for x in xs])
                if glow: g.add(c.copy().set_stroke(col, width + 9, opacity=0.18 * f))
                g.add(c.set_stroke(opacity=f))
                return g
            return always_redraw(mk)

        # 1 axis lines per lane
        for y, st in zip(LANES, (0.3, 1.8, 4.2)):
            self.draw(Line([X0, y, 0], [X1, y, 0], stroke_color=WHITE, stroke_width=1, stroke_opacity=0.18), st, 0.6)

        # 2 the two travelling waves
        self.add(lane(y_r, LANES[0], CYAN, 4, 0.8))
        self.reveal(VGroup(T("wave moving right", size=17, color=CYAN),
                           Arrow(ORIGIN, RIGHT * 0.5, buff=0, stroke_width=4, color=CYAN, max_tip_length_to_length_ratio=0.35)
                           ).arrange(RIGHT, buff=0.12).move_to([0, LANES[0] + 0.7, 0]), 1.0)
        self.add(lane(y_l, LANES[1], PINK, 4, 2.2))
        self.reveal(VGroup(Arrow(ORIGIN, LEFT * 0.5, buff=0, stroke_width=4, color=PINK, max_tip_length_to_length_ratio=0.35),
                           T("wave moving left", size=17, color=PINK)).arrange(RIGHT, buff=0.12)
                    .move_to([0, LANES[1] + 0.62, 0]), 2.4)

        # plus sign between lanes -> sum
        self.reveal(MathTex("+", font_size=40, color=WHITE).set_opacity(0.7).move_to([-3.7, (LANES[0] + LANES[1]) / 2, 0]), 3.4)
        self.reveal(MathTex("=", font_size=40, color=WHITE).set_opacity(0.7).move_to([-3.7, (LANES[1] + LANES[2]) / 2 - 0.05, 0]), 3.9)

        # 3 the sum: standing wave (hero green)
        env_pts = lambda sgn: [[x, LANES[2] + sgn * 2 * A * abs(np.sin(K * (x - X0))), 0] for x in xs]
        env = VGroup(*[DashedVMobject(VMobject(stroke_color=WHITE, stroke_width=1.5, stroke_opacity=0.35)
                                      .set_points_smoothly(env_pts(s)), num_dashes=60) for s in (1, -1)])
        self.reveal(env, 6.2)
        self.add(lane(lambda x, tt: y_r(x, tt) + y_l(x, tt), LANES[2], GREEN, 5, 4.6, glow=True))
        self.reveal(T("added together: a standing wave", size=17, color=GREEN).move_to([0, LANES[2] + 1.05, 0]), 5.0)

        # 4 nodes + antinodes
        nodes = VGroup(*[Dot([X0 + i * PI / K, LANES[2], 0], radius=0.08, color=WHITE) for i in range(LOOPS + 1)])
        self.reveal(nodes, 5.8)
        anti = VGroup(*[Dot([X0 + (i + 0.5) * PI / K, LANES[2], 0], radius=0.06, color=AMBER)
                        for i in range(LOOPS)])
        self.reveal(anti, 6.6)
        leg = VGroup(
            VGroup(Dot(radius=0.08, color=WHITE), T("node: never moves", size=16)).arrange(RIGHT, buff=0.12),
            VGroup(Dot(radius=0.06, color=AMBER), T("antinode: moves the most", size=16, color=AMBER)).arrange(RIGHT, buff=0.12),
        ).arrange(RIGHT, buff=0.55).move_to([0, -2.25, 0])
        self.reveal(leg[0], 5.8); self.reveal(leg[1], 6.6)

        # 5 formula
        eq = MathTex(r"y", "=", r"2A\sin(kx)", r"\cos(\omega t)", font_size=40, color=WHITE)
        eq[0].set_color(GREEN); eq[2].set_color(WHITE); eq[3].set_color(AMBER)
        eq.move_to([0, -3.15, 0])
        self.reveal(eq, 7.6)
