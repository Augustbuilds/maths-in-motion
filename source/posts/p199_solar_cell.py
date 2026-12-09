import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template2 import *

CX0, CX1 = -3.3, 1.5
YN1, YJ, YP0 = 0.6, 0.0, -2.35          # top of n layer, junction, bottom of p layer
FIELD_ON, FLOW_ON = 5.2, 11.0
rng = np.random.default_rng(4)
TC = np.arange(0.6, 26.5, 0.14)
PXS = rng.uniform(CX0 + 0.3, CX1 - 0.3, len(TC)); PYS = rng.uniform(-0.55, 0.05, len(TC))
WIRE = [np.array([CX1 - 0.25, YN1 + 0.12]), np.array([CX1 - 0.25, 1.05]), np.array([3.0, 1.05]), np.array([3.0, -2.6]),
        np.array([CX1 - 0.25, -2.6]), np.array([CX1 - 0.25, YP0 - 0.12])]
WL = [np.linalg.norm(b - a) for a, b in zip(WIRE, WIRE[1:])]
BULB = np.array([3.0, -0.75])


def on_wire(f):
    d = f * sum(WL)
    for (a, b), l in zip(zip(WIRE, WIRE[1:]), WL):
        if d <= l:
            return a + (b - a) * d / l
        d -= l
    return WIRE[-1]


def photon(p0, p1, f, op):
    d = p1 - p0; n = np.array([-d[1], d[0]]) / np.linalg.norm(d)
    s = np.linspace(max(0, f - 0.35), f, 24)
    pts = [[*(p0 + d * u + n * 0.07 * np.sin(u * 60)), 0] for u in s]
    return VMobject(stroke_color=AMBER, stroke_width=3, stroke_opacity=op).set_points_smoothly(pts)


