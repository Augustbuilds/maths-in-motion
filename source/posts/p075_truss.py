import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template import *

NB = 7; SPAN = 6.4; YB0, HT = -0.1, 1.25
BOT = [np.array([-SPAN / 2 + i * SPAN / (NB - 1), YB0]) for i in range(NB)]
TOP = [np.array([(BOT[i][0] + BOT[i + 1][0]) / 2, YB0 + HT]) for i in range(NB - 1)]
NODES = BOT + TOP
MEM = [(i, i + 1) for i in range(NB - 1)] + [(NB + i, NB + i + 1) for i in range(NB - 2)] + \
      [(i, NB + i) for i in range(NB - 1)] + [(i + 1, NB + i) for i in range(NB - 1)]
T_TRUCK, TRUCK = 4.5, 10.0
LOAD = 10.0
D = 19.0


def solve(xload):
    n = len(NODES); m = len(MEM)
    A = np.zeros((2 * n, m + 3)); b = np.zeros(2 * n)
    for k, (i, j) in enumerate(MEM):
        d = NODES[j] - NODES[i]; u = d / np.linalg.norm(d)
        A[2 * i:2 * i + 2, k] += u; A[2 * j:2 * j + 2, k] -= u      # tension positive
    A[0, m] = 1; A[1, m + 1] = 1; A[2 * (NB - 1) + 1, m + 2] = 1    # pin left, roller right
    x = np.clip(xload, BOT[0][0], BOT[-1][0])
    s = (x - BOT[0][0]) / (SPAN / (NB - 1)); i = min(int(s), NB - 2); f = s - i
    b[2 * i + 1] += LOAD * (1 - f); b[2 * (i + 1) + 1] += LOAD * f
    sol = np.linalg.lstsq(A, b, rcond=None)[0]
    return sol[:m]


def truck_x(t):
    return -SPAN / 2 - 0.2 + (SPAN + 0.4) * smooth01((t - T_TRUCK) / TRUCK)


class P075Truss(WonderLoop):
    SUBJECT = "Engineering"
    TOPIC = "How Bridges Hold Up"
    DURATION = D
    HOOK = ("Why are bridges built from triangles? A triangle can't change shape without a beam stretching or "
            "squashing. Watch the forces flow through every beam as a truck drives across.")

    def build(self):
        t = self.t
        for p in (BOT[0], BOT[-1]):
            self.reveal(Triangle(stroke_width=0, fill_color=WHITE, fill_opacity=0.6).scale(0.18).move_to([p[0], p[1] - 0.22, 0]), 0.3)
        self.reveal(Line([-3.9, YB0 - 0.4, 0], [3.9, YB0 - 0.4, 0], stroke_color=WHITE, stroke_width=1.5, stroke_opacity=0.3), 0.3)

        def members():
            tt = t.get_value(); fk = self.kf(); g = VGroup()
            loaded = stage(tt, T_TRUCK - 0.5, 0.8)
            F = solve(truck_x(tt)) if tt > T_TRUCK - 1 else np.zeros(len(MEM))
            for k, (i, j) in enumerate(MEM):
                a = stage(tt, 0.6 + 0.1 * k, 0.4)
                if a < 1e-3: continue
                f = F[k] * loaded; mag = min(abs(f) / 14, 1)
                col = interpolate_color(ManimColor(WHITE), ManimColor(CYAN if f > 0 else PINK), mag)
                p, q = NODES[i], NODES[j]
                ln = Line([p[0], p[1], 0], [q[0], q[1], 0], stroke_color=col, stroke_width=3 + 6 * mag)
                g.add(ln.copy().set_stroke(col, 8 + 14 * mag, opacity=0.14 * mag * fk * a), ln.set_stroke(opacity=fk * a))
            for p in NODES:
                g.add(Dot([p[0], p[1], 0], radius=0.06, color=WHITE).set_opacity(fk * stage(tt, 0.6, 1.0)))
            return g
        self.add(always_redraw(members))

        def truck():
            tt = t.get_value(); fk = self.k(T_TRUCK - 0.8); x = truck_x(tt)
            body = RoundedRectangle(corner_radius=0.05, width=0.75, height=0.36, stroke_width=0, fill_color=AMBER, fill_opacity=0.95).move_to([x, YB0 + 0.28, 0])
            wh = VGroup(Dot([x - 0.22, YB0 + 0.07, 0], radius=0.07, color=WHITE), Dot([x + 0.22, YB0 + 0.07, 0], radius=0.07, color=WHITE))
            arrow = Arrow([x, YB0 + 1.0 + HT, 0], [x, YB0 + 0.55, 0], buff=0, stroke_width=3, color=AMBER, max_tip_length_to_length_ratio=0.2)
            return VGroup(body, wh, arrow).set_opacity(fk)
        self.add(always_redraw(truck))
        self.reveal(T("weight", size=14, color=AMBER).move_to([-3.2, YB0 + 1.9, 0]), T_TRUCK)
        self.reveal(legend((CYAN, "stretched (tension)"), (PINK, "squeezed (compression)"), size=15).move_to([0, -1.35, 0]), T_TRUCK + 0.5)
        self.reveal(T("thicker glow = bigger force", size=15, opacity=0.6).move_to([0, -1.95, 0]), T_TRUCK + 1.0)
        self.reveal(T("triangles can't bend without a beam changing length", size=17, color=GREEN).move_to([0, -2.75, 0]), T_TRUCK + 3.0)
        self.reveal(T("so the load spreads through every beam to the ground", size=15, opacity=0.65).move_to([0, -3.3, 0]), T_TRUCK + 3.5)
        self.reveal(T("a Warren truss bridge", size=16, opacity=0.7).move_to([0, 2.9, 0]), 1.5)
