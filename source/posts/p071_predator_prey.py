import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template import *

A, B, DD, G = 1.0, 0.1, 0.075, 1.5
T_SIM, SIM = 3.0, 13.0
SIM_T = 24.0
D = 19.0


def simulate():
    n = 4000; h = SIM_T / n; s = np.array([10.0, 5.0]); out = [s.copy()]
    f = lambda s: np.array([A * s[0] - B * s[0] * s[1], DD * s[0] * s[1] - G * s[1]])
    for _ in range(n):
        k1 = f(s); k2 = f(s + h / 2 * k1); k3 = f(s + h / 2 * k2); k4 = f(s + h * k3)
        s = s + h / 6 * (k1 + 2 * k2 + 2 * k3 + k4); out.append(s.copy())
    return np.array(out)


POP = simulate()
XMAX, YMAX = POP[:, 0].max(), POP[:, 1].max()
rng = np.random.default_rng(9)
RP = rng.random((80, 2)); RF = rng.random((80, 2)); RK = rng.integers(1, 4, (80, 2))
BOX = (-3.7, 3.7, 1.0, 3.05)


def idx(t):
    return int(np.clip((t - T_SIM) / SIM, 0, 1) * (len(POP) - 1))


class P071PredatorPrey(WonderLoop):
    SUBJECT = "Ecology"
    TOPIC = "Predator & Prey"
    DURATION = D
    HOOK = ("More rabbits means more food for foxes, so foxes boom. Too many foxes and rabbits crash, then the "
            "foxes starve. Round and round: nature's oldest cycle, drawn by two simple equations.")

    def build(self):
        t = self.t
        self.reveal(Rectangle(width=BOX[1] - BOX[0], height=BOX[3] - BOX[2], stroke_color=WHITE, stroke_width=1.5, stroke_opacity=0.35).move_to([0, (BOX[2] + BOX[3]) / 2, 0]), 0.3)

        def field():
            tt = t.get_value(); fk = self.k(0.8); k = idx(tt); g = VGroup()
            x, y = POP[k]
            nr = int(round(x / XMAX * 60)); nf = int(round(y / YMAX * 30))
            for i in range(80):
                for n_, arr, col, r in ((nr, RP, CYAN, 0.05), (nf, RF, PINK, 0.075)):
                    if i >= n_: continue
                    u = np.abs(((arr[i] + RK[i] * tt / 17) % 2) - 1)
                    p = [BOX[0] + 0.15 + u[0] * (BOX[1] - BOX[0] - 0.3), BOX[2] + 0.12 + u[1] * (BOX[3] - BOX[2] - 0.24), 0]
                    g.add(Dot(p, radius=r, color=col).set_opacity(fk))
            return g
        self.add(always_redraw(field))

        ax = Axes(x_range=[0, SIM_T, 5], y_range=[0, max(XMAX, YMAX) * 1.05, 10], x_length=4.3, y_length=2.4,
                  axis_config=dict(stroke_color=WHITE, stroke_width=1.6, stroke_opacity=0.5, include_tip=False, include_ticks=False)).move_to([-1.35, -0.95, 0])
        self.draw(ax.copy(), 2.0, 0.7)
        ph = Axes(x_range=[0, XMAX * 1.05, 10], y_range=[0, YMAX * 1.1, 10], x_length=2.2, y_length=2.4,
                  axis_config=dict(stroke_color=WHITE, stroke_width=1.6, stroke_opacity=0.5, include_tip=False, include_ticks=False)).move_to([2.55, -0.95, 0])
        self.draw(ph.copy(), 2.4, 0.7)
        self.reveal(T("rabbits →", size=12, color=CYAN).move_to(ph.c2p(XMAX * 0.8, 0) + DOWN * 0.2), 2.6)
        self.reveal(T("foxes", size=12, color=PINK).move_to(ph.c2p(0, YMAX * 1.1) + UP * 0.15 + RIGHT * 0.2), 2.6)
        self.reveal(T("time →", size=12, opacity=0.5).move_to(ax.c2p(SIM_T * 0.9, 0) + DOWN * 0.2), 2.2)

        def curves():
            tt = t.get_value(); fk = self.kf(); k = idx(tt); g = VGroup()
            if k < 2: return g
            ks = np.linspace(0, k, min(k, 300)).astype(int); ts = ks * SIM_T / (len(POP) - 1)
            g.add(VMobject(stroke_color=CYAN, stroke_width=3.5, stroke_opacity=fk).set_points_as_corners([ax.c2p(x, POP[i, 0]) for x, i in zip(ts, ks)]),
                  VMobject(stroke_color=PINK, stroke_width=3.5, stroke_opacity=fk).set_points_as_corners([ax.c2p(x, POP[i, 1]) for x, i in zip(ts, ks)]))
            loop = VMobject(stroke_color=GREEN, stroke_width=3.5).set_points_as_corners([ph.c2p(POP[i, 0], POP[i, 1]) for i in ks])
            g.add(loop.copy().set_stroke(GREEN, 10, opacity=0.15 * fk), loop.set_stroke(opacity=fk), Dot(ph.c2p(*POP[k]), radius=0.06, color=WHITE).set_opacity(fk))
            return g
        self.add(always_redraw(curves))
        self.reveal(legend((CYAN, "rabbits"), (PINK, "foxes"), (GREEN, "the cycle"), size=15).move_to([0, -2.6, 0]), T_SIM)
        eq = MathTex(r"\dot{x} = ax - bxy", r"\qquad", r"\dot{y} = dxy - gy", font_size=32, color=WHITE)
        eq[0].set_color(CYAN); eq[2].set_color(PINK)
        eq.move_to([0, -3.3, 0])
        self.reveal(eq, T_SIM + 6.0)
