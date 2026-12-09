import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template import *

N = 170
BX = (-3.55, 0.05); BY = (-1.35, 2.75)
FPS = 30
D = 19.0
T_START = 3.0
R_INF, P_INF, SICK = 0.2, 0.22, 3.2
rng = np.random.default_rng(8)
P0 = rng.random((N, 2)); KV = rng.uniform(0.05, 0.12, (N, 2)) * rng.choice([-1, 1], (N, 2))
NT = int(D * FPS) + 2


def pos_at(k):
    tt = k / FPS
    u = np.abs(((P0 + KV * tt) % 2) - 1)
    return np.column_stack([BX[0] + 0.1 + u[:, 0] * (BX[1] - BX[0] - 0.2), BY[0] + 0.1 + u[:, 1] * (BY[1] - BY[0] - 0.2)])


# state: 0 S, 1 I, 2 R ; precompute
STATE = np.zeros((NT, N), int); INF_T = np.full(N, -1.0)
cur = np.zeros(N, int)
for k in range(NT):
    tt = k / FPS
    if tt >= T_START and not (cur > 0).any():
        cur[0] = 1; INF_T[0] = tt
    if (cur == 1).any():
        p = pos_at(k)
        I = np.where(cur == 1)[0]; S = np.where(cur == 0)[0]
        if len(S):
            d = np.linalg.norm(p[S][:, None, :] - p[I][None, :, :], axis=2)
            near = (d < R_INF).any(axis=1)
            hit = near & (rng.random(len(S)) < P_INF)
            cur[S[hit]] = 1; INF_T[S[hit]] = tt
        rec = (cur == 1) & (tt - INF_T > SICK)
        cur[rec] = 2
    STATE[k] = cur
COUNTS = np.stack([(STATE == s).sum(1) for s in range(3)], 1)
COL = [CYAN, PINK, GREEN]


class P049Epidemic(WonderLoop):
    SUBJECT = "Epidemiology"
    TOPIC = "How Epidemics Spread"
    DURATION = D
    HOOK = ("One sick person meets a few others, each of them meets a few more… That's how an outbreak "
            "explodes, peaks, and fades as more people recover and become immune.")

    def build(self):
        t = self.t
        box = Rectangle(width=BX[1] - BX[0], height=BY[1] - BY[0], stroke_color=WHITE, stroke_width=2, stroke_opacity=0.5)
        box.move_to([(BX[0] + BX[1]) / 2, (BY[0] + BY[1]) / 2, 0])
        self.draw(box, 0.3, 0.8)

        dots = VGroup(*[Dot(radius=0.05) for _ in range(N)])
        def upd(m):
            tt = t.get_value(); k = min(int(tt * FPS), NT - 1); p = pos_at(k); fk = self.kf()
            for i, d in enumerate(m):
                a = stage(tt, 0.6 + 0.008 * i, 0.4) * fk
                d.move_to([p[i, 0], p[i, 1], 0]).set_color(COL[STATE[k, i]]).set_opacity(a)
        dots.add_updater(upd); upd(dots); self.add(dots)

        ax = Axes(x_range=[0, D - T_START, 5], y_range=[0, N, 50], x_length=3.1, y_length=3.6,
                  axis_config=dict(stroke_color=WHITE, stroke_width=1.8, stroke_opacity=0.5, include_tip=False, include_ticks=False)).move_to([2.05, 0.7, 0])
        self.draw(ax.copy(), 1.6, 0.8)
        self.reveal(T("people", size=13, opacity=0.5).move_to(ax.c2p(0, N) + UP * 0.2 + RIGHT * 0.3), 2.0)
        self.reveal(T("time →", size=13, opacity=0.5).move_to(ax.c2p(D - T_START, 0) + DOWN * 0.22 + LEFT * 0.3), 2.0)

        def curves():
            tt = t.get_value(); fk = self.kf(); g = VGroup()
            k = min(int(tt * FPS), NT - 1); k0 = int(T_START * FPS)
            if k <= k0 + 1: return g
            ks = np.linspace(k0, k, min(k - k0, 200)).astype(int)
            for s in range(3):
                c = VMobject(stroke_color=COL[s], stroke_width=3.5 if s != 1 else 4.5).set_points_as_corners([ax.c2p((kk - k0) / FPS, COUNTS[kk, s]) for kk in ks])
                g.add(c.set_stroke(opacity=fk))
            return g
        self.add(always_redraw(curves))

        def ro():
            tt = t.get_value(); fk = self.k(T_START); k = min(int(tt * FPS), NT - 1)
            g = VGroup(*[VGroup(T(nm, size=15, color=c), Integer(int(COUNTS[k, s]), font_size=32, color=c)).arrange(DOWN, buff=0.06)
                         for s, (nm, c) in enumerate((("healthy", CYAN), ("infected", PINK), ("recovered", GREEN)))]).arrange(RIGHT, buff=0.8).move_to([0, -1.95, 0])
            return g.set_opacity(fk)
        self.add(always_redraw(ro))
        self.reveal(T("sick dots infect whoever they touch, then recover", size=15, opacity=0.65).move_to([0, 3.12, 0]), T_START)
        eq = MathTex(r"R_0 > 1", r"\;\Rightarrow\;", r"\text{it spreads}", font_size=38, color=WHITE)
        eq[0].set_color(PINK); eq[2].set_color(PINK)
        eq.move_to([0, -2.85, 0])
        self.reveal(eq, 9.0)
        self.reveal(T("R₀ = how many people one sick person infects", size=15, opacity=0.6).move_to([0, -3.45, 0]), 9.4)
