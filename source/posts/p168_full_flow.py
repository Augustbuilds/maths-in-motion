import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template2 import *

CXL, CXR = -1.95, 1.95
YT, YP, YB, YTU, YC = 1.8, 0.88, -0.05, -0.8, -1.5
DX = 1.0      # tanks, pumps, burners, turbines, chamber


def poly_len(P):
    return sum(np.linalg.norm(np.array(b) - np.array(a)) for a, b in zip(P, P[1:]))


def along(P, s):
    for a, b in zip(P, P[1:]):
        a, b = np.array(a), np.array(b); d = np.linalg.norm(b - a)
        if s <= d:
            return a + (b - a) * s / d
        s -= d
    return np.array(P[-1])


def paths(cx, full):
    out = []
    for s, col in ((-1, CYAN), (1, AMBER)):
        x = cx + s * DX
        if full:
            out.append((col, [(x, YT - 0.35), (x, YP), (x, YB), (x, YTU), (x, YC + 0.1), (cx + s * 0.32, YC + 0.1)], 1.0))
        else:
            out.append((col, [(x, YT - 0.35), (x, YP), (x, YC + 0.1), (cx + s * 0.32, YC + 0.1)], 1.0))
            out.append((col, [(x, YB), (cx + s * 0.38, YB)], 0.35))            # small side stream to the gas generator
    if not full:
        out.append((WHITE, [(cx, YB), (cx, YP), (cx, YT + 0.35)], 0.6))       # turbine exhaust dumped overboard
    return out


def diagram(cx, full, tt, op):
    g = VGroup()
    for s, col, nm in ((-1, CYAN, "methane"), (1, AMBER, "oxygen")):
        x = cx + s * DX
        g.add(Rectangle(width=1.2, height=0.7, stroke_color=col, stroke_width=3).set_fill(col, 0.25).move_to([x, YT, 0]))
        g.add(L(nm, 18, col, BOLD).move_to([x, YT, 0]))
        g.add(Circle(0.26, stroke_color=WHITE, stroke_width=3).set_fill(BLACK, 1).move_to([x, YP, 0]))
    for col, P, w in paths(cx, full):
        g.add(VMobject(stroke_color=col, stroke_width=3 if w == 1 else 2, stroke_opacity=0.45).set_points_as_corners([[*p, 0] for p in P]))
    if full:
        for s, col, nm in ((-1, CYAN, "fuel-rich"), (1, AMBER, "oxygen-rich")):
            x = cx + s * DX
            g.add(Rectangle(width=0.7, height=0.45, stroke_color=PINK, stroke_width=3).set_fill(PINK, 0.3).move_to([x, YB, 0]))
            g.add(L(nm, 15, PINK, BOLD).move_to([x + s * 0.0, YB + 0.42, 0]).shift(RIGHT * s * 0.0))
            g.add(RegularPolygon(6, stroke_color=WHITE, stroke_width=3).set_fill(BLACK, 1).scale(0.27).move_to([x, YTU, 0]).rotate(tt * 6))
    else:
        g.add(Rectangle(width=0.62, height=0.45, stroke_color=PINK, stroke_width=3).set_fill(PINK, 0.3).move_to([cx, YB, 0]))
        g.add(Line([cx - DX + 0.26, YP, 0], [cx + DX - 0.26, YP, 0], stroke_color=WHITE, stroke_width=2, stroke_opacity=0.6))
        g.add(RegularPolygon(6, stroke_color=WHITE, stroke_width=3).set_fill(BLACK, 1).scale(0.27).move_to([cx, YP, 0]).rotate(tt * 6))
    # chamber, bell, flame
    g.add(Rectangle(width=0.8, height=0.6, stroke_color=WHITE, stroke_width=3).set_fill(BLACK, 1).move_to([cx, YC - 0.05, 0]))
    g.add(Polygon([cx - 0.18, YC - 0.33, 0], [cx + 0.18, YC - 0.33, 0], [cx + 0.42, YC - 0.85, 0], [cx - 0.42, YC - 0.85, 0], stroke_color=WHITE, stroke_width=3).set_fill(BLACK, 1))
    ln = (0.28 if not full else 0.42) * (1 + 0.1 * np.sin(29 * tt + cx))
    g.add(Polygon([cx - 0.36, YC - 0.85, 0], [cx + 0.36, YC - 0.85, 0], [cx, YC - 0.85 - ln, 0], stroke_width=0).set_fill(AMBER, 0.85))
    g.add(Polygon([cx - 0.16, YC - 0.85, 0], [cx + 0.16, YC - 0.85, 0], [cx, YC - 0.85 - ln * 0.55, 0], stroke_width=0).set_fill(WHITE, 0.9))
    # moving propellant dots
    for col, P, w in paths(cx, full):
        Ln = poly_len(P); sp = 0.22 if w == 1 else 0.3
        for k in range(int(Ln / sp) + 1):
            s_ = (tt * 0.8 + k * sp) % Ln
            p = along(P, s_)
            if col == WHITE:
                f = 1 - s_ / Ln
                g.add(Dot([*(p + [0.12 * np.sin(5 * s_ + k), 0]), 0], radius=0.05 + 0.06 * (s_ / Ln), color=WHITE).set_opacity(0.8 * f))
            else:
                g.add(Dot([*p, 0], radius=0.055 if w == 1 else 0.04, color=col))
    return fo(g, op)


