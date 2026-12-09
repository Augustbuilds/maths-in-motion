import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template2 import *

AY = 0.7                                  # coil / magnet axis
CX0, CX1, CR = -0.3, 2.3, 0.62            # coil from x0 to x1, radius
LOOPS = np.linspace(CX0 + 0.12, CX1 - 0.12, 9)
MX, MY, MR = 1.0, -1.75, 0.72             # meter pivot, radius
REST, TRAVEL = -2.45, 2.65
S0, S1, F0 = 3.2, 9.4, 9.6                # slow strokes, fast strokes
PS, PF = 3.1, 1.3


def xm(t):
    if t < S0:
        return REST
    if t < S1:
        return REST + TRAVEL * (1 - np.cos(2 * np.pi * (t - S0) / PS)) / 2
    if t < F0:
        return REST
    return REST + TRAVEL * (1 - np.cos(2 * np.pi * (t - F0) / PF)) / 2


def vm(t):
    return (xm(t + 0.01) - xm(t - 0.01)) / 0.02


WL = np.array([[CX0 + 0.05, AY - CR], [CX0 + 0.05, MY], [MX - 0.85, MY]])
WR = np.array([[CX1 - 0.05, AY - CR], [CX1 - 0.05, MY], [MX + 0.85, MY]])


def along(path, s):
    seg = np.diff(path, axis=0); ln = np.hypot(*seg.T); cum = np.r_[0, np.cumsum(ln)]
    d = (s % 1.0) * cum[-1]; i = min(np.searchsorted(cum, d, 'right') - 1, len(seg) - 1)
    return path[i] + seg[i] * (d - cum[i]) / ln[i]


def half_loop(x, front, a):
    th = np.linspace(-np.pi / 2, np.pi / 2, 20) if front else np.linspace(np.pi / 2, 3 * np.pi / 2, 20)
    pts = [[x + 0.13 * np.cos(q), AY + CR * np.sin(q), 0] for q in th]
    return VMobject(stroke_color=AMBER, stroke_width=5 if front else 3, stroke_opacity=(1.0 if front else 0.45) * a).set_points_smoothly(pts)


class P136Induction(WonderLoop2):
    SUBJECT = "Physics"
    TOPIC = "Electromagnetic Induction"
    HOOK = ("Electromagnetic induction: push a magnet into a coil of wire and a current flows, with no battery at all. "
            "Pull it out and the current reverses. Faraday found this in 1831, and almost every power station on Earth runs on it.")
    CAPS = [("a magnet sitting still: no current", WHITE, 0.3, 3.1),
            ("move it in or out: a current flows", CYAN, 3.2, 9.5),
            ("move it faster: a bigger current", GREEN, 9.6, 99)]
    FACTS = [("power stations spin magnets inside coils of wire", WHITE),
             ("wireless phone chargers use the same trick", CYAN),
             ("Michael Faraday discovered it in 1831", AMBER)]

    def build(self):
        t = self.t
        # meter body
        dial = VGroup(Arc(radius=MR, start_angle=0, angle=np.pi, arc_center=[MX, MY, 0], stroke_color=WHITE, stroke_width=4),
                      Line([MX - MR - 0.12, MY, 0], [MX + MR + 0.12, MY, 0], stroke_color=WHITE, stroke_width=4))
        for a in np.linspace(np.radians(25), np.radians(155), 9):
            d = np.array([np.cos(a), np.sin(a), 0])
            dial.add(Line(np.array([MX, MY, 0]) + d * (MR - 0.13), np.array([MX, MY, 0]) + d * (MR - 0.02), stroke_color=WHITE, stroke_width=2.5))
        self.reveal(dial, 0.2)
        self.reveal(L("0", 18, WHITE).move_to([MX, MY + MR + 0.22, 0]), 0.3)
        self.reveal(L("current", 18, WHITE).move_to([MX, MY - 0.32, 0]), 0.3)
        for w in (WL, WR):
            self.reveal(VMobject(stroke_color=WHITE, stroke_width=3, stroke_opacity=0.7).set_points_as_corners([[*p, 0] for p in w]), 0.2)
        self.reveal(VGroup(*[half_loop(x, False, 1) for x in LOOPS]), 0.1)

        def scene():
            tt = t.get_value(); g = VGroup(); a = stage(tt, 0.1, 0.6)
            x = xm(tt); v = vm(tt)
            # field lines around the magnet
            for k, h in enumerate((0.5, 0.85)):
                for sg in (1, -1):
                    pts = [[x + 0.8 * np.cos(q), AY + sg * h * np.sin(q), 0] for q in np.linspace(0.15, np.pi - 0.15, 24)]
                    g.add(VMobject(stroke_color=PINK, stroke_width=2, stroke_opacity=0.3 * a).set_points_smoothly(pts))
            # magnet: S (cyan) left, N (pink) right
            g.add(Rectangle(width=0.8, height=0.5, stroke_width=0).set_fill(CYAN, a).move_to([x - 0.4, AY, 0]))
            g.add(Rectangle(width=0.8, height=0.5, stroke_width=0).set_fill(PINK, a).move_to([x + 0.4, AY, 0]))
            g.add(fo(L("S", 22, BLACK, BOLD).move_to([x - 0.4, AY, 0]), a), fo(L("N", 22, BLACK, BOLD).move_to([x + 0.4, AY, 0]), a))
            for lx in LOOPS:
                g.add(half_loop(lx, True, a))
            # moving charges in the wires (their shift follows the magnet's position)
            cur = abs(v) > 0.05
            for w in (WL, WR):
                for j in range(7):
                    p = along(w, j / 7 + 0.09 * x)
                    g.add(Dot([*p, 0], radius=0.055, color=GREEN).set_opacity(a * (0.95 if cur else 0.35)))
            # needle
            ang = np.pi / 2 - np.radians(np.clip(v / 6.5, -1, 1) * 62)
            tip = np.array([MX + (MR - 0.18) * np.cos(ang), MY + (MR - 0.18) * np.sin(ang), 0])
            g.add(Line([MX, MY, 0], tip, stroke_color=GREEN, stroke_width=5, stroke_opacity=a), Dot([MX, MY, 0], radius=0.07, color=WHITE).set_opacity(a))
            return g
        self.add(fast_redraw(scene))
        self.reveal(L("Faraday's law", 18, WHITE).move_to([-2.1, -1.2, 0]), 12.2)
        self.reveal(M(r"\mathcal{E}=-\frac{d\Phi}{dt}", 40, GREEN).move_to([-2.1, -1.85, 0]), 12.4)
        self.reveal(L("changing field → electricity", 17, GREEN).move_to([-2.1, -2.5, 0]), 12.8)
        self.reveal(L("coil of wire", 18, AMBER).move_to([(CX0 + CX1) / 2, AY + CR + 0.35, 0]), 0.6)
