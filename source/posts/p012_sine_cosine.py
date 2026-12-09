import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template import *

C0 = np.array([-2.05, 0.75, 0])
RAD = 1.35
T0 = 3.0                     # rotation starts
PER = 5.0                    # seconds per turn
X0, W = -0.3, 3.9            # sine graph: start x, one full turn across width W
D = 19.0


def ang(t):
    return 0.0 if t < T0 else TAU * (t - T0) / PER


class P012SineCosine(WonderLoop):
    SUBJECT = "Maths"
    TOPIC = "Sine & Cosine"
    DURATION = D
    HOOK = ("Sine and cosine aren't just buttons on a calculator. They're the shadows of a point going round "
            "a circle: cosine is how far across, sine is how far up. Every wave in nature comes from this.")

    def build(self):
        t = self.t
        axes = VGroup(Line(C0 + LEFT * 1.75, C0 + RIGHT * 1.75), Line(C0 + DOWN * 1.75, C0 + UP * 1.75)
                      ).set_stroke(WHITE, 1.5, opacity=0.35)
        self.draw(axes, 0.2, 0.7)
        circ = Circle(radius=RAD, stroke_color=WHITE, stroke_width=3, stroke_opacity=0.85).move_to(C0)
        self.draw(circ, 0.8, 1.0)
        self.reveal(T("radius = 1", size=16, opacity=0.6).move_to(C0 + DOWN * (RAD + 0.35) + LEFT * 0.0), 1.6)

        gaxis = Line([X0, C0[1], 0], [X0 + W + 0.1, C0[1], 0], stroke_color=WHITE, stroke_width=1.5, stroke_opacity=0.35)
        self.draw(gaxis, 4.6, 0.7)

        def live():
            tt = t.get_value(); f = self.kf()
            th = ang(tt)
            p = C0 + RAD * np.array([np.cos(th), np.sin(th), 0])
            foot = np.array([p[0], C0[1], 0])
            g = VGroup()
            a = stage(tt, 1.8, 0.6)
            if a > 1e-3:
                g.add(Line(C0, C0 + (p - C0) * a, stroke_color=WHITE, stroke_width=3, stroke_opacity=0.9 * f))
            c1 = self.k(3.6); c2 = self.k(4.1)
            if c1 > 1e-3:
                g.add(Line(C0, foot, stroke_color=CYAN, stroke_width=6, stroke_opacity=c1))
            if c2 > 1e-3:
                g.add(Line(foot, p, stroke_color=PINK, stroke_width=6, stroke_opacity=c2))
            # sine trace (pure function of history)
            tr = self.k(4.6)
            if tr > 1e-3 and tt > T0:
                xs = np.linspace(0, W, 240)
                pts = []
                for x in xs:
                    th_h = TAU * (tt - T0 - x / W * PER) / PER
                    if tt - x / W * PER < T0: break
                    pts.append([X0 + x, C0[1] + RAD * np.sin(th_h), 0])
                if len(pts) > 2:
                    w = VMobject(stroke_color=PINK, stroke_width=4).set_points_smoothly(pts)
                    g.add(w.copy().set_stroke(PINK, 12, opacity=0.15 * tr), w.set_stroke(opacity=tr))
                g.add(DashedLine(p, [X0, p[1], 0], dash_length=0.06, stroke_color=WHITE, stroke_width=1.4,
                                 stroke_opacity=0.4 * tr))
            if a > 1e-3:
                g.add(Dot(p, radius=0.2, color=GREEN).set_opacity(0.2 * a * f), Dot(p, radius=0.1, color=GREEN).set_opacity(a * f))
            # angle arc
            arc_f = self.k(2.4)
            if arc_f > 1e-3 and th > 0.02:
                g.add(Arc(radius=0.38, start_angle=0, angle=th % TAU, arc_center=C0, stroke_color=AMBER,
                          stroke_width=3, stroke_opacity=arc_f))
            return g
        self.add(always_redraw(live))
        self.reveal(MathTex(r"\theta", font_size=30, color=AMBER).move_to(C0 + RIGHT * 0.3 + DOWN * 0.3), 2.4)

        # readouts
        def ro(sym, col, fn, y, st):
            lab = MathTex(sym, "=", font_size=34, color=col)
            num = DecimalNumber(0, num_decimal_places=2, include_sign=True, font_size=34, color=col)
            g = VGroup(lab, num)
            def upd(m):
                num.set_value(fn(t.get_value()))
                lab.move_to([0.3, y, 0], aligned_edge=LEFT); num.next_to(lab, RIGHT, buff=0.12)
                ff = self.k(st); lab.set_opacity(ff); num.set_opacity(ff)
            g.add_updater(upd); upd(g); self.add(g)
        ro(r"\cos\theta", CYAN, lambda tt: np.cos(ang(tt)), -1.45, 3.6)
        ro(r"\sin\theta", PINK, lambda tt: np.sin(ang(tt)), -2.05, 4.1)

        leg = VGroup(
            VGroup(Line(ORIGIN, RIGHT * 0.4, stroke_color=CYAN, stroke_width=6), T("cos = across", size=17, color=CYAN)).arrange(RIGHT, buff=0.12),
            VGroup(Line(ORIGIN, RIGHT * 0.4, stroke_color=PINK, stroke_width=6), T("sin = up", size=17, color=PINK)).arrange(RIGHT, buff=0.12),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.18).move_to([-2.25, -1.75, 0])
        self.reveal(leg[0], 3.6); self.reveal(leg[1], 4.1)
        self.reveal(T("the sine wave", size=17, color=PINK).move_to([X0 + W / 2, C0[1] + RAD + 0.4, 0]), 5.2)

        ident = MathTex(r"\sin^2\theta", "+", r"\cos^2\theta", "=", "1", font_size=46, color=WHITE)
        ident[0].set_color(PINK); ident[2].set_color(CYAN); ident[4].set_color(GREEN)
        ident.move_to([0, -3.1, 0])
        self.reveal(ident, 7.0)
