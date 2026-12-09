import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template import *

E = np.array([-0.6, 0.85, 0]); RO = 1.85; RM = 0.22
T_ORB, ORB = 4.0, 12.0
INSET = np.array([2.75, -1.75, 0]); RI = 0.62
D = 18.0
NAMES = ["New Moon", "Waxing Crescent", "First Quarter", "Waxing Gibbous", "Full Moon", "Waning Gibbous", "Last Quarter", "Waning Crescent"]


def theta(t):
    return 0.35 + (0 if t < T_ORB else TAU * (t - T_ORB) / ORB)


def phase_shape(th, c0, r):
    th = th % TAU
    waxing = th < PI
    c = np.cos(th)
    phis = np.linspace(-PI / 2, PI / 2, 60)
    if waxing:
        rim = [c0 + r * np.array([np.cos(p), np.sin(p), 0]) for p in phis[::-1]]          # right half, top->bottom
        term = [c0 + np.array([c * r * np.cos(p), r * np.sin(p), 0]) for p in phis]       # bottom->top
    else:
        cc = np.cos(TAU - th)
        rim = [c0 + r * np.array([-np.cos(p), np.sin(p), 0]) for p in phis[::-1]]
        term = [c0 + np.array([-cc * r * np.cos(p), r * np.sin(p), 0]) for p in phis]
    return rim + term


class P042MoonPhases(WonderLoop):
    SUBJECT = "Astronomy"
    TOPIC = "Moon Phases"
    DURATION = D
    HOOK = ("The Moon is always half lit by the Sun. Phases are just how much of that sunny half we can see "
            "from Earth as the Moon circles us every 29.5 days.")

    def build(self):
        t = self.t
        rays = VGroup(*[Arrow([3.85, y, 0], [2.95, y, 0], buff=0, stroke_width=3, color=AMBER, max_tip_length_to_length_ratio=0.2)
                        for y in np.linspace(0.0, 2.3, 5)])
        self.reveal(rays, 0.3)
        self.reveal(T("sunlight", size=16, color=AMBER).move_to([3.4, 2.75, 0]), 0.6)
        self.reveal(VGroup(Dot(E, radius=0.38, color=CYAN), Dot(E, radius=0.55, color=CYAN).set_opacity(0.15)), 1.0)
        self.reveal(T("Earth", size=15, color=CYAN).move_to(E + DOWN * 0.62), 1.2)
        self.draw(DashedVMobject(Circle(radius=RO, stroke_color=WHITE, stroke_width=1.5, stroke_opacity=0.4).move_to(E), num_dashes=50), 1.5, 1.0)

        def moon():
            tt = t.get_value(); fk = self.k(2.2); th = theta(tt)
            p = E + RO * np.array([np.cos(th), np.sin(th), 0])
            dark = Dot(p, radius=RM, color=WHITE).set_opacity(0.18 * fk)
            lit = Sector(radius=RM, angle=PI, start_angle=-PI / 2, arc_center=p, fill_color=WHITE, fill_opacity=0.95 * fk, stroke_width=0)
            sight = DashedLine(E, p, dash_length=0.05, stroke_color=WHITE, stroke_width=1, stroke_opacity=0.25 * fk)
            return VGroup(sight, dark, lit)
        self.add(always_redraw(moon))

        # view from Earth
        self.reveal(T("seen from Earth", size=15, opacity=0.6).move_to(INSET + UP * (RI + 0.3)), 3.0)
        def inset():
            tt = t.get_value(); fk = self.k(3.0); th = theta(tt)
            base = Circle(radius=RI, stroke_width=0, fill_color=WHITE, fill_opacity=0.12 * fk).move_to(INSET)
            shape = VMobject(stroke_width=0, fill_color=WHITE, fill_opacity=0.95 * fk).set_points_as_corners(phase_shape(th, INSET, RI))
            return VGroup(base, shape)
        self.add(always_redraw(inset))

        def name():
            tt = t.get_value(); fk = self.k(3.2); th = theta(tt) % TAU
            idx = int(((th + PI / 8) % TAU) / (PI / 4))
            lit = (1 - np.cos(th)) / 2
            g = VGroup(T(NAMES[idx], size=24, color=GREEN, weight=BOLD),
                       VGroup(DecimalNumber(lit * 100, num_decimal_places=0, unit=r"\%", font_size=30, color=WHITE), T("of the face lit", size=15, opacity=0.6)).arrange(RIGHT, buff=0.12)
                       ).arrange(DOWN, aligned_edge=LEFT, buff=0.12).move_to([-1.35, -2.0, 0])
            return g.set_opacity(fk)
        self.add(always_redraw(name))
        self.reveal(T("one full cycle = 29.5 days", size=17, opacity=0.7).move_to([0, -3.25, 0]), T_ORB + 1.0)
        self.reveal(T("the Moon is always half lit", size=16, opacity=0.6).move_to([-2.2, 3.05, 0]), 2.6)
