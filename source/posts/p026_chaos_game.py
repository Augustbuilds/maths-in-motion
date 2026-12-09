import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template import *

V = np.array([[0, 2.85], [-2.9, -1.85], [2.9, -1.85]])
VC = [CYAN, PINK, AMBER]
NPTS = 24000
T_SLOW, N_SLOW = 2.4, 6          # first steps shown one by one
T_FAST, FAST = 7.2, 7.0          # then thousands
D = 18.0

rng = np.random.default_rng(4)
CH = rng.integers(0, 3, NPTS)
PTS = np.zeros((NPTS, 2)); p = np.array([0.4, 0.2])
for i in range(NPTS):
    p = (p + V[CH[i]]) / 2; PTS[i] = p
RGBA = np.array([rgba(VC[c], 235) for c in CH])


def count(t):
    if t < T_SLOW: return 0
    if t < T_FAST: return min(int((t - T_SLOW) / 0.75) + 1, N_SLOW)
    a = smooth01((t - T_FAST) / FAST) ** 2
    return int(N_SLOW + a * (NPTS - N_SLOW))


class P026ChaosGame(WonderLoop):
    SUBJECT = "Maths"
    TOPIC = "Chaos Game"
    DURATION = D
    HOOK = ("Pick a random corner. Jump halfway there. Mark the spot. Repeat. Pure randomness, yet after "
            "thousands of jumps a perfect fractal appears: the Sierpinski triangle.")

    def build(self):
        t = self.t
        for i, (v, c) in enumerate(zip(V, VC)):
            self.reveal(VGroup(Dot([v[0], v[1], 0], radius=0.22, color=c).set_opacity(0.25), Dot([v[0], v[1], 0], radius=0.11, color=c)), 0.3 + 0.3 * i)

        def cloud():
            tt = t.get_value(); fk = self.kf(); n = count(tt)
            if n == 0: return Group()
            im = raster(PTS[:n], RGBA[:n], (-3.2, 3.2), (-2.1, 3.1), dot=2 if n > 50 else 5)
            return Group(im.set_opacity(fk))
        self.add(redraw_group(cloud))

        def jumps():   # show the halfway jump for the slow steps
            tt = t.get_value(); fk = self.kf() * (1 - stage(tt, T_FAST, 0.5))
            n = count(tt); g = VGroup()
            if n == 0 or n > N_SLOW or fk < 1e-3: return g
            prev = np.array([0.4, 0.2]) if n == 1 else PTS[n - 2]
            v = V[CH[n - 1]]
            g.add(DashedLine([*prev, 0], [*v, 0], dash_length=0.07, stroke_color=VC[CH[n - 1]], stroke_width=2, stroke_opacity=0.6 * fk),
                  Dot([*PTS[n - 1], 0], radius=0.1, color=WHITE).set_opacity(fk))
            return g
        self.add(always_redraw(jumps))

        def ro():
            tt = t.get_value(); fk = self.k(T_SLOW)
            return VGroup(T("points:", size=18, opacity=0.8), Integer(count(tt), font_size=34, color=WHITE)).arrange(RIGHT, buff=0.14) \
                .move_to([2.45, 2.75, 0]).set_opacity(fk)
        self.add(always_redraw(ro))

        steps = VGroup(T("1. pick a random corner", size=17, opacity=0.85),
                       T("2. jump halfway to it", size=17, opacity=0.85),
                       T("3. mark the spot, repeat", size=17, opacity=0.85)).arrange(DOWN, aligned_edge=LEFT, buff=0.12)
        steps.move_to([-2.45, 2.45, 0])
        for i, s in enumerate(steps): self.reveal(s, 1.2 + 0.4 * i)
        eq = MathTex(r"P_{n+1}", "=", r"\tfrac{1}{2}", r"\left(P_n + V\right)", font_size=38, color=WHITE)
        eq[0].set_color(GREEN)
        eq.move_to([0, -2.75, 0])
        self.reveal(eq, 4.0)
        self.reveal(T("V = a randomly chosen corner", size=16, opacity=0.6).move_to([0, -3.4, 0]), 4.4)
