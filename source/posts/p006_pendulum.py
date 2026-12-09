import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template import *

PIV = np.array([-1.75, 2.9, 0])
L = 3.05
TH0 = np.deg2rad(32)
PER = 2.2                      # swing period (s)
T_SWING = 2.6                  # swing starts


def theta(t):
    if t < T_SWING:
        return TH0
    return TH0 * np.cos(TAU * (t - T_SWING) / PER)


def omega(t):
    if t < T_SWING:
        return 0.0
    return -TH0 * TAU / PER * np.sin(TAU * (t - T_SWING) / PER)


def bob_pos(t):
    th = theta(t)
    return PIV + L * np.array([np.sin(th), -np.cos(th), 0])


class P006Pendulum(WonderLoop):
    SUBJECT = "Physics"
    TOPIC = "Simple Pendulum"
    DURATION = 19.0
    HOOK = ("A pendulum trades height for speed and back again, forever. Its energy never changes, and "
            "the time for one swing depends only on its length. That's why clocks trusted it for 300 years.")

    def build(self):
        t = self.t

        # 1 pivot + ceiling
        ceil = Line(PIV + LEFT * 0.7, PIV + RIGHT * 0.7, stroke_color=WHITE, stroke_width=4)
        hatch = VGroup(*[Line(PIV + RIGHT * x + UP * 0.02, PIV + RIGHT * (x + 0.14) + UP * 0.16,
                              stroke_color=WHITE, stroke_width=2, stroke_opacity=0.5)
                         for x in np.arange(-0.65, 0.6, 0.18)])
        self.reveal(VGroup(ceil, hatch), 0.2)

        # rest line + swing arc guide
        rest = DashedLine(PIV, PIV + DOWN * (L + 0.35), dash_length=0.07, stroke_color=WHITE,
                          stroke_width=1.5, stroke_opacity=0.35)
        self.draw(rest, 0.9, 0.7)
        arc = Arc(radius=L, start_angle=-PI / 2 - TH0, angle=2 * TH0, arc_center=PIV,
                  stroke_color=WHITE, stroke_width=1.5, stroke_opacity=0.3)
        self.draw(DashedVMobject(arc, num_dashes=26), 1.6, 0.8)

        # 2 string + bob (+ velocity arrow once moving)
        def pend():
            tt = t.get_value(); f = self.kf()
            a = stage(tt, 1.0, 0.8); b = stage(tt, 1.8, 0.6)
            p = bob_pos(tt)
            g = VGroup()
            if a > 0.001:
                s = Line(PIV, PIV + (p - PIV) * a, stroke_color=WHITE, stroke_width=2.5, stroke_opacity=0.9 * f)
                g.add(s)
            if b > 0.001:
                g.add(Dot(p, radius=0.34, color=AMBER).set_opacity(0.15 * b * f),
                      Dot(p, radius=0.2, color=AMBER).set_opacity(b * f))
                w = omega(tt)
                if abs(w) > 0.02:
                    th = theta(tt)
                    tang = np.array([np.cos(th), np.sin(th), 0]) * np.sign(w)
                    ln = 1.25 * abs(w) / (TH0 * TAU / PER)
                    g.add(Arrow(p + tang * 0.2, p + tang * (0.2 + ln), buff=0, stroke_width=4, color=PINK,
                                max_tip_length_to_length_ratio=0.3).set_opacity(stage(tt, 3.6) * f))
            dot = Dot(PIV, radius=0.05, color=WHITE).set_opacity(stage(tt, 0.2) * f)
            g.add(dot)
            return g
        self.add(always_redraw(pend))

        lblL = MathTex("L", font_size=34, color=AMBER).move_to(PIV + L * 0.5 * np.array([np.sin(TH0), -np.cos(TH0), 0]) + RIGHT * 0.3)
        self.reveal(lblL, 2.0)

        # 3 energy bars
        BX = [1.15, 2.25, 3.35]; BY = -1.25; H = 2.6
        names = [("potential", CYAN), ("kinetic", PINK), ("total", GREEN)]
        def pe(tt): return (1 - np.cos(theta(tt))) / (1 - np.cos(TH0))
        def bars():
            tt = t.get_value(); g = VGroup()
            vals = [pe(tt), 1 - pe(tt), 1.0]
            starts = [4.6, 5.3, 6.0]
            for x, v, (nm, c), st in zip(BX, vals, names, starts):
                f = self.k(st)
                if f < 0.001: continue
                g.add(Rectangle(width=0.5, height=H, stroke_color=WHITE, stroke_width=1, stroke_opacity=0.25 * f,
                                fill_opacity=0).move_to([x, BY + H / 2, 0]))
                hh = max(v * H, 0.001)
                g.add(Rectangle(width=0.5, height=hh, stroke_width=0, fill_color=c, fill_opacity=0.9 * f)
                      .move_to([x, BY + hh / 2, 0]))
            return g
        self.add(always_redraw(bars))
        for x, (nm, c), st in zip(BX, names, [4.6, 5.3, 6.0]):
            words = nm.split(" ")
            lab = VGroup(*[T(w, size=15, color=c, weight=MEDIUM) for w in words]).arrange(DOWN, buff=0.06)
            self.reveal(lab.move_to([x, BY - 0.35 - 0.1 * (len(words) - 1), 0]), st)
        self.reveal(T("energy", size=18, opacity=0.6).move_to([BX[1], BY + H + 0.35, 0]), 4.6)

        # 4 formula
        f1 = MathTex(r"T", "=", r"2\pi", r"\sqrt{\dfrac{L}{g}}", font_size=46, color=WHITE)
        f1[0].set_color(GREEN); f1[3].set_color(AMBER)
        f1.move_to([-1.75, -2.35, 0])
        self.reveal(f1, 7.2)
        note = T("time for one swing depends only on length", size=17, opacity=0.65).move_to([0, -3.35, 0])
        self.reveal(note, 7.9)
        legend_v = VGroup(Arrow(ORIGIN, RIGHT * 0.45, buff=0, stroke_width=4, color=PINK,
                                max_tip_length_to_length_ratio=0.35), T("speed", size=16, color=PINK))
        legend_v.arrange(RIGHT, buff=0.1).move_to([-1.75, -1.05, 0])
        self.reveal(legend_v, 3.6)
