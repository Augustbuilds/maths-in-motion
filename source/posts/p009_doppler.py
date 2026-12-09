import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template import *

C = 0.85            # wave speed (units/s)
V = 0.32            # source speed once moving (about half the wave speed)
T_EMIT = 0.45       # one crest every 0.45 s
T_ON = 1.0          # source appears / starts emitting
T_MOVE = 4.2        # source starts moving
Y0 = 0.55
X_START = -2.0
D = 17.0


def src_x(t):
    if t < T_MOVE:
        return X_START
    return X_START + V * (t - T_MOVE)


def motion(t):
    return smooth01((t - T_MOVE) / 0.6)


class P009Doppler(WonderLoop):
    SUBJECT = "Physics"
    TOPIC = "Doppler Effect"
    DURATION = D
    HOOK = ("An ambulance sounds higher as it comes toward you and lower as it drives away. The siren never "
            "changes; the waves get squeezed in front and stretched behind. That's the Doppler effect.")

    def build(self):
        t = self.t

        # rings: crest emitted at te sits at the source position of that moment, radius C*(t-te)
        def rings():
            tt = t.get_value(); f = self.kf()
            g = VGroup()
            m = motion(tt)
            n = int((tt - T_ON) / T_EMIT) + 1 if tt > T_ON else 0
            for i in range(n):
                te = T_ON + i * T_EMIT
                r = C * (tt - te)
                if r < 0.02 or r > 5.2:
                    continue
                cx = src_x(te)
                op = (1 - r / 5.2) ** 1.2 * f
                me = motion(te)  # colour by whether the source was moving when this crest left
                front = interpolate_color(ManimColor(WHITE), ManimColor(CYAN), me)
                back = interpolate_color(ManimColor(WHITE), ManimColor(PINK), me)
                g.add(Arc(radius=r, start_angle=-PI / 2, angle=PI, arc_center=[cx, Y0, 0],
                          stroke_color=front, stroke_width=2.6, stroke_opacity=op))
                g.add(Arc(radius=r, start_angle=PI / 2, angle=PI, arc_center=[cx, Y0, 0],
                          stroke_color=back, stroke_width=2.6, stroke_opacity=op))
            return g
        self.add(always_redraw(rings))

        # source
        def source():
            tt = t.get_value(); f = self.k(0.3, 0.6)
            p = np.array([src_x(tt), Y0, 0])
            g = VGroup(Dot(p, radius=0.28, color=AMBER).set_opacity(0.18 * f), Dot(p, radius=0.15, color=AMBER).set_opacity(f))
            g.add(T("sound source", size=17, color=AMBER).move_to(p + DOWN * 0.5).set_opacity(stage(tt, 0.5) * self.kf()))
            if motion(tt) > 0.01:
                g.add(Arrow(p + RIGHT * 0.22, p + RIGHT * 0.85, buff=0, stroke_width=4, color=AMBER,
                            max_tip_length_to_length_ratio=0.3).set_opacity(motion(tt) * f))
            return g
        self.add(always_redraw(source))

        # state caption (changes when it starts moving)
        def state():
            tt = t.get_value(); f = self.kf()
            a = stage(tt, 1.6) * (1 - stage(tt, T_MOVE, 0.5))
            b = stage(tt, T_MOVE + 0.5)
            g = VGroup(T("standing still: waves spread evenly", size=18, opacity=0.75).set_opacity(0.75 * a * f),
                       T("moving: squeezed ahead, stretched behind", size=18, opacity=0.75).set_opacity(0.75 * b * f))
            for x in g: x.move_to([0, 3.05, 0])
            return g
        self.add(always_redraw(state))

        # listeners
        def ear(col, x, label, st):
            g = VGroup(Dot([x, Y0, 0], radius=0.11, color=col), T(label, size=17, color=col, weight=MEDIUM)
                       .move_to([x - np.sign(x) * 0.55, Y0 + 0.45, 0]))
            return self.reveal(g, st)
        ear(CYAN, 3.45, "higher pitch", 7.2)
        ear(PINK, -3.45, "lower pitch", 7.8)

        # labels + formula
        self.reveal(legend((CYAN, "short waves ahead"), (PINK, "long waves behind"), size=17), 8.6).move_to([0, -2.3, 0])
        eq = MathTex(r"f_{\text{heard}}", "=", r"f", r"\,\dfrac{c}{c \mp v}", font_size=40, color=WHITE)
        eq[0].set_color(GREEN); eq[3].set_color(AMBER)
        eq.move_to([0, -3.15, 0])
        self.reveal(eq, 9.4)
