import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template2 import *

SC = np.array([-1.5, -0.55]); SR = 2.0
NP = 420
_i = np.arange(NP) + 0.5
_phi = np.arccos(1 - 2 * _i / NP); _th = np.pi * (1 + 5 ** 0.5) * _i
PTS = np.c_[np.cos(_th) * np.sin(_phi), np.sin(_th) * np.sin(_phi), np.cos(_phi)]
rng = np.random.default_rng(22)
RAND = rng.normal(0, 1, (NP, 3)); RAND -= (RAND * PTS).sum(1, keepdims=True) * PTS
RAND /= np.linalg.norm(RAND, axis=1, keepdims=True)


def rot(t):
    a = 0.12 * t; tilt = np.radians(25)
    Rz = np.array([[np.cos(a), -np.sin(a), 0], [np.sin(a), np.cos(a), 0], [0, 0, 1]])
    Rx = np.array([[1, 0, 0], [0, np.cos(tilt), -np.sin(tilt)], [0, np.sin(tilt), np.cos(tilt)]])
    return Rx @ Rz


def _facing(t, d):
    d = np.array(d, float); d /= np.linalg.norm(d)
    return rot(t).T @ d


P1 = _facing(8.0, [0.25, -0.8, 0.45])      # cowlick axis faces the viewer mid-video
P2 = _facing(20.0, [-0.2, -0.85, 0.3])     # calm spot faces the viewer near the end


def f1(p):                                 # combed in circles round an axis: swirl at both ends
    return np.cross(P1, p)


def f2(p):                                 # a wind pattern: flow from one point to the other, with a twist
    g = np.tile(P2, (len(p), 1))
    return (g - (g * p).sum(1, keepdims=True) * p) + 0.6 * np.cross(P2, p)


def _zeros2_unused():
    th, ph = np.meshgrid(np.linspace(0, 2 * np.pi, 400), np.linspace(0.01, np.pi - 0.01, 200))
    P = np.c_[(np.cos(th) * np.sin(ph)).ravel(), (np.sin(th) * np.sin(ph)).ravel(), np.cos(ph).ravel()]
    m = np.linalg.norm(f2(P), axis=1)
    out = []
    for i in np.argsort(m):
        if all(np.linalg.norm(P[i] - q) > 0.5 for q in out):
            out.append(P[i])
        if len(out) == 2:
            break
    return np.array(out)


Z1 = np.array([P1, -P1]); Z2 = np.array([P2, -P2])


def view(P, R):
    """body -> view coords: screen x = X, screen y = Z, depth toward viewer = -Y."""
    Q = P @ R.T
    return np.c_[Q[:, 0], Q[:, 2]], -Q[:, 1]


TC = np.array([2.6, -0.2]); TR1, TR2 = 0.95, 0.36; TILT = np.radians(62)


