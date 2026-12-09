import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template import *

SUN = np.array([-3.45, 0.55, 0])
PL = [("Mercury", 0.39, WHITE), ("Venus", 0.72, AMBER), ("Earth", 1.0, CYAN), ("Mars", 1.52, PINK),
      ("Jupiter", 5.2, AMBER), ("Saturn", 9.58, AMBER), ("Uranus", 19.2, CYAN), ("Neptune", 30.1, CYAN)]
ANG = [0.9, -0.5, 0.35, -0.9, 0.55, -0.3, 0.25, -0.12]
T_ZOOM, ZOOM = 5.0, 8.0
S0, S1 = 4.2, 0.228
D = 18.0


def scale(t):
    a = smooth01((t - T_ZOOM) / ZOOM)
    return S0 * (S1 / S0) ** a


class P052SolarScale(WonderLoop):
    SUBJECT = "Space"
    TOPIC = "Solar System to Scale"
    DURATION = D
    HOOK = ("Textbooks squeeze the planets together. At true distances, Earth hugs the Sun and Neptune is 30 "
            "times farther out, a 4-hour trip for sunlight. Space is mostly… space.")

    def build(self):
        t = self.t

        def scene():
            tt = t.get_value(); fk = self.kf(); s = scale(tt); g = VGroup()
            g.add(Dot(SUN, radius=0.5, color=AMBER).set_opacity(0.18 * self.k(0.3)), Dot(SUN, radius=0.3, color=AMBER).set_opacity(self.k(0.3)))
            for i, ((nm, au, c), a) in enumerate(zip(PL, ANG)):
                r = au * s
                st = 1.0 + 0.4 * i if i < 4 else T_ZOOM + 1.0 + 1.3 * (i - 4)
                f = self.k(st)
                if f < 1e-3 or r > 12: continue
                g.add(Circle(radius=r, stroke_color=WHITE, stroke_width=1, stroke_opacity=0.2 * f).move_to(SUN))
                p = SUN + r * np.array([np.cos(a), np.sin(a), 0])
                if p[0] > 4.2 or abs(p[1] - 0.55) > 3.0: continue
                g.add(Dot(p, radius=0.07, color=c).set_opacity(f))
                lab_op = f * np.clip((r - 0.35) / 0.4, 0, 1)
                g.add(T(nm, size=14, color=c).move_to(p + UP * 0.22).set_opacity(lab_op))
            return g
        self.add(always_redraw(scene))
        self.reveal(T("Sun", size=15, color=AMBER).move_to(SUN + DOWN * 0.55 + RIGHT * 0.15), 0.5)

        def ro():
            tt = t.get_value(); fk = self.k(1.4); s = scale(tt)
            width_au = 7.4 / s
            g = VGroup(T("screen width =", size=16, opacity=0.7), DecimalNumber(width_au, num_decimal_places=1, font_size=34, color=GREEN), T("× Earth–Sun distance", size=16, opacity=0.7)).arrange(RIGHT, buff=0.12)
            return g.move_to([0, -2.2, 0]).set_opacity(fk)
        self.add(always_redraw(ro))
        self.reveal(T("zooming out, true distances", size=17, opacity=0.8).move_to([0, 3.05, 0]), T_ZOOM)
        facts = VGroup(T("sunlight to Earth: 8 minutes", size=15, color=CYAN), T("sunlight to Neptune: 4 hours", size=15, color=CYAN)).arrange(RIGHT, buff=0.7)
        facts.move_to([0, -2.85, 0])
        self.reveal(facts, T_ZOOM + ZOOM + 0.3)
        self.reveal(T("planet sizes not to scale: they'd be invisible", size=14, opacity=0.5).move_to([0, -3.45, 0]), 2.0)