class P168FullFlow(WonderLoop2):
    SUBJECT = "Engineering"
    TOPIC = "Full-Flow Staged Combustion"
    HOOK = ("Full-flow staged combustion, the most advanced rocket engine cycle: the pumps feeding a rocket engine need "
            "huge power, so simpler engines burn a little propellant to spin a turbine and dump that exhaust overboard. "
            "Full-flow engines send all the fuel and all the oxygen through two turbines and then into the chamber, so "
            "nothing is wasted and the pressure soars.")
    CAPS = [("simple engines burn a little fuel and dump it", WHITE, 0.3, 4.7),
            ("full-flow: ALL the propellant drives the turbines", CYAN, 4.8, 9.6),
            ("nothing dumped: higher pressure, more thrust", GREEN, 9.7, 99)]
    FACTS = [("the pumps of a big engine use tens of megawatts", WHITE),
             ("a fuel-rich and an oxygen-rich preburner run side by side", PINK),
             ("first flown on a rocket engine in 2019, after decades of tries", AMBER)]

    def build(self):
        t = self.t

        def scene():
            tt = t.get_value(); g = VGroup()
            kl = stage(tt, 0.1, 0.5); kr = 0.25 + 0.75 * stage(tt, 4.8, 0.6)
            kl = kl * (1 - 0.5 * stage(tt, 4.8, 0.6) * (1 - stage(tt, 9.7, 0.6)))
            g.add(diagram(CXL, False, tt, kl))
            g.add(diagram(CXR, True, tt, kr * stage(tt, 0.1, 0.5)))
            g.add(fo(L("gas generator", 20, WHITE, BOLD).move_to([CXL, 2.48, 0]), stage(tt, 0.2, 0.4)))
            g.add(fo(L("full-flow", 20, GREEN, BOLD).move_to([CXR, 2.48, 0]), stage(tt, 0.2, 0.4)))
            g.add(Line([0, 2.6, 0], [0, -2.7, 0], stroke_color=WHITE, stroke_width=1.5, stroke_opacity=0.3))
            kp = stage(tt, 10.0, 0.6)
            g.add(fo(VGroup(L("chamber", 17, WHITE), L("~100 bar", 22, PINK, BOLD)).arrange(DOWN, buff=0.1).move_to([CXL + 1.2, -2.0, 0]), kp))
            g.add(fo(VGroup(L("chamber", 17, WHITE), L("~300 bar", 22, GREEN, BOLD)).arrange(DOWN, buff=0.1).move_to([CXR + 1.2, -2.0, 0]), kp))
            kk = stage(tt, 0.8, 0.5)
            key = VGroup(VGroup(Circle(0.14, stroke_color=WHITE, stroke_width=3), L("pump", 16, WHITE)).arrange(RIGHT, buff=0.12),
                         VGroup(RegularPolygon(6, stroke_color=WHITE, stroke_width=3).scale(0.15), L("turbine", 16, WHITE)).arrange(RIGHT, buff=0.12),
                         VGroup(Rectangle(width=0.32, height=0.22, stroke_color=PINK, stroke_width=3).set_fill(PINK, 0.3), L("burner", 16, PINK)).arrange(RIGHT, buff=0.12)
                         ).arrange(RIGHT, buff=0.5).move_to([0, -3.0, 0])
            g.add(fo(key, kk))
            return g
        self.add(fast_redraw(scene))
