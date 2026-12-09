import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template import *

T_D, T_S, T_EQ = 1.3, 2.4, 3.6
T_SH1, T_SH2 = 6.0, 10.4
D = 18.5


def dD(t): return 2.0 * smooth01((t - T_SH1) / 1.6)
def dS(t): return 2.5 * smooth01((t - T_SH2) / 1.6)
def demand(q, s): return 8.6 - 0.8 * (q - s)
def supply(q, s): return 1.4 + 0.7 * (q - s)


def eq_pt(t):
    a, b = dD(t), dS(t)
    q = (8.6 - 1.4 + 0.8 * a + 0.7 * b) / 1.5
    return q, supply(q, b)


class P087SupplyDemand(WonderLoop):
    SUBJECT = "Economics"
    TOPIC = "Supply & Demand"
    DURATION = D
    HOOK = ("Why do concert tickets cost a fortune but tomatoes crash in summer? Two lines decide every price: "
            "how many people want it and how many can make it. The price sits where they cross.")

    def build(self):
        t = self.t
        ax = Axes(x_range=[0, 10, 2], y_range=[0, 10, 2], x_length=5.6, y_length=4.6,
                  axis_config=dict(stroke_color=WHITE, stroke_width=2, stroke_opacity=0.55, include_tip=False, include_ticks=False)
                  ).move_to([0.25, 0.45, 0])
        self.draw(ax.copy(), 0.2, 0.9)
        self.reveal(T("quantity →", size=14, opacity=0.55).move_to(ax.c2p(8.9, 0) + DOWN * 0.25), 0.8)
        self.reveal(T("price", size=14, opacity=0.55).move_to(ax.c2p(0, 10) + LEFT * 0.45), 0.8)

        def curve(fn, shift_fn, c, start, ghost):
            def f():
                tt = t.get_value(); fk = self.kf(); s = shift_fn(tt); g = VGroup()
                a = stage(tt, start, 1.0)
                if a < 1e-3: return g
                q0, q1 = 0.4, 9.6
                pts = [ax.c2p(q, np.clip(fn(q, s), 0, 10)) for q in (q0, q0 + (q1 - q0) * a)]
                if s > 0.02:
                    g.add(DashedLine(ax.c2p(q0, fn(q0, 0)), ax.c2p(q1, fn(q1, 0)), dash_length=0.08, stroke_color=c, stroke_width=2, stroke_opacity=0.35 * fk * min(s / 0.5, 1)))
                ln = Line(*pts, stroke_color=c, stroke_width=5)
                g.add(ln.copy().set_stroke(c, 14, opacity=0.14 * fk), ln.set_stroke(opacity=fk))
                return g
            return f
        self.add(always_redraw(curve(demand, dD, CYAN, T_D, True)), always_redraw(curve(supply, dS, PINK, T_S, True)))

        def labels():
            tt = t.get_value(); fk = self.kf()
            sd, ss = dD(tt), dS(tt)
            return VGroup(T("demand", size=16, color=CYAN, weight=MEDIUM).move_to(ax.c2p(1.4, demand(1.4, sd)) + DOWN * 0.4 + LEFT * 0.45).set_opacity(self.k(T_D + 0.8)),
                          T("supply", size=16, color=PINK, weight=MEDIUM).move_to(ax.c2p(9.6, supply(9.6, ss)) + UP * 0.3 + LEFT * 0.2).set_opacity(self.k(T_S + 0.8)))
        self.add(always_redraw(labels))

        def equil():
            tt = t.get_value(); fk = self.k(T_EQ); g = VGroup()
            if fk < 1e-3: return g
            q, p = eq_pt(tt); pt = ax.c2p(q, p)
            g.add(DashedLine(ax.c2p(q, 0), pt, dash_length=0.06, stroke_color=WHITE, stroke_width=1.5, stroke_opacity=0.5 * fk),
                  DashedLine(ax.c2p(0, p), pt, dash_length=0.06, stroke_color=WHITE, stroke_width=1.5, stroke_opacity=0.5 * fk),
                  Dot(pt, radius=0.26, color=GREEN).set_opacity(0.2 * fk), Dot(pt, radius=0.11, color=GREEN).set_opacity(fk))
            g.add(DecimalNumber(p, num_decimal_places=2, font_size=26, color=GREEN).move_to(ax.c2p(0, p) + LEFT * 0.42).set_opacity(fk),
                  DecimalNumber(q, num_decimal_places=1, font_size=26, color=GREEN).move_to(ax.c2p(q, 0) + DOWN * 0.25).set_opacity(fk))
            return g
        self.add(always_redraw(equil))

        def cap():
            tt = t.get_value()
            c0 = self.k(T_EQ + 0.3) * (1 - stage(tt, T_SH1 - 0.3, 0.5))
            c1 = self.k(T_SH1 - 0.2) * (1 - stage(tt, T_SH2 - 0.3, 0.5))
            c2 = self.k(T_SH2 - 0.2)
            return VGroup(T("the price settles where they cross", size=17, color=GREEN).move_to([0, 3.07, 0]).set_opacity(c0),
                          T("more buyers  →  price goes up", size=17, color=CYAN, key={"up": GREEN}).move_to([0, 3.07, 0]).set_opacity(c1),
                          T("more sellers  →  price comes down", size=17, color=PINK, key={"down": GREEN}).move_to([0, 3.07, 0]).set_opacity(c2))
        self.add(always_redraw(cap))

        def arrows():
            tt = t.get_value(); fk = self.kf(); g = VGroup()
            for st, sfn, fn, c in ((T_SH1, dD, demand, CYAN), (T_SH2, dS, supply, PINK)):
                w = stage(tt, st, 0.4) * (1 - stage(tt, st + 2.2, 0.6))
                if w < 1e-3: continue
                q = 2.2 if c == CYAN else 5.0
                a0 = ax.c2p(q, fn(q, 0)); g.add(Arrow(a0, a0 + RIGHT * 0.95, buff=0.05, stroke_width=4, color=c, max_tip_length_to_length_ratio=0.3).set_opacity(w * fk))
            return g
        self.add(always_redraw(arrows))

        eq = MathTex(r"\text{quantity wanted}", "=", r"\text{quantity made}", font_size=34, color=WHITE)
        eq[0].set_color(CYAN); eq[2].set_color(PINK)
        eq.move_to([0, -2.75, 0])
        self.reveal(eq, T_EQ + 1.2)
        self.reveal(T("at the equilibrium price", size=15, color=GREEN, opacity=0.85).move_to([0, -3.3, 0]), T_EQ + 1.6)