class P199SolarCell(WonderLoop2):
    SUBJECT = "Physics"
    TOPIC = "How a Solar Cell Works"
    HOOK = ("A solar cell is two slices of silicon with a built-in electric field between them. Light knocks electrons "
            "loose, leaving 'holes' behind. Normally they'd just fall back together, but the field at the junction "
            "pulls them apart: electrons one way, holes the other. Connect a wire and the electrons flow round it: "
            "sunlight becomes current.")
    CAPS = [("light knocks electrons loose, leaving holes", WHITE, 0.3, 5.0),
            ("the junction's built-in field pulls them apart", CYAN, 5.1, 10.9),
            ("electrons flow round the wire: electricity", GREEN, 11.0, 99)]
    FACTS = [("one silicon cell gives about half a volt", WHITE),
             ("panels turn roughly a fifth of sunlight into electricity", AMBER),
             ("an LED is the same junction run in reverse", CYAN)]

    def build(self):
        t = self.t
        cell = VGroup(Rectangle(width=CX1 - CX0, height=YN1 - YJ, stroke_width=0).set_fill(CYAN, 0.16).move_to([(CX0 + CX1) / 2, (YN1 + YJ) / 2, 0]),
                      Rectangle(width=CX1 - CX0, height=YJ - YP0, stroke_width=0).set_fill(PINK, 0.12).move_to([(CX0 + CX1) / 2, (YJ + YP0) / 2, 0]),
                      Rectangle(width=CX1 - CX0, height=YN1 - YP0, stroke_color=WHITE, stroke_width=3).move_to([(CX0 + CX1) / 2, (YN1 + YP0) / 2, 0]),
                      Rectangle(width=CX1 - CX0, height=0.12, stroke_width=0).set_fill(WHITE, 0.75).move_to([(CX0 + CX1) / 2, YP0 - 0.06, 0]))
        for x in np.linspace(CX0 + 0.4, CX1 - 0.25, 6):
            cell.add(Rectangle(width=0.16, height=0.12, stroke_width=0).set_fill(WHITE, 0.85).move_to([x, YN1 + 0.06, 0]))
        cell.add(L("n-type", 17, CYAN, BOLD).move_to([CX0 + 0.55, YN1 - 0.25, 0]), L("p-type", 17, PINK, BOLD).move_to([CX0 + 0.55, YP0 + 0.3, 0]))
        self.reveal(cell, 0.1)
        sun = VGroup(Circle(0.32, stroke_width=0).set_fill(AMBER, 1))
        for k in range(8):
            a = k * np.pi / 4
            sun.add(Line([0.45 * np.cos(a), 0.45 * np.sin(a), 0], [0.62 * np.cos(a), 0.62 * np.sin(a), 0], stroke_color=AMBER, stroke_width=4))
        self.reveal(sun.move_to([-3.1, 2.05, 0]), 0.2)

        def scene():
            tt = t.get_value(); g = VGroup(); a = stage(tt, 0.2, 0.5)
            # built-in field in the junction
            kf = stage(tt, FIELD_ON - 0.2, 0.6)
            if kf > 1e-3:
                g.add(Rectangle(width=CX1 - CX0, height=0.5, stroke_width=0).set_fill(WHITE, 0.07 * kf).move_to([(CX0 + CX1) / 2, YJ - 0.05, 0]))
                for x in np.linspace(CX0 + 0.6, CX1 - 0.35, 7):
                    g.add(Arrow([x, YJ + 0.17, 0], [x, YJ - 0.27, 0], buff=0, stroke_width=3, color=WHITE, max_tip_length_to_length_ratio=0.3).set_opacity(0.55 * kf))
                g.add(fo(VGroup(L("field", 16, WHITE, BOLD), Arrow(UP * 0.25, DOWN * 0.25, buff=0, stroke_width=4, color=WHITE, max_tip_length_to_length_ratio=0.35))
                         .arrange(RIGHT, buff=0.1).move_to([2.22, YJ - 0.05, 0]), kf))
            # photons and electron-hole pairs
            for i, tc in enumerate(TC):
                if tt < tc - 0.6 or tt > tc + 3.5:
                    continue
                p = np.array([PXS[i], PYS[i]])
                src = np.array([p[0] - 0.9, 2.45])
                if tt < tc:
                    g.add(photon(src, p, (tt - (tc - 0.6)) / 0.6, a))
                    continue
                age = tt - tc
                if tc < FIELD_ON:
                    # no field yet: they wander a little and fall back together
                    sep = 0.22 * np.sin(np.pi * min(age / 1.4, 1))
                    if age > 1.4:
                        if age < 1.7:
                            g.add(Circle(0.05 + 0.3 * (age - 1.4), stroke_color=AMBER, stroke_width=2).move_to([*p, 0]).set_stroke(opacity=1 - (age - 1.4) / 0.3))
                        continue
                    pe = p + np.array([0.0, sep]); ph = p - np.array([0.0, sep])
                    oe = oh = 1.0
                else:
                    pe = p + np.array([0, 0.75 * age]); ph = p - np.array([0, 0.8 * age])
                    oe = 1 - smooth01((pe[1] - (YN1 - 0.15)) / 0.15)
                    oh = 1 - smooth01(((YP0 + 0.15) - ph[1]) / 0.15)
                if age < 0.25:
                    g.add(Circle(0.05 + 0.5 * age, stroke_color=AMBER, stroke_width=2).move_to([*p, 0]).set_stroke(opacity=1 - age / 0.25))
                if oe > 0.01:
                    g.add(Dot([*pe, 0], radius=0.075, color=CYAN).set_opacity(oe))
                if oh > 0.01:
                    g.add(Circle(0.075, stroke_color=PINK, stroke_width=3).move_to([*ph, 0]).set_stroke(opacity=oh))
            # external circuit
            kw = stage(tt, 0.3, 0.5)
            g.add(VMobject(stroke_color=WHITE, stroke_width=3, stroke_opacity=kw).set_points_as_corners([[*p, 0] for p in WIRE]))
            glow = stage(tt, FLOW_ON + 0.3, 0.8)
            g.add(Circle(0.6, stroke_width=0).set_fill(AMBER, 0.25 * glow).move_to([*BULB, 0]))
            g.add(fo(Circle(0.3, stroke_color=WHITE, stroke_width=3).set_fill(AMBER, 0.12 + 0.85 * glow).move_to([*BULB, 0]), kw))
            kc = stage(tt, FLOW_ON, 0.5)
            if kc > 1e-3:
                for j in range(14):
                    f = (j / 14 + 0.09 * tt) % 1.0
                    q = on_wire(f)
                    if np.linalg.norm(q - BULB) < 0.38:
                        continue
                    g.add(Dot([*q, 0], radius=0.07, color=CYAN).set_opacity(kc))
                g.add(fo(L("current", 18, GREEN, BOLD).move_to([3.0, 1.38, 0]), kc))
            # legend
            g.add(fo(VGroup(VGroup(Dot(radius=0.07, color=CYAN), L("electron", 15, CYAN)).arrange(RIGHT, buff=0.1),
                            VGroup(Circle(0.07, stroke_color=PINK, stroke_width=3), L("hole", 15, PINK)).arrange(RIGHT, buff=0.1),
                            VGroup(Line(LEFT * 0.15, RIGHT * 0.15, stroke_color=AMBER, stroke_width=3), L("light", 15, AMBER)).arrange(RIGHT, buff=0.1))
                     .arrange(RIGHT, buff=0.35).move_to([-0.6, -2.95, 0]), stage(tt, 1.2, 0.5)))
            return g
        self.add(fast_redraw(scene))
