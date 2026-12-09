import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template import *

X0, X1 = -3.3, 3.4
YC, AMP = 1.05, 1.45
NSAMP = 22
LEVELS = 8          # 3 bits
T_WAVE, T_SAMP, T_Q, T_BITS, T_REC = 0.8, 3.4, 6.4, 8.8, 11.0
D = 19.0


def wave(x):
    u = (x - X0) / (X1 - X0)
    return 0.62 * np.sin(TAU * 1.6 * u) + 0.3 * np.sin(TAU * 3.7 * u + 0.8)


XS = np.linspace(X0 + 0.15, X1 - 0.15, NSAMP)
VALS = wave(XS)
QL = np.round((VALS + 1) / 2 * (LEVELS - 1)).astype(int)
QV = QL / (LEVELS - 1) * 2 - 1


def Y(v): return YC + AMP * v


class P080DigitalSound(WonderLoop):
    SUBJECT = "Technology"
    TOPIC = "Digital Sound"
    DURATION = D
    HOOK = ("How does a song become 0s and 1s? Measure the sound wave thousands of times a second, round each "
            "measurement to a level, and write that level in binary. A CD does it 44,100 times every second.")

    def build(self):
        t = self.t
        levels = VGroup(*[DashedLine([X0, Y(l / (LEVELS - 1) * 2 - 1), 0], [X1, Y(l / (LEVELS - 1) * 2 - 1), 0], dash_length=0.05,
                                     stroke_color=WHITE, stroke_width=1, stroke_opacity=0.18) for l in range(LEVELS)])
        self.reveal(levels, T_Q - 0.4)
        for l in range(LEVELS):
            self.reveal(T(format(l, "03b"), size=12, color=AMBER).move_to([X0 - 0.35, Y(l / (LEVELS - 1) * 2 - 1), 0]), T_Q)
        xs = np.linspace(X0, X1, 400)
        curve = VMobject(stroke_color=GREEN, stroke_width=4).set_points_smoothly([[x, Y(wave(x)), 0] for x in xs])
        self.draw(VGroup(curve.copy().set_stroke(GREEN, 12, opacity=0.16), curve), T_WAVE, 1.6)
        self.reveal(T("sound wave (air pressure over time)", size=15, color=GREEN).move_to([0, YC + AMP + 0.45, 0]), T_WAVE + 0.8)

        def samples():
            tt = t.get_value(); fk = self.kf(); g = VGroup()
            q = stage(tt, T_Q, 1.2)
            for i, (x, v, qv) in enumerate(zip(XS, VALS, QV)):
                a = stage(tt, T_SAMP + 0.07 * i, 0.3)
                if a < 1e-3: continue
                y = Y(v + (qv - v) * q)
                g.add(Line([x, YC, 0], [x, y, 0], stroke_color=CYAN, stroke_width=2, stroke_opacity=0.6 * a * fk), Dot([x, y, 0], radius=0.07, color=CYAN).set_opacity(a * fk))
            r = stage(tt, T_REC, 1.0)
            if r > 1e-3:
                pts = []
                for i, x in enumerate(XS):
                    w = (XS[1] - XS[0]) / 2
                    pts += [[x - w, Y(QV[i]), 0], [x + w, Y(QV[i]), 0]]
                st = VMobject(stroke_color=PINK, stroke_width=3.5).set_points_as_corners(pts)
                ref = st.copy(); st.pointwise_become_partial(ref, 0, r)
                g.add(st.set_stroke(opacity=fk))
            return g
        self.add(always_redraw(samples))

        def bits():
            tt = t.get_value(); fk = self.kf(); g = VGroup()
            b = stage(tt, T_BITS, 0.6)
            if b < 1e-3: return g
            n = int(np.clip((tt - T_BITS) / 0.12, 0, NSAMP))
            s = " ".join(format(QL[i], "03b") for i in range(n))
            txt = T(s, size=14, color=AMBER)
            if txt.width > 7.2: txt.scale_to_fit_width(7.2)
            return g.add(txt.move_to([0, -1.25, 0]).set_opacity(fk * b))
        self.add(always_redraw(bits))
        self.reveal(legend((CYAN, "1 · sample"), (AMBER, "2 · round to binary"), (PINK, "3 · play it back"), size=13, buff=0.3).move_to([0, -2.0, 0]), T_SAMP)
        self.reveal(T("CD quality: 44,100 samples per second · 65,536 levels", size=16, color=GREEN).move_to([0, -2.75, 0]), T_REC + 1.2)
        self.reveal(T("more samples + more levels → closer to the real sound", size=15, opacity=0.6).move_to([0, -3.35, 0]), T_REC + 1.7)
