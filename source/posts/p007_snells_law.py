import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template import *

O = np.array([0, 0.55, 0])          # point where light hits the water
N1, N2 = 1.00, 1.33
RAY = 2.5                           # drawn ray length
D = 19.0


def th1(t):
    # fixed while the scene builds, then sweeps 40° -> 68° -> 18° -> 40°
    if t < 8.5:
        return 40.0
    return 40.0 + 26.0 * np.sin(TAU * (t - 8.5) / 9.0) * smooth01((t - 8.5) / 0.8)


def th2(a1):
    return np.rad2deg(np.arcsin(N1 / N2 * np.sin(np.deg2rad(a1))))


def dirs(t):
    a1 = np.deg2rad(th1(t)); a2 = np.deg2rad(th2(th1(t)))
    inc_from = O + RAY * np.array([-np.sin(a1), np.cos(a1), 0])
    ref_to = O + RAY * np.array([np.sin(a1), np.cos(a1), 0])
    refr_to = O + RAY * np.array([np.sin(a2), -np.cos(a2), 0])
    return inc_from, ref_to, refr_to


class P007SnellsLaw(WonderLoop):
    SUBJECT = "Physics"
    TOPIC = "Snell's Law"
    DURATION = D
    HOOK = ("Light slows down when it enters water, so it bends. That's why a straw looks broken in a glass. "
            "Snell's Law predicts the exact angle every single time.")

    def build(self):
        t = self.t

        # 1 air / water
        water = Rectangle(width=8.2, height=O[1] + 2.25, stroke_width=0, fill_color=CYAN, fill_opacity=0.09)
        water.move_to([0, (O[1] - 2.25) / 2, 0])
        self.reveal(water, 0.2)
        surf = Line([-4.1, O[1], 0], [4.1, O[1], 0], stroke_color=CYAN, stroke_width=3)
        self.draw(surf, 0.2, 0.9)
        self.reveal(T("air", size=20, weight=MEDIUM, opacity=0.8).move_to([-3.2, O[1] + 0.35, 0]), 0.9)
        self.reveal(T("water", size=20, weight=MEDIUM, color=CYAN).move_to([-3.1, O[1] - 0.35, 0]), 0.9)

        # 2 normal
        normal = DashedLine(O + UP * 2.45, O + DOWN * 2.6, dash_length=0.08, stroke_color=WHITE,
                            stroke_width=1.8, stroke_opacity=0.5)
        self.draw(normal, 1.3, 0.8)
        self.reveal(T("normal", size=16, opacity=0.55).move_to(O + UP * 2.3 + RIGHT * 0.5), 1.7)

        # 3 rays (live) : incident, refracted, weak reflection
        def rays():
            tt = t.get_value(); f = self.kf()
            inc_from, ref_to, refr_to = dirs(tt)
            g = VGroup()
            a = stage(tt, 2.2, 0.9)
            if a > 1e-3:
                inc = Line(inc_from, inc_from + (O - inc_from) * a, stroke_color=AMBER, stroke_width=5)
                g.add(inc.copy().set_stroke(AMBER, 14, opacity=0.18 * f), inc.set_stroke(opacity=f))
            b = stage(tt, 3.1, 0.9)
            if b > 1e-3:
                rf = Line(O, O + (refr_to - O) * b, stroke_color=AMBER, stroke_width=5)
                g.add(rf.copy().set_stroke(AMBER, 14, opacity=0.18 * f), rf.set_stroke(opacity=f))
            c = stage(tt, 4.0, 0.9)
            if c > 1e-3:
                g.add(Line(O, O + (ref_to - O) * c, stroke_color=AMBER, stroke_width=2.5,
                           stroke_opacity=0.28 * f))
            # light pulses travelling along the ray
            if tt > 4.0:
                for i in range(5):
                    s = ((i / 5) + (tt - 4.0) / 2.0) % 1
                    p = inc_from + (O - inc_from) * (s * 2) if s < 0.5 else O + (refr_to - O) * ((s - 0.5) * 2)
                    g.add(Dot(p, radius=0.06, color=WHITE).set_opacity(0.9 * f * stage(tt, 4.0)))
            return g
        self.add(always_redraw(rays))

        # 4 angles
        def angles():
            tt = t.get_value()
            a1 = np.deg2rad(th1(tt)); a2 = np.deg2rad(th2(th1(tt)))
            f1 = self.k(4.8); f2 = self.k(5.5)
            g = VGroup()
            if f1 > 1e-3:
                arc1 = Arc(radius=0.75, start_angle=PI / 2, angle=a1, arc_center=O, stroke_color=CYAN, stroke_width=4)
                l1 = MathTex(r"\theta_1", font_size=34, color=CYAN).move_to(O + 1.08 * np.array([-np.sin(a1 / 2), np.cos(a1 / 2), 0]))
                g.add(arc1.set_stroke(opacity=f1), l1.set_opacity(f1))
            if f2 > 1e-3:
                arc2 = Arc(radius=0.75, start_angle=-PI / 2, angle=a2, arc_center=O, stroke_color=PINK, stroke_width=4)
                l2 = MathTex(r"\theta_2", font_size=34, color=PINK).move_to(O + 1.08 * np.array([np.sin(a2 / 2), -np.cos(a2 / 2), 0]))
                g.add(arc2.set_stroke(opacity=f2), l2.set_opacity(f2))
            return g
        self.add(always_redraw(angles))

        # 5 law + live readouts
        law = MathTex(r"n_1", r"\sin\theta_1", "=", r"n_2", r"\sin\theta_2", font_size=44, color=WHITE)
        law[1].set_color(CYAN); law[4].set_color(PINK); law[2].set_color(GREEN)
        law.move_to([0, -2.55, 0])
        self.reveal(law, 6.4)

        def readout(sym, col, fn, x, st):
            lab = MathTex(sym, "=", font_size=32, color=col)
            num = DecimalNumber(fn(0), num_decimal_places=1, unit=r"^\circ", font_size=32, color=col)
            g = VGroup(lab, num)
            def upd(m):
                num.set_value(fn(t.get_value()))
                lab.move_to([x, -3.3, 0], aligned_edge=RIGHT); num.next_to(lab, RIGHT, buff=0.1)
                f = self.k(st); lab.set_opacity(f); num.set_opacity(f)
            g.add_updater(upd); upd(g); self.add(g)
        readout(r"\theta_1", CYAN, th1, -1.3, 7.1)
        readout(r"\theta_2", PINK, lambda tt: th2(th1(tt)), 1.55, 7.1)

        idx = VGroup(MathTex(r"n_1 = 1.00", font_size=26, color=WHITE).move_to([2.95, O[1] + 0.35, 0]),
                     MathTex(r"n_2 = 1.33", font_size=26, color=CYAN).move_to([2.95, O[1] - 0.35, 0]))
        self.reveal(idx, 6.9)
        self.reveal(T("light bends toward the normal as it slows", size=16, opacity=0.6).move_to([0, -1.75, 0]), 7.6)
