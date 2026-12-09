import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template import *

XL, XR, YB, YT = -2.7, 2.7, -0.75, 2.6
YM = (YB + YT) / 2
V = 9.0
T_ON, T_SW = 3.4, 10.0
D = 19.0
PERIM = 2 * (XR - XL) + 2 * (YT - YB)


def R_at(t): return 3.0 + 3.0 * smooth01((t - T_SW) / 1.0)
def I_at(t): return 0.0 if t < T_ON else V / R_at(t) * smooth01((t - T_ON) / 0.6)


def dist(t):
    ts = np.linspace(0, t, 200)
    return np.trapezoid([I_at(x) for x in ts], ts) * 0.28


def path_pt(s):
    """s in [0, PERIM): counter-clockwise from bottom-left (electrons go - to + outside)."""
    s = s % PERIM
    segs = [((XL, YB), (XR, YB)), ((XR, YB), (XR, YT)), ((XR, YT), (XL, YT)), ((XL, YT), (XL, YB))]
    for a, b in segs:
        L = np.hypot(b[0] - a[0], b[1] - a[1])
        if s <= L:
            f = s / L; return np.array([a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f, 0])
        s -= L
    return np.array([XL, YB, 0])


class P057Circuit(WonderLoop):
    SUBJECT = "Physics"
    TOPIC = "Electric Circuit"
    DURATION = D
    HOOK = ("A battery pushes, electrons flow, a bulb glows. Double the resistance and the current halves: "
            "that's Ohm's law, V = I × R, the rule behind every circuit you own.")

    def build(self):
        t = self.t
        wire = VGroup(Line([XL, YB, 0], [XR, YB, 0]), Line([XR, YB, 0], [XR, YM - 0.45, 0]), Line([XR, YM + 0.45, 0], [XR, YT, 0]),
                      Line([XR, YT, 0], [XL, YT, 0]), Line([XL, YT, 0], [XL, YM + 0.2, 0]), Line([XL, YM - 0.2, 0], [XL, YB, 0])).set_stroke(WHITE, 3, opacity=0.7)
        self.draw(wire, 0.3, 1.2)
        batt = VGroup(Line([XL - 0.35, YM + 0.2, 0], [XL + 0.35, YM + 0.2, 0], stroke_color=WHITE, stroke_width=5),
                      Line([XL - 0.18, YM - 0.2, 0], [XL + 0.18, YM - 0.2, 0], stroke_color=WHITE, stroke_width=8))
        self.reveal(batt, 1.2)
        self.reveal(T("battery", size=15, opacity=0.7).move_to([XL + 0.8, YM, 0]), 1.4)

        def bulb():
            tt = t.get_value(); fk = self.k(1.8); I = I_at(tt); b = (I / 3.0) ** 2
            c = np.array([XR, YM, 0])
            return VGroup(Dot(c, radius=0.9, color=AMBER).set_opacity(0.22 * b * fk), Dot(c, radius=0.6, color=AMBER).set_opacity(0.3 * b * fk),
                          Circle(radius=0.45, stroke_color=WHITE, stroke_width=3, fill_color=AMBER, fill_opacity=0.85 * b * fk).move_to(c).set_stroke(opacity=fk))
        self.add(always_redraw(bulb))
        self.reveal(T("bulb", size=15, opacity=0.7).move_to([XR - 0.95, YM, 0]), 2.0)

        def electrons():
            tt = t.get_value(); fk = self.k(2.6); d = dist(tt); g = VGroup()
            n = 34
            for i in range(n):
                p = path_pt(i * PERIM / n + d)
                g.add(Dot(p, radius=0.06, color=CYAN).set_opacity(fk))
            return g
        self.add(always_redraw(electrons))

        def ro():
            tt = t.get_value(); fk = self.k(T_ON)
            I = I_at(tt); R = R_at(tt)
            def item(lab, v, unit, c, dp):
                return VGroup(T(lab, size=15, color=c), VGroup(DecimalNumber(v, num_decimal_places=dp, font_size=36, color=c), MathTex(unit, font_size=30, color=c)).arrange(RIGHT, buff=0.08)).arrange(DOWN, buff=0.06)
            g = VGroup(item("voltage", V, r"V", WHITE, 0), item("resistance", R, r"\Omega", PINK, 1), item("current", I, r"A", AMBER, 1)).arrange(RIGHT, buff=0.8)
            return g.move_to([0, -1.45, 0]).set_opacity(fk)
        self.add(always_redraw(ro))
        self.reveal(VGroup(Dot(radius=0.06, color=CYAN), T("electrons flowing through the wire", size=15, color=CYAN)).arrange(RIGHT, buff=0.1).move_to([0, 3.05, 0]), 2.6)
        self.reveal(T("more resistance → less current → dimmer bulb", size=16, color=PINK).move_to([0, -2.15, 0]), T_SW + 0.8)
        eq = MathTex("V", "=", "I", r"\times", "R", font_size=52, color=WHITE)
        eq[0].set_color(WHITE); eq[2].set_color(AMBER); eq[4].set_color(PINK)
        eq.move_to([0, -2.85, 0])
        self.reveal(eq, 6.5)
        self.reveal(T("Ohm's law", size=16, color=GREEN).move_to([0, -3.5, 0]), 6.8)
