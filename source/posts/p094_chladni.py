import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template import *

SIDE = 4.4
PC = np.array([0, 0.55, 0])
MODES = [(2, 5), (3, 7), (5, 8)]
T_SAND, T_M = 0.9, [2.2, 6.5, 10.8]
MODE_LEN = 4.3
D = 18.5
NG = 7000
SNAP_PER_S, IT_PER_SNAP = 24, 4
rng = np.random.default_rng(4)


def amp(p, n, m):
    x, y = p[:, 0], p[:, 1]
    return np.cos(n * PI * x) * np.cos(m * PI * y) - np.cos(m * PI * x) * np.cos(n * PI * y)


P0 = rng.random((NG, 2))
SNAPS = []           # list per mode of (S, NG, 2)
p = P0.copy()
for n, m in MODES:
    S = int(MODE_LEN * SNAP_PER_S) + 1; arr = np.zeros((S, NG, 2), np.float32)
    for s in range(S):
        arr[s] = p
        for _ in range(IT_PER_SNAP):
            a = np.abs(amp(p, n, m))
            p = np.clip(p + rng.normal(0, 1, p.shape) * (0.022 * a)[:, None], 0.002, 0.998)
    SNAPS.append(arr)
FREQ = [(n * n + m * m) / 29 for n, m in MODES]


def grains(t):
    if t < T_M[0]:
        return P0
    j = 0
    for k, st in enumerate(T_M):
        if t >= st: j = k
    s = min(int((t - T_M[j]) * SNAP_PER_S), len(SNAPS[j]) - 1)
    return SNAPS[j][s]


class P094Chladni(WonderLoop):
    SUBJECT = "Physics"
    TOPIC = "Chladni Patterns"
    DURATION = D
    HOOK = ("Sprinkle sand on a metal plate and play a note. The sand jumps off every spot that shakes and piles up "
            "on the lines that stay perfectly still. Higher notes draw more intricate patterns.")

    def build(self):
        t = self.t
        plate = Square(SIDE, stroke_color=WHITE, stroke_width=2.5).move_to(PC)

        def plate_f():
            tt = t.get_value(); fk = self.k(0.3)
            on = any(st <= tt < st + MODE_LEN for st in T_M)
            sh = 0.012 * np.sin(tt * 90) if on else 0
            return plate.copy().shift(RIGHT * sh).set_stroke(opacity=(0.55 + (0.35 if on else 0)) * fk)
        self.add(always_redraw(plate_f))

        col = rgba(AMBER)

        def sand():
            tt = t.get_value(); a = stage(tt, T_SAND, 0.9) * self.kf()
            P = grains(tt)
            pts = np.c_[PC[0] - SIDE / 2 + P[:, 0] * SIDE, PC[1] - SIDE / 2 + P[:, 1] * SIDE]
            c = np.tile(col, (len(pts), 1)); c[:, 3] = int(235 * a)
            return Group(raster(pts, c, (PC[0] - SIDE / 2, PC[0] + SIDE / 2), (PC[1] - SIDE / 2, PC[1] + SIDE / 2), px_per_unit=135, dot=2))
        self.add(redraw_group(sand))
        self.reveal(T("metal plate + sand", size=16, opacity=0.75).move_to([0, 3.07, 0]), 0.6)

        def ro():
            tt = t.get_value(); fk = self.k(T_M[0]); j = 0
            for k, st in enumerate(T_M):
                if tt >= st: j = k
            on = T_M[j] <= tt < T_M[j] + MODE_LEN
            return VGroup(T("note played:", size=16, opacity=0.7),
                          T(["low", "higher", "higher still"][j], size=18, color=[CYAN, GREEN, PINK][j], weight=MEDIUM),
                          T(f"(pitch ×{FREQ[j]:.0f})", size=15, opacity=0.6)).arrange(RIGHT, buff=0.15).move_to([0, -1.95, 0]).set_opacity(fk)
        self.add(always_redraw(ro))
        self.reveal(T("sand settles on the lines that don't move", size=16, color=AMBER).move_to([0, -2.5, 0]), T_M[0] + 2.5)

        eq = MathTex(r"\cos(n\pi x)\cos(m\pi y)", "-", r"\cos(m\pi x)\cos(n\pi y)", "=", "0", font_size=32, color=WHITE)
        eq[4].set_color(AMBER)
        eq.move_to([0, -3.15, 0])
        self.reveal(eq, T_M[1] + 1.0)
        self.reveal(T("higher note → more lines", size=14, opacity=0.6).move_to([0, -3.6, 0]), T_M[1] + 1.4)
