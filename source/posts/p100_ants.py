import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template import *

NEST = np.array([-3.0, 0.55]); FOOD = np.array([3.0, 0.55])
u = np.linspace(0, 1, 400)[:, None]
SHORT = (1 - u) ** 2 * NEST + 2 * (1 - u) * u * np.array([0, 1.75]) + u ** 2 * FOOD
LONG = (1 - u) ** 3 * NEST + 3 * (1 - u) ** 2 * u * np.array([-3.9, -2.3]) + 3 * (1 - u) * u ** 2 * np.array([3.9, -2.3]) + u ** 3 * FOOD
PATHS = [SHORT, LONG]
LENS = [np.sum(np.linalg.norm(np.diff(P, axis=0), axis=1)) for P in PATHS]
V = 2.1; K = 3.0; EVAP = 0.02
T_START, FPS = 3.0, 30
D = 19.0
NANTS = 70


def simulate(seed):
    rng = np.random.default_rng(seed)
    nst = int((D - T_START) * FPS) + 2
    tau = np.zeros(2); ants = []           # [branch, direction(+1 to food), progress, active, carrying]
    POS = np.zeros((nst, NANTS, 3)); TAU = np.zeros((nst, 2)); SHARE = np.zeros(nst)
    def choose():
        a, b = (K + tau[0]) ** 2, (K + tau[1]) ** 2
        return 0 if rng.random() < a / (a + b) else 1
    for n in range(nst):
        if len(ants) < NANTS and n % 6 == 0:
            ants.append([choose(), 1, 0.0, 1, 0])
        for a in ants:
            a[2] += V / FPS / LENS[a[0]]
            if a[2] >= 1:
                tau[a[0]] += 1.0
                a[1] = -a[1]; a[4] = 1 if a[1] == -1 else 0
                a[0] = choose(); a[2] = 0.0
        tau *= (1 - EVAP / FPS)
        for i in range(NANTS):
            if i < len(ants):
                b, d, p, _, c = ants[i]
                POS[n, i] = (b, p if d == 1 else 1 - p, c)
            else:
                POS[n, i] = (-1, 0, 0)
        TAU[n] = tau
        on = [a[0] for a in ants]
        SHARE[n] = np.mean(np.array(on) == 0) if on else 0.5
    return POS, TAU, SHARE


POS, TAU, SHARE = simulate(11)
TMAX = TAU.max()


def step(t): return int(np.clip((t - T_START) * FPS, 0, len(POS) - 1))


def pt(b, p):
    P = PATHS[int(b)]; i = min(int(p * (len(P) - 1)), len(P) - 1)
    return np.array([P[i][0], P[i][1], 0])


class P100Ants(WonderLoop):
    SUBJECT = "Nature"
    TOPIC = "Ant Colony Trails"
    DURATION = D
    HOOK = ("No ant knows the shortest route, and none is in charge. Each one just leaves a scent trail and prefers "
            "stronger scent. Ants on the short path get back sooner, so its scent builds faster, and soon the whole colony uses it.")

    def build(self):
        t = self.t
        for k, P in enumerate(PATHS):
            self.draw(VMobject(stroke_color=WHITE, stroke_width=2, stroke_opacity=0.3).set_points_smoothly([[x, y, 0] for x, y in P[::8]] + [[*P[-1], 0]]), 0.6 + 0.4 * k, 0.9)

        def scent():
            tt = t.get_value(); fk = self.kf(); g = VGroup(); n = step(tt)
            for k, P in enumerate(PATHS):
                a = TAU[n, k] / TMAX
                if a < 0.01: continue
                ln = VMobject(stroke_color=GREEN, stroke_width=3 + 9 * a).set_points_smoothly([[x, y, 0] for x, y in P[::8]] + [[*P[-1], 0]])
                g.add(ln.set_stroke(opacity=(0.12 + 0.5 * a) * fk))
            return g
        self.add(always_redraw(scent))

        def ants():
            tt = t.get_value(); fk = self.kf(); g = VGroup()
            if tt < T_START: return g
            for b, p, c in POS[step(tt)]:
                if b < 0: continue
                g.add(Dot(pt(b, p), radius=0.045, color=AMBER if c else WHITE).set_opacity(0.95 * fk))
            return g
        self.add(always_redraw(ants))

        self.reveal(VGroup(Circle(0.32, stroke_color=WHITE, stroke_width=3).set_fill(BLACK, 1), T("nest", size=13)).move_to([*NEST, 0]), 0.3)
        self.reveal(VGroup(Circle(0.32, stroke_color=AMBER, stroke_width=3).set_fill(AMBER, 0.3), T("food", size=13, color=AMBER)).move_to([*FOOD, 0]), 0.4)
        self.reveal(T("short path", size=14, opacity=0.7).move_to([0, 1.5, 0]), 1.3)
        self.reveal(T("long path", size=14, opacity=0.7).move_to([0, -1.2, 0]), 1.5)
        self.reveal(T("no leader, no map, just scent", size=17, opacity=0.75).move_to([0, 3.07, 0]), 0.8)

        lg = VGroup(VGroup(Dot(radius=0.06, color=WHITE), T("searching", size=14, opacity=0.85)).arrange(RIGHT, buff=0.1),
                    VGroup(Dot(radius=0.06, color=AMBER), T("carrying food", size=14, opacity=0.85)).arrange(RIGHT, buff=0.1),
                    VGroup(Line(ORIGIN, RIGHT * 0.3, stroke_color=GREEN, stroke_width=6), T("scent trail", size=14, opacity=0.85)).arrange(RIGHT, buff=0.1)
                    ).arrange(RIGHT, buff=0.45).move_to([0, -2.25, 0])
        self.reveal(lg, T_START + 1.0)

        def ro():
            tt = t.get_value(); fk = self.k(T_START + 2.0); sh = SHARE[step(tt)]
            return VGroup(T("ants choosing the short path", size=15, opacity=0.7),
                          Integer(int(round(sh * 100)), font_size=34, color=GREEN), T("%", size=16, color=GREEN)
                          ).arrange(RIGHT, buff=0.12).move_to([0, -2.8, 0]).set_opacity(fk)
        self.add(always_redraw(ro))
        eq = MathTex(r"P_{\text{short}}", "=", r"\frac{(k+\tau_s)^2}{(k+\tau_s)^2+(k+\tau_l)^2}", font_size=30, color=WHITE)
        eq[0].set_color(GREEN)
        eq.move_to([-0.9, -3.45, 0])
        self.reveal(eq, T_START + 5.0)
        self.reveal(T("τ = scent on each path", size=13, opacity=0.6).move_to([2.6, -3.45, 0]), T_START + 5.4)
