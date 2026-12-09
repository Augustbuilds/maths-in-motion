import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template import *

NS = 20; N = NS * NS                    # 400 atoms
SP = 0.13
GC = np.array([0, 1.62, 0])             # grid centre
H = 2.2                                 # half-life on screen (s)
T0 = 4.0                                # clock starts
D = 18.5
rng = np.random.default_rng(5)
q = (np.arange(N) + 0.5) / N
DECAY = T0 - H * np.log2(1 - q)         # exact halving every H seconds
rng.shuffle(DECAY)
POS = np.array([[GC[0] + (c - (NS - 1) / 2) * SP, GC[1] + ((NS - 1) / 2 - r) * SP, 0] for r in range(NS) for c in range(NS)])
MAXH = 5.5


def remaining(t):
    return int((DECAY > t).sum())


class P082HalfLife(WonderLoop):
    SUBJECT = "Physics"
    TOPIC = "Radioactive Half-Life"
    DURATION = D
    HOOK = ("You can never predict when one radioactive atom will decay. But give it a crowd and it's clockwork: "
            "after one half-life, exactly half are gone. Then half of what's left. Then half again.")

    def build(self):
        t = self.t
        dots = VGroup(*[Dot(p, radius=0.045, color=GREEN) for p in POS])
        amber, dim = ManimColor(AMBER), ManimColor(WHITE)

        def upd(m):
            tt = t.get_value(); fk = self.kf()
            for i, d in enumerate(m):
                a = stage(tt, 0.4 + (i // NS) * 0.04, 0.5)
                td = DECAY[i]
                if tt < td:
                    d.set_fill(GREEN, opacity=a * fk)
                elif tt < td + 0.35:
                    d.set_fill(amber, opacity=fk)
                else:
                    d.set_fill(dim, opacity=0.13 * fk)
        dots.add_updater(upd); upd(dots); self.add(dots)

        lg = VGroup(VGroup(Dot(radius=0.06, color=GREEN), T("not yet decayed", size=14, opacity=0.85)).arrange(RIGHT, buff=0.1),
                    VGroup(Dot(radius=0.06, color=AMBER), T("decaying", size=14, opacity=0.85)).arrange(RIGHT, buff=0.1),
                    VGroup(Dot(radius=0.06, color=WHITE).set_opacity(0.3), T("decayed", size=14, opacity=0.85)).arrange(RIGHT, buff=0.1)
                    ).arrange(DOWN, aligned_edge=LEFT, buff=0.18).move_to([-2.95, 1.62, 0])
        self.reveal(lg, 1.6)

        def ro():
            tt = t.get_value(); fk = self.k(2.2)
            return VGroup(T("atoms left", size=15, opacity=0.7), Integer(remaining(tt), font_size=40, color=GREEN)
                          ).arrange(DOWN, buff=0.08).move_to([2.95, 1.62, 0]).set_opacity(fk)
        self.add(always_redraw(ro))

        ax = Axes(x_range=[0, MAXH * H, H], y_range=[0, 400, 100], x_length=6.2, y_length=1.95,
                  axis_config=dict(stroke_color=WHITE, stroke_width=1.8, stroke_opacity=0.55, include_tip=False, include_ticks=False)
                  ).move_to([0.2, -1.2, 0])
        self.draw(ax.copy(), 2.6, 0.8)
        self.reveal(T("time →", size=13, opacity=0.5).move_to(ax.c2p(MAXH * H, 0) + DOWN * 0.22 + LEFT * 0.2), 3.0)
        self.reveal(T("atoms", size=13, opacity=0.5).move_to(ax.c2p(0, 400) + LEFT * 0.45), 3.0)

        marks = VGroup()
        for k, lab in enumerate([r"\tfrac{1}{2}", r"\tfrac{1}{4}", r"\tfrac{1}{8}", r"\tfrac{1}{16}"], start=1):
            x = k * H; y = 400 / 2 ** k
            marks.add(VGroup(DashedLine(ax.c2p(x, 0), ax.c2p(x, y), dash_length=0.05, stroke_color=CYAN, stroke_width=1.5, stroke_opacity=0.6),
                             DashedLine(ax.c2p(0, y), ax.c2p(x, y), dash_length=0.05, stroke_color=CYAN, stroke_width=1.2, stroke_opacity=0.35),
                             MathTex(lab, font_size=28, color=CYAN).move_to(ax.c2p(x, y) + UR * 0.24 + RIGHT * 0.05),
                             T(f"{k}", size=13, color=CYAN, opacity=0.8).move_to(ax.c2p(x, 0) + DOWN * 0.22)))
        for k in range(4):
            self.reveal(marks[k], T0 + (k + 1) * H, 0.5)
        self.reveal(T("half-lives:", size=13, color=CYAN, opacity=0.8).move_to(ax.c2p(0, 0) + DOWN * 0.22 + RIGHT * 0.35), T0 + H)

        def trace():
            tt = t.get_value(); fk = self.kf(); g = VGroup()
            if tt <= T0: return g
            te = min(tt, T0 + MAXH * H)
            xs = np.linspace(T0, te, max(int((te - T0) * 20), 2))
            ln = VMobject(stroke_color=GREEN, stroke_width=3.5).set_points_as_corners([ax.c2p(x - T0, remaining(x)) for x in xs])
            g.add(ln.copy().set_stroke(GREEN, 10, opacity=0.14 * fk), ln.set_stroke(opacity=fk),
                  Dot(ax.c2p(te - T0, remaining(te)), radius=0.07, color=WHITE).set_opacity(fk))
            return g
        self.add(always_redraw(trace))

        eq = MathTex(r"N", "=", r"N_0", r"\left(\tfrac{1}{2}\right)^{t / t_{1/2}}", font_size=40, color=WHITE)
        eq[0].set_color(GREEN); eq[2].set_color(GREEN)
        eq.move_to([-1.1, -3.1, 0])
        self.reveal(eq, T0 + 2 * H + 0.4)
        self.reveal(VGroup(MathTex(r"t_{1/2}", font_size=32, color=CYAN), T("= half-life", size=15, opacity=0.8)).arrange(RIGHT, buff=0.12).move_to([2.0, -3.1, 0]), T0 + 2 * H + 0.8)
