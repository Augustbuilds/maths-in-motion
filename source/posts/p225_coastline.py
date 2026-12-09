import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template2 import *

IC = np.array([-1.4, -0.4])
KM = 100.0                                 # km per screen unit


def _island():
    rng = np.random.default_rng(25)
    a = np.linspace(0, 2 * np.pi, 7)[:-1]
    P = np.c_[1.75 * np.cos(a) * (1 + 0.15 * rng.normal(size=6)), 1.55 * np.sin(a) * (1 + 0.15 * rng.normal(size=6))]
    amp = 0.55
    for _ in range(11):
        Q = []
        for i in range(len(P)):
            p, q = P[i], P[(i + 1) % len(P)]
            m = (p + q) / 2; d = q - p; n = np.array([-d[1], d[0]])
            Q += [p, m + n * rng.normal(0, amp)]
        P = np.array(Q); amp *= 0.68
    return IC + 1.15 * P


COAST = _island()
COAST_C = np.vstack([COAST, COAST[:1]])


def divider(r):
    pts = [COAST_C[0]]; i = 0; cur = COAST_C[0]
    n = len(COAST_C)
    while True:
        j = i + 1
        while j < n and np.linalg.norm(COAST_C[j] - cur) < r:
            j += 1
        if j >= n:
            pts.append(COAST_C[-1]); break
        a, b = COAST_C[j - 1], COAST_C[j]
        lo, hi = 0.0, 1.0
        for _ in range(30):
            mid = (lo + hi) / 2
            if np.linalg.norm(a + (b - a) * mid - cur) < r:
                lo = mid
            else:
                hi = mid
        cur = a + (b - a) * lo; pts.append(cur); i = j - 1
    P = np.array(pts)
    return P, float(np.sum(np.linalg.norm(np.diff(P, axis=0), axis=1)))


RULERS = [(0.8, 1.2), (5.5, 0.6), (8.3, 0.3), (11.3, 0.15), (14.0, 0.075), (16.7, 0.0375)]
MEAS = [(t0, r, *divider(r)) for t0, r in RULERS]
GX0, GX1, GY0, GY1 = 1.55, 3.85, -2.5, 0.9
LMIN, LMAX = min(m[3] for m in MEAS), max(m[3] for m in MEAS)


class P225Coastline(WonderLoop2):
    SUBJECT = "Maths"
    TOPIC = "Coastline Paradox"
    HOOK = ("How long is a coastline? Measure it with a 100 km ruler and you skip every bay. Use a shorter ruler and "
            "you follow more of the wiggles, so the answer grows. Shorter still, and it keeps growing, because there "
            "are wiggles inside the wiggles. A coastline has no true length; it depends on your ruler.")
    CAPS = [("how long is this coast? walk a ruler around it", WHITE, 0.3, 5.3),
            ("a shorter ruler catches more wiggles: it gets longer", AMBER, 5.4, 11.2),
            ("and longer, with no limit: the coastline paradox", GREEN, 11.3, 99)]
    FACTS = [("Britain's coast is quoted anywhere from 12,000 to 30,000 km", WHITE),
             ("Lewis Fry Richardson first noticed this in the 1950s", AMBER),
             ("shapes like this are called fractals", CYAN)]

    def build(self):
        t = self.t
        isl = VGroup(Polygon(*[[*p, 0] for p in COAST], stroke_color=CYAN, stroke_width=2).set_fill(CYAN, 0.14))
        ax = VGroup(Line([GX0, GY0, 0], [GX1, GY0, 0], stroke_color=WHITE, stroke_width=2), Line([GX0, GY0, 0], [GX0, GY1, 0], stroke_color=WHITE, stroke_width=2),
                    L("measured length", 14, GREEN).move_to([GX0 + 0.85, GY1 + 0.2, 0]), L("shorter ruler →", 14, WHITE).move_to([GX1 - 0.75, GY0 - 0.22, 0]))
        self.reveal(isl, 0.1)
        self.reveal(ax, 0.3)

        def scene():
            tt = t.get_value(); g = VGroup()
            cur = None
            for k, (t0, r, P, Lr) in enumerate(MEAS):
                if tt < t0:
                    break
                cur = k
            if cur is not None:
                t0, r, P, Lr = MEAS[cur]
                f = smooth01((tt - t0) / 1.8)
                n = max(2, int(len(P) * f))
                op = 1.0
                g.add(VMobject(stroke_color=AMBER, stroke_width=3.5 if r > 0.1 else 2.5, stroke_opacity=op).set_points_as_corners(np.c_[P[:n], np.zeros(n)]))
                if r > 0.07:
                    for p in P[:n]:
                        g.add(Dot([*p, 0], radius=0.05 if r > 0.2 else 0.03, color=AMBER))
                g.add(VGroup(L("ruler", 15, WHITE), L(f"{r * KM:g} km", 22, AMBER, BOLD)).arrange(RIGHT, buff=0.15).move_to([2.7, 2.15, 0]))
                g.add(VGroup(L("coast", 15, WHITE), L(f"{(Lr if f >= 1 else Lr * f) * KM:,.0f} km", 26, GREEN, BOLD)).arrange(RIGHT, buff=0.15).move_to([2.7, 1.6, 0]))
                # ruler bar
                g.add(Line([2.7 - r / 2 * 1.0, 1.95 - 0.0, 0], [2.7 + r / 2, 1.95, 0], stroke_color=AMBER, stroke_width=0).set_opacity(0))
            # chart of measured lengths
            pts = []
            for k, (t0, r, P, Lr) in enumerate(MEAS):
                if tt >= t0 + 1.8:
                    x = GX0 + 0.25 + (GX1 - GX0 - 0.45) * k / (len(MEAS) - 1)
                    y = GY0 + 0.2 + (GY1 - GY0 - 0.35) * (Lr - LMIN * 0.85) / (LMAX - LMIN * 0.85)
                    pts.append([x, y, 0])
                    g.add(Dot([x, y, 0], radius=0.07, color=GREEN))
            if len(pts) > 1:
                g.add(VMobject(stroke_color=GREEN, stroke_width=3).set_points_as_corners(pts))
            kq = stage(tt, 19.5, 0.6)
            if kq > 1e-3 and pts:
                g.add(fo(L("…and on", 15, GREEN, BOLD).move_to([pts[-1][0] - 0.15, pts[-1][1] - 0.4, 0]), kq))
            return g
        self.add(fast_redraw(scene))
