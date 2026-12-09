import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template import *

LAYERS = [4, 6, 6, 2]
XS = [-3.1, -1.3, 0.5, 2.2]
YC = 0.7
rng = np.random.default_rng(5)
W = [rng.normal(0, 1, (LAYERS[i], LAYERS[i + 1])) for i in range(3)]
INPUT = np.array([0.9, 0.2, 0.7, 0.4])
T_PASS = [5.0, 10.5]
HOP = 1.1
D = 19.0


def acts(x):
    out = [x]
    for w in W:
        x = 1 / (1 + np.exp(-(x @ w) * 1.2)); out.append(x)
    return out


ACTS = acts(INPUT)
ACTS2 = acts(np.array([0.1, 0.8, 0.3, 0.9]))


def node(l, i):
    n = LAYERS[l]; return np.array([XS[l], YC + (i - (n - 1) / 2) * 0.62, 0])


class P045NeuralNetwork(WonderLoop):
    SUBJECT = "AI"
    TOPIC = "Neural Network"
    DURATION = D
    HOOK = ("Every AI you use is built from this simple idea: numbers flow through layers of tiny units, "
            "each weighing its inputs and passing a signal on. Stack enough of them and they learn.")

    def build(self):
        t = self.t
        edges = VGroup()
        for l in range(3):
            for i in range(LAYERS[l]):
                for j in range(LAYERS[l + 1]):
                    w = W[l][i, j]
                    edges.add(Line(node(l, i), node(l + 1, j), stroke_color=CYAN if w > 0 else PINK,
                                   stroke_width=0.8 + 1.6 * min(abs(w), 1.5), stroke_opacity=0.35))
        self.draw(edges, 2.2, 1.6)

        def nodes():
            tt = t.get_value(); fk = self.kf(); g = VGroup()
            for l in range(4):
                for i in range(LAYERS[l]):
                    a = stage(tt, 0.3 + 0.35 * l + 0.05 * i, 0.4) * fk
                    if a < 1e-3: continue
                    lit = 0
                    for k, (tp, AC) in enumerate(zip(T_PASS, (ACTS, ACTS2))):
                        on = stage(tt, tp + l * HOP, 0.3) * (1 - stage(tt, (T_PASS[k + 1] - 0.4) if k == 0 else D, 0.4))
                        lit = max(lit, on * AC[l][i])
                    p = node(l, i)
                    g.add(Circle(radius=0.19, stroke_color=WHITE, stroke_width=2, stroke_opacity=0.8 * a, fill_color=GREEN, fill_opacity=lit * a),
                          Dot(p, radius=0.34, color=GREEN).set_opacity(0.18 * lit * a))
                    g[-2].move_to(p)
            return g
        self.add(always_redraw(nodes))

        def pulses():
            tt = t.get_value(); fk = self.kf(); g = VGroup()
            for tp, AC in zip(T_PASS, (ACTS, ACTS2)):
                for l in range(3):
                    s = (tt - tp - l * HOP) / HOP
                    if not (0 < s < 1): continue
                    for i in range(LAYERS[l]):
                        for j in range(LAYERS[l + 1]):
                            w = W[l][i, j]; strength = AC[l][i] * min(abs(w), 1.5) / 1.5
                            p = node(l, i) + (node(l + 1, j) - node(l, i)) * smooth01(s)
                            g.add(Dot(p, radius=0.05, color=CYAN if w > 0 else PINK).set_opacity(strength * fk))
            return g
        self.add(always_redraw(pulses))

        labels = [("input", 0), ("hidden layers", 1.5), ("output", 3)]
        for s, l in labels:
            x = XS[int(l)] if l != 1.5 else (XS[1] + XS[2]) / 2
            self.reveal(T(s, size=15, opacity=0.6).move_to([x, YC + 2.15, 0]), 0.6 + 0.35 * min(l, 3))

        def outs():
            tt = t.get_value(); g = VGroup()
            for k, (tp, AC) in enumerate(zip(T_PASS, (ACTS, ACTS2))):
                o = stage(tt, tp + 3 * HOP, 0.3) * (1 - stage(tt, (T_PASS[1] - 0.4) if k == 0 else D, 0.4)) * self.kf()
                if o < 1e-3: continue
                p = AC[3] / AC[3].sum()
                for i, nm in enumerate(("cat", "dog")):
                    g.add(T(f"{nm}  {p[i] * 100:.0f}%", size=17, color=GREEN if p[i] > 0.5 else WHITE, weight=MEDIUM)
                          .move_to(node(3, i) + RIGHT * 0.85).set_opacity(o))
            return g
        self.add(always_redraw(outs))

        self.reveal(legend((CYAN, "positive weight"), (PINK, "negative weight"), (GREEN, "neuron firing"), size=15).move_to([0, -1.55, 0]), 3.6)
        eq = MathTex(r"y", "=", r"\sigma", r"\Big(\sum_i w_i x_i + b\Big)", font_size=40, color=WHITE)
        eq[0].set_color(GREEN)
        eq.move_to([0, -2.55, 0])
        self.reveal(eq, 7.0)
        self.reveal(T("each neuron: weigh the inputs, add them up, squash, pass it on", size=15, opacity=0.6).move_to([0, -3.4, 0]), 7.5)
