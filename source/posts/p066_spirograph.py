import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template import *

C0 = np.array([0, 0.7, 0])
RR = 2.4; NUM, DEN = 3, 8
RS = RR * NUM / DEN
DD = RS * 0.9
T_DRAW, DRAW = 3.0, 10.0
TOT = TAU * NUM            # carrier turns needed to close
D = 19.0
COLS = [CYAN, PINK, AMBER, GREEN]


def pen(th):
    return C0 + np.array([(RR - RS) * np.cos(th) + DD * np.cos((RR - RS) / RS * th), (RR - RS) * np.sin(th) - DD * np.sin((RR - RS) / RS * th), 0])


def theta(t):
    return TOT * np.clip((t - T_DRAW) / DRAW, 0, 1)


class P066Spirograph(WonderLoop):
    SUBJECT = "Maths"
    TOPIC = "Spirograph"
    DURATION = D
    HOOK = ("Roll a small gear inside a big ring with a pen poked through it. Two circles, one simple motion, "
            "and out comes a flower of loops. The gear sizes decide the pattern.")

    def build(self):
        t = self.t
        self.draw(Circle(radius=RR, stroke_color=WHITE, stroke_width=3, stroke_opacity=0.6).move_to(C0), 0.3, 1.0)
        self.reveal(T("big ring", size=15, opacity=0.6).move_to([-2.9, -1.8, 0]), 0.8)

        def trace():
            tt = t.get_value(); fk = self.kf(); th = theta(tt); g = VGroup()
            if th < 0.01: return g
            n = max(int(th * 60), 2)
            ths = np.linspace(0, th, n)
            seg = max(n // 60, 2)
            for i in range(0, n - 1, seg):
                j = min(i + seg, n - 1)
                col = interpolate_color(ManimColor(COLS[int(4 * ths[i] / TOT) % 4]), ManimColor(COLS[(int(4 * ths[i] / TOT) + 1) % 4]), (4 * ths[i] / TOT) % 1)
                g.add(VMobject(stroke_color=col, stroke_width=3.5, stroke_opacity=fk).set_points_smoothly([pen(x) for x in ths[i:j + 1]]))
            return g

        def gear():
            tt = t.get_value(); fk = self.k(1.4); th = theta(tt)
            c = C0 + (RR - RS) * np.array([np.cos(th), np.sin(th), 0])
            p = pen(th)
            return VGroup(Circle(radius=RS, stroke_color=AMBER, stroke_width=3, stroke_opacity=fk, fill_color=AMBER, fill_opacity=0.08 * fk).move_to(c),
                          Line(c, p, stroke_color=AMBER, stroke_width=2, stroke_opacity=fk), Dot(c, radius=0.05, color=AMBER).set_opacity(fk), Dot(p, radius=0.09, color=WHITE).set_opacity(fk))
        self.add(always_redraw(trace), always_redraw(gear))
        self.reveal(T("rolling gear + pen", size=15, color=AMBER).move_to([2.7, -1.8, 0]), 1.8)
        self.reveal(T("ring : gear = 8 : 3 → closes after 3 laps", size=16, opacity=0.8).move_to([0, -2.4, 0]), T_DRAW + 2.0)
        eq = MathTex(r"x = (R-r)\cos t + d\cos\!\left(\tfrac{R-r}{r}t\right)", font_size=30, color=WHITE)
        eq.move_to([0, -3.2, 0])
        self.reveal(eq, T_DRAW + DRAW + 0.2)
