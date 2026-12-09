import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template2 import *

AX0, AX1 = -3.1, -1.2          # anode (graphite)
CX0, CX1 = 0.4, 2.3            # cathode (metal oxide)
SEP = -0.4
Y0, Y1 = -2.3, 0.9
WY = 1.95                      # wire height
ROWS, COLS = 6, 4
N = ROWS * COLS
LAYERS = np.linspace(Y0 + 0.2, Y1 - 0.2, ROWS + 1)
RY = (LAYERS[:-1] + LAYERS[1:]) / 2


def sites(x0, x1, cathode):
    xs = np.linspace(x0 + 0.12, x1 - 0.12, 2 * COLS + 1)[1::2] if cathode else np.linspace(x0 + 0.3, x1 - 0.3, COLS)
    S = np.array([[x, y] for y in RY for x in xs])
    d = np.abs(S[:, 0] - SEP) + 0.05 * np.abs(S[:, 1] - RY.mean())
    return S[np.argsort(d)]


AS = sites(AX0, AX1, False)
CS = sites(CX0, CX1, True)


def D(t):
    """fraction of lithium on the cathode side."""
    if t < 5.3:
        return 0.0
    if t < 13.6:
        return 0.8 * min(1, (t - 5.3) / 7.5)
    return 0.8 - 0.75 * min(1, (t - 13.6) / 11.4)


def flow(t):
    """+1 discharging, -1 charging, 0 idle."""
    if 5.3 <= t < 12.8:
        return 1
    if 13.6 <= t < 25.0:
        return -1
    return 0


WIRE = [np.array([(AX0 + AX1) / 2, Y1]), np.array([(AX0 + AX1) / 2, WY]), np.array([(CX0 + CX1) / 2, WY]), np.array([(CX0 + CX1) / 2, Y1])]
WL = [np.linalg.norm(b - a) for a, b in zip(WIRE, WIRE[1:])]


def on_wire(f):
    d = f * sum(WL)
    for (a, b), l in zip(zip(WIRE, WIRE[1:]), WL):
        if d <= l:
            return a + (b - a) * d / l
        d -= l
    return WIRE[-1]


