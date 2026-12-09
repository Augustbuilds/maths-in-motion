import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template import *

N = 110
XR, YR = (-3.9, 3.9), (-1.7, 3.0)
FPS = 30
D = 19.0
T_ALIGN, T_COH, T_SEP = 3.5, 6.5, 9.5
rng = np.random.default_rng(3)
W, H = XR[1] - XR[0], YR[1] - YR[0]


def simulate():
    n = int(D * FPS) + 2
    P = np.column_stack([rng.uniform(*XR, N), rng.uniform(*YR, N)]); ang = rng.uniform(0, TAU, N)
    V = np.column_stack([np.cos(ang), np.sin(ang)]) * 1.1
    outP = np.zeros((n, N, 2)); outV = np.zeros((n, N, 2))
    for k in range(n):
        tt = k / FPS
        wa = smooth01((tt - T_ALIGN) / 1.0); wc = smooth01((tt - T_COH) / 1.0); ws = smooth01((tt - T_SEP) / 1.0)
        dx = P[None, :, :] - P[:, None, :]
        dx[..., 0] = (dx[..., 0] + W / 2) % W - W / 2; dx[..., 1] = (dx[..., 1] + H / 2) % H - H / 2
        dist = np.linalg.norm(dx, axis=2) + np.eye(N) * 99
        nb = dist < 0.75
        cnt = nb.sum(1)[:, None] + 1e-9
        align = (nb[..., None] * V[None, :, :]).sum(1) / cnt - V
        coh = (nb[..., None] * dx).sum(1) / cnt
        close = dist < 0.25
        sep = -(close[..., None] * dx / (dist[..., None] ** 2)).sum(1)
        acc = wa * 1.6 * align + wc * 0.9 * coh + (0.2 + ws) * 0.035 * sep + rng.normal(0, 0.35 * (1 - 0.7 * wa), (N, 2))
        V = V + acc / FPS
        sp = np.linalg.norm(V, axis=1, keepdims=True); V = V / sp * np.clip(sp, 0.9, 1.4)
        P = P + V / FPS
        P[:, 0] = (P[:, 0] - XR[0]) % W + XR[0]; P[:, 1] = (P[:, 1] - YR[0]) % H + YR[0]
        outP[k] = P; outV[k] = V
    return outP, outV


SP, SV = simulate()


class P070Flocking(WonderLoop):
    SUBJECT = "Nature"
    TOPIC = "Flocking"
    DURATION = D
    HOOK = ("No bird is in charge. Each one follows three tiny rules: match your neighbours' direction, stay close, "
            "don't collide. From that, a flock moves like one living thing.")

    def build(self):
        t = self.t

        def birds():
            tt = t.get_value(); fk = self.k(0.3, 1.0); k = min(int(tt * FPS), len(SP) - 1)
            g = VGroup()
            for i in range(N):
                p = SP[k, i]; v = SV[k, i]; a = np.arctan2(v[1], v[0])
                tri = Polygon([0.13, 0, 0], [-0.08, 0.05, 0], [-0.08, -0.05, 0], stroke_width=0, fill_color=AMBER if i == 0 else CYAN, fill_opacity=fk)
                g.add(tri.rotate(a, about_point=ORIGIN).shift([p[0], p[1], 0]))
            p = SP[k, 0]
            g.add(Circle(radius=0.75, stroke_color=AMBER, stroke_width=1.5, stroke_opacity=0.5 * self.k(2.0)).move_to([p[0], p[1], 0]))
            return g
        self.add(always_redraw(birds))
        self.reveal(VGroup(T("one bird only sees its neighbours", size=15, color=AMBER)).move_to([0, 3.3, 0]), 2.0)

        rules = [("1 · align", "steer the same way as neighbours", T_ALIGN), ("2 · cohere", "move toward the group", T_COH), ("3 · separate", "don't crash into anyone", T_SEP)]
        cols = [CYAN, GREEN, PINK]
        box = VGroup()
        for (a, b, st), c in zip(rules, cols):
            box.add(VGroup(T(a, size=17, color=c, weight=BOLD), T(b, size=13, opacity=0.7)).arrange(DOWN, buff=0.05))
        box.arrange(RIGHT, buff=0.55).move_to([0, -2.3, 0])
        for (a, b, st), m in zip(rules, box): self.reveal(m, st)
        self.reveal(T("no leader · no plan · just 3 rules", size=17, color=GREEN, weight=MEDIUM).move_to([0, -3.2, 0]), T_SEP + 2.5)
