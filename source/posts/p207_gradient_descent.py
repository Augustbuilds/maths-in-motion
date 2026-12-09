import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template2 import *
from skimage.measure import find_contours

C0 = np.array([-1.15, -0.15]); SC = 0.78
XR, YR = (-3.0, 3.0), (-2.6, 2.6)
HES = np.array([[0.7, 0.5], [0.5, 3.2]])


def f(p):
    return 0.5 * p @ HES @ p


def grad(p):
    return HES @ p


def scr(p):
    return C0 + SC * np.asarray(p)


START = np.array([-2.7, 1.55])
WALKERS = [(0.06, AMBER, 0.8, "tiny steps"), (0.605, PINK, 5.4, "too big"), (0.3, GREEN, 11.2, "just right")]
STEP_DT = 0.33
NSTEP = 40
PATHS = []
for lr, *_ in WALKERS:
    p = START.copy(); ps = [p.copy()]
    for _ in range(NSTEP):
        p = p - lr * grad(p); ps.append(p.copy())
    PATHS.append(np.array(ps))
F0 = f(START)
gx = np.linspace(*XR, 160); gy = np.linspace(*YR, 140)
GXX, GYY = np.meshgrid(gx, gy)
FF = 0.5 * (HES[0, 0] * GXX ** 2 + 2 * HES[0, 1] * GXX * GYY + HES[1, 1] * GYY ** 2)
LEVELS = [0.15, 0.5, 1.1, 2.0, 3.2, 4.8, 6.8, 9.2]
CONTOURS = []
for lv in LEVELS:
    for c in find_contours(FF, lv):
        pts = np.c_[np.interp(c[:, 1], np.arange(len(gx)), gx), np.interp(c[:, 0], np.arange(len(gy)), gy)]
        CONTOURS.append((lv, pts))
PX0, PX1, PY0, PY1 = 2.05, 3.85, -1.3, 1.5


def nsteps(t, t0):
    return int(np.clip((t - t0) / STEP_DT, 0, NSTEP))


class P207GradientDescent(WonderLoop2):
    SUBJECT = "AI"
    TOPIC = "Gradient Descent"
    HOOK = ("How does an AI learn? It measures how wrong it is, then nudges its settings to be a little less wrong. "
            "Picture the error as a landscape: at every step, feel which way is downhill and take a step that way. "
            "Steps too small take forever; too big and you bounce across the valley. Get it right and you roll to the "
            "bottom.")
    CAPS = [("feel the slope, take a step downhill", WHITE, 0.3, 5.1),
            ("too big a step and it bounces across the valley", PINK, 5.2, 10.9),
            ("the right step size rolls to the bottom: learning", GREEN, 11.0, 99)]
    FACTS = [("real networks do this with billions of settings at once", WHITE),
             ("the step size is called the learning rate", AMBER),
             ("the slope is found by backpropagation", CYAN)]

    def build(self):
        t = self.t
        cont = VGroup()
        for lv, pts in CONTOURS:
            sp = np.array([scr(p) for p in pts])
            k = LEVELS.index(lv) / (len(LEVELS) - 1)
            cont.add(VMobject(stroke_color=interpolate_color(ManimColor(CYAN), ManimColor(WHITE), k), stroke_width=2,
                              stroke_opacity=0.65 - 0.35 * k).set_points_as_corners(np.c_[sp, np.zeros(len(sp))]))
        cont.add(VGroup(Line([-0.1, -0.1, 0], [0.1, 0.1, 0], stroke_width=3, color=WHITE), Line([-0.1, 0.1, 0], [0.1, -0.1, 0], stroke_width=3, color=WHITE)).move_to([*scr([0, 0]), 0]))
        self.reveal(cont, 0.1)
        self.reveal(VGroup(L("lowest error", 15, WHITE).move_to([*(scr([0, 0]) + np.array([0, -0.35])), 0])), 0.3)
        ax = VGroup(Line([PX0, PY0, 0], [PX1, PY0, 0], stroke_color=WHITE, stroke_width=2),
                    Line([PX0, PY0, 0], [PX0, PY1, 0], stroke_color=WHITE, stroke_width=2),
                    L("error", 15, WHITE).move_to([PX0 + 0.3, PY1 + 0.2, 0]), L("steps", 15, WHITE).move_to([PX1 - 0.3, PY0 - 0.22, 0]))
        self.reveal(ax, 0.3)

        def scene():
            tt = t.get_value(); g = VGroup()
            active = max([i for i, w in enumerate(WALKERS) if tt >= w[2] - 0.3] + [0])
            for i, (lr, col, t0, name) in enumerate(WALKERS):
                k = stage(tt, t0 - 0.3, 0.4)
                if k < 1e-3:
                    continue
                n = nsteps(tt, t0)
                frac = smooth01(((tt - t0) % STEP_DT) / (STEP_DT * 0.6)) if 0 < n < NSTEP and tt >= t0 else 1.0
                P = PATHS[i]
                pts = [scr(p) for p in P[:n + 1]]
                if n < NSTEP and tt >= t0:
                    cur = scr(P[n] + (P[n + 1] - P[n]) * frac) if frac < 1 else scr(P[n])
                else:
                    cur = scr(P[n])
                trail = pts + [cur]
                if len(trail) > 1:
                    g.add(VMobject(stroke_color=col, stroke_width=3.5, stroke_opacity=k * (0.55 if i != active else 1)).set_points_as_corners(np.c_[np.array(trail), np.zeros(len(trail))]))
                for q in pts:
                    g.add(Dot([*q, 0], radius=0.045, color=col).set_opacity(0.8 * k))
                g.add(Dot([*cur, 0], radius=0.13, color=col).set_opacity(k))
                g.add(fo(L(name, 16, col, BOLD).move_to([*(scr(START) + np.array([0.45, 0.42])), 0]).shift(UP * 0.0 + RIGHT * (0.0)), k * (1.0 if i == active else 0.0)))
                # downhill arrow for the active walker
                if i == active and n < NSTEP:
                    p = P[n]; d = -grad(p); L_ = np.linalg.norm(d)
                    if L_ > 0.05:
                        e = scr(p) + d / L_ * min(0.8, 0.25 + 0.15 * L_)
                        g.add(Arrow([*scr(p), 0], [*e, 0], buff=0, stroke_width=4, color=WHITE, max_tip_length_to_length_ratio=0.3).set_opacity(0.85 * k))
                # loss curve
                ys = [f(p) / F0 for p in P[:n + 1]]
                cp = [[PX0 + (PX1 - PX0) * j / NSTEP, PY0 + (PY1 - PY0) * min(y, 1.05), 0] for j, y in enumerate(ys)]
                if len(cp) > 1:
                    g.add(VMobject(stroke_color=col, stroke_width=4, stroke_opacity=k).set_points_as_corners(cp))
                g.add(fo(L(name, 15, col, BOLD).move_to([PX1 - 0.45, PY0 - 0.6 - 0.35 * i, 0]), k))
            return g
        self.add(fast_redraw(scene))