class P195LiIon(WonderLoop2):
    SUBJECT = "Chemistry"
    TOPIC = "Lithium-Ion Battery"
    HOOK = ("A lithium-ion battery is a rocking chair for lithium. Charged, the lithium sits tucked between sheets of "
            "graphite. When you use it, lithium ions drift through the liquid to the other side, while their electrons, "
            "which can't follow, are forced the long way round, through your phone or your car's motor. Charging pushes "
            "them all back.")
    CAPS = [("charged: lithium is packed between graphite sheets", WHITE, 0.3, 5.0),
            ("ions cross inside; electrons power your device", AMBER, 5.1, 13.4),
            ("charging pushes the lithium back home", GREEN, 13.5, 99)]
    FACTS = [("lithium is the lightest metal, so it packs energy per kilo", WHITE),
             ("an electric car's pack holds thousands of these cells", CYAN),
             ("its inventors shared the 2019 Nobel Prize in Chemistry", AMBER)]

    def build(self):
        t = self.t
        cell = VGroup(Rectangle(width=CX1 - AX0 + 0.3, height=Y1 - Y0, stroke_color=WHITE, stroke_width=3)
                      .set_fill(CYAN, 0.06).move_to([(AX0 + CX1) / 2, (Y0 + Y1) / 2, 0]))
        for y in LAYERS:
            cell.add(Line([AX0 + 0.05, y, 0], [AX1, y, 0], stroke_color=WHITE, stroke_width=3, stroke_opacity=0.7))
        for x in np.linspace(CX0 + 0.12, CX1 - 0.12, 2 * COLS + 1)[::2]:
            for y in LAYERS:
                cell.add(Square(0.13, stroke_width=0).set_fill(WHITE, 0.45).move_to([x, y, 0]))
        cell.add(DashedLine([SEP, Y0, 0], [SEP, Y1, 0], dash_length=0.12, stroke_color=WHITE, stroke_width=2.5, stroke_opacity=0.6))
        cell.add(VMobject(stroke_color=WHITE, stroke_width=4).set_points_as_corners([[*p, 0] for p in WIRE]))
        self.reveal(cell, 0.1)
        self.reveal(VGroup(L("graphite (−)", 17, WHITE, BOLD).move_to([(AX0 + AX1) / 2, Y0 - 0.32, 0]),
                           L("separator", 15, WHITE).move_to([SEP, Y0 - 0.32, 0]),
                           L("metal oxide (+)", 17, WHITE, BOLD).move_to([(CX0 + CX1) / 2, Y0 - 0.32, 0])), 0.4)

        def scene():
            tt = t.get_value(); g = VGroup(); a = stage(tt, 0.2, 0.5)
            d = D(tt) * N
            for i in range(N):
                s = smooth01(np.clip((d - i) / 2.5, 0, 1))
                p = AS[i] + (CS[i] - AS[i]) * s
                if 0 < s < 1:
                    p = p + np.array([0, 0.18 * np.sin(np.pi * s) * (1 if i % 2 else -1)])
                g.add(fo(VGroup(Circle(0.13, stroke_width=0).set_fill(CYAN, 1), L("+", 16, BLACK, BOLD)).move_to([*p, 0]), a))
            # device on the wire: bulb while discharging, charger while charging
            mid = np.array([SEP, WY])
            kd = stage(tt, 0.2, 0.5) * (1 - stage(tt, 13.0, 0.5))
            glow = stage(tt, 5.3, 0.6) * (1 - stage(tt, 12.6, 0.5))
            if kd > 1e-3:
                g.add(Circle(0.55, stroke_width=0).set_fill(AMBER, 0.25 * glow * kd).move_to([*mid, 0]))
                g.add(Circle(0.28, stroke_color=WHITE, stroke_width=3).set_fill(AMBER, (0.15 + 0.8 * glow) * kd).move_to([*mid, 0]).set_stroke(opacity=kd))
                g.add(fo(L("your device", 16, WHITE).move_to([mid[0], WY + 0.5, 0]), kd))
            kc = stage(tt, 13.3, 0.5)
            if kc > 1e-3:
                g.add(fo(VGroup(RoundedRectangle(corner_radius=0.1, width=1.25, height=0.5, stroke_color=GREEN, stroke_width=3).set_fill(BLACK, 1),
                                L("charger", 17, GREEN, BOLD)).move_to([*mid, 0]), kc))
            # electrons on the wire
            fl = flow(tt)
            ke = stage(tt, 5.3, 0.4) if fl >= 0 else 1.0
            if fl != 0:
                for j in range(9):
                    f = (j / 9 + 0.22 * tt * fl) % 1.0
                    p = on_wire(f)
                    if abs(p[0] - mid[0]) < 0.7 and abs(p[1] - WY) < 0.1:
                        continue
                    g.add(Dot([*p, 0], radius=0.075, color=AMBER).set_opacity(ke))
            # legend
            g.add(fo(VGroup(VGroup(Circle(0.11, stroke_width=0).set_fill(CYAN, 1), L("lithium ion", 15, CYAN)).arrange(RIGHT, buff=0.1),
                            VGroup(Dot(radius=0.07, color=AMBER), L("electron", 15, AMBER)).arrange(RIGHT, buff=0.1)).arrange(DOWN, aligned_edge=LEFT, buff=0.15)
                     .move_to([3.05, 1.95, 0]), stage(tt, 5.3, 0.5)))
            # charge gauge
            ch = 1 - D(tt)
            gx, gy0, gh = 3.25, -2.3, 2.3
            g.add(fo(VGroup(Rectangle(width=0.6, height=gh, stroke_color=WHITE, stroke_width=3).move_to([gx, gy0 + gh / 2, 0]),
                            Rectangle(width=0.25, height=0.12, stroke_width=0).set_fill(WHITE, 1).move_to([gx, gy0 + gh + 0.07, 0])), a))
            col = GREEN if ch > 0.5 else (AMBER if ch > 0.25 else PINK)
            hh = max(0.02, (gh - 0.12) * ch)
            g.add(Rectangle(width=0.46, height=hh, stroke_width=0).set_fill(col, 0.9 * a).move_to([gx, gy0 + 0.06 + hh / 2, 0]))
            g.add(fo(L(f"{ch * 100:.0f}%", 24, col, BOLD).move_to([gx, gy0 + gh + 0.4, 0]), a))
            return g
        self.add(fast_redraw(scene))
