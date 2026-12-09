import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template import *

C0 = np.array([-1.35, 0.45, 0]); H = 2.3            # square half-size
NPTS = 20000
T_DROP, DROP = 3.2, 11.0
D = 18.0

rng = np.random.default_rng(9)
XY = rng.uniform(-1, 1, (NPTS, 2))
INSIDE = (XY ** 2).sum(1) <= 1
RGBA = np.array([rgba(CYAN, 235) if i else rgba(PINK, 235) for i in INSIDE])
PTS = XY * H + C0[:2]
CUM_IN = np.cumsum(INSIDE)


def count(t):
    a = np.clip((t - T_DROP) / DROP, 0, 1)
    return int(NPTS * a ** 2.2)


class P028MonteCarloPi(WonderLoop):
    SUBJECT = "Maths"
    TOPIC = "Monte Carlo π"
    DURATION = D
    HOOK = ("Throw random dots at a square with a circle inside. Count how many land in the circle, multiply by 4, "
            "and you get π. Randomness, used to measure a perfect circle.")

    def build(self):
        t = self.t
        sq = Square(2 * H, stroke_color=WHITE, stroke_width=2.5, stroke_opacity=0.8).move_to(C0)
        self.draw(sq, 0.3, 0.8)
        ci = Circle(radius=H, stroke_color=GREEN, stroke_width=4).move_to(C0)
        self.draw(VGroup(ci.copy().set_stroke(GREEN, 12, opacity=0.18), ci), 1.1, 1.0)

        def cloud():
            tt = t.get_value(); fk = self.kf(); n = count(tt)
            if n == 0: return Group()
            return Group(raster(PTS[:n], RGBA[:n], (C0[0] - H, C0[0] + H), (C0[1] - H, C0[1] + H), dot=3 if n < 3000 else 2).set_opacity(fk))
        self.add(redraw_group(cloud))

        def ro():
            tt = t.get_value(); fk = self.k(T_DROP); n = max(count(tt), 1)
            ins = int(CUM_IN[n - 1]); est = 4 * ins / n
            col = GREEN
            g = VGroup(
                VGroup(T("total dots", size=16, opacity=0.7), Integer(n, font_size=34, color=WHITE)).arrange(DOWN, buff=0.08),
                VGroup(T("inside circle", size=16, color=CYAN), Integer(ins, font_size=34, color=CYAN)).arrange(DOWN, buff=0.08),
                VGroup(T("4 × inside ÷ total", size=16, color=GREEN), DecimalNumber(est, num_decimal_places=4, font_size=44, color=GREEN)).arrange(DOWN, buff=0.08),
            ).arrange(DOWN, buff=0.4).move_to([2.55, 0.45, 0])
            return g.set_opacity(fk)
        self.add(always_redraw(ro))

        leg = legend((CYAN, "inside the circle"), (PINK, "outside"), size=16).move_to([0, -2.3, 0])
        self.reveal(leg, T_DROP + 0.5)
        eq = MathTex(r"\pi", r"\approx", r"4 \times \frac{\text{inside}}{\text{total}}", font_size=40, color=WHITE)
        eq[0].set_color(GREEN)
        eq.move_to([-0.9, -3.1, 0])
        self.reveal(eq, 5.0)
        self.reveal(MathTex(r"\pi = 3.14159\ldots", font_size=34, color=WHITE).set_opacity(0.7).move_to([2.45, -3.1, 0]), T_DROP + DROP + 0.3)