class P222HairyBall(WonderLoop2):
    SUBJECT = "Maths"
    TOPIC = "Hairy Ball Theorem"
    HOOK = ("Try to comb a hairy ball so every hair lies flat. You can't: there will always be at least one cowlick, a "
            "point where the hair stands up or swirls. It's a real theorem, and it means that at any moment, somewhere "
            "on Earth, the horizontal wind must be exactly zero. A hairy donut, though, combs flat.")
    CAPS = [("try to comb a hairy ball completely flat", WHITE, 0.3, 5.0),
            ("you can't: there's always a cowlick somewhere", PINK, 5.1, 11.0),
            ("so somewhere on Earth, the wind is always still", CYAN, 11.1, 99)]
    FACTS = [("first proved by Henri Poincaré in 1885", WHITE),
             ("a donut-shaped planet could have wind everywhere", GREEN),
             ("it holds for every smooth wind pattern on a sphere", AMBER)]

    def build(self):
        t = self.t
        self.reveal(VGroup(Circle(SR, stroke_color=CYAN, stroke_width=3).set_fill(CYAN, 0.08).move_to([*SC, 0])), 0.1)

        def scene():
            tt = t.get_value(); g = VGroup(); a = stage(tt, 0.2, 0.5)
            R = rot(tt)
            comb = smooth01((tt - 0.8) / 3.0)
            wind = smooth01((tt - 11.1) / 1.5)
            F = f1(PTS) * (1 - wind) + f2(PTS) * wind
            mag = np.linalg.norm(F, axis=1, keepdims=True)
            Fn = F / np.maximum(mag, 1e-6)
            D = RAND * (1 - comb) + Fn * comb
            D /= np.maximum(np.linalg.norm(D, axis=1, keepdims=True), 1e-6)
            L_ = 0.22 * np.clip(mag[:, 0] * 1.6, 0.15, 1.0) ** (comb)
            xy, dep = view(PTS, R)
            tip, _ = view(PTS + D * L_[:, None] / SR * 0.9, R)
            col_w = interpolate_color(ManimColor(WHITE), ManimColor(CYAN), wind)
            for i in range(NP):
                if dep[i] < 0.05:
                    continue
                p0 = SC + SR * xy[i]; p1 = SC + SR * tip[i]
                op = a * (0.35 + 0.65 * dep[i])
                c = PINK if (comb > 0.5 and mag[i, 0] < 0.25) else col_w
                g.add(Line([*p0, 0], [*p1, 0], stroke_color=c, stroke_width=2.6, stroke_opacity=op))
            # cowlicks / calm spots
            kz = stage(tt, 5.6, 0.5)
            for Z, k, lab, col in ((Z1, kz * (1 - wind), "cowlick", PINK), (Z2, stage(tt, 12.8, 0.5), "calm", CYAN)):
                if k < 1e-3:
                    continue
                zxy, zd = view(Z, R)
                for j in range(len(Z)):
                    if zd[j] < 0.05:
                        continue
                    p = SC + SR * zxy[j]
                    pulse = 0.2 + 0.05 * np.sin(5 * tt)
                    g.add(Circle(pulse, stroke_color=col, stroke_width=4).move_to([*p, 0]).set_stroke(opacity=k))
                    g.add(fo(L(lab, 16, col, BOLD).move_to([p[0], p[1] + 0.42, 0]), k))
            # the donut that CAN be combed
            kd = stage(tt, 7.6, 0.6)
            if kd > 1e-3:
                for u in np.linspace(0, 2 * np.pi, 34, endpoint=False):
                    for v in np.linspace(0, 2 * np.pi, 9, endpoint=False):
                        P = np.array([(TR1 + TR2 * np.cos(v)) * np.cos(u), (TR1 + TR2 * np.cos(v)) * np.sin(u), TR2 * np.sin(v)])
                        dP = np.array([-np.sin(u), np.cos(u), 0.0])
                        def pr(q):
                            y = q[1] * np.cos(TILT) - q[2] * np.sin(TILT); z = q[1] * np.sin(TILT) + q[2] * np.cos(TILT)
                            return np.array([q[0], y]), z
                        p0, d0 = pr(P); p1, _ = pr(P + dP * 0.2)
                        front = np.dot(np.array([np.cos(v) * np.cos(u), np.cos(v) * np.sin(u), np.sin(v)]) @ np.array([[1, 0, 0], [0, np.cos(TILT), -np.sin(TILT)], [0, np.sin(TILT), np.cos(TILT)]]).T, [0, 0, 1])
                        op = kd * (0.25 + 0.75 * max(front, 0))
                        g.add(Line([*(TC + p0), 0], [*(TC + p1), 0], stroke_color=GREEN, stroke_width=2.4, stroke_opacity=op))
                g.add(fo(VGroup(L("a donut", 16, GREEN, BOLD), L("can be combed flat", 15, GREEN)).arrange(DOWN, buff=0.06).move_to([TC[0], TC[1] - 1.05, 0]), kd))
            g.add(fo(L("no gaps, no swirl", 14, WHITE).move_to([TC[0], TC[1] + 0.85, 0]), kd))
            return g
        self.add(fast_redraw(scene))
