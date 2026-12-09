import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template2 import *

X0, X1 = -3.7, 2.0
NS = 220
U = np.linspace(0, 1, NS); XS = X0 + (X1 - X0) * U
SIGNAL = 1.0 * np.exp(-((U - 0.45) / 0.022) ** 2) - 0.45 * np.exp(-((U - 0.5) / 0.05) ** 2)
NTR = 256; SIG = 0.75
rng = np.random.default_rng(9)
raw = rng.normal(0, 1, (NTR, NS + 4))
NOISE = (raw[:, :-4] + raw[:, 1:-3] + raw[:, 2:-2] + raw[:, 3:-1] + raw[:, 4:]) / np.sqrt(5) * SIG     # slightly smooth noise
TRIALS = SIGNAL[None, :] + NOISE
CUM = np.cumsum(TRIALS, 0)
A = 0.32
Y_ONE, Y_STACK, Y_AVG = 1.75, 0.05, -1.85


def ntrials(t):
    if t < 5.2:
        return 1
    if t < 10.8:
        return int(round(16 ** ((t - 5.2) / 5.6)))
    if t < 11.2:
        return 16
    return int(round(16 * 16 ** min(1, (t - 11.2) / 12.0)))


def trace(y, ys, col, w, op, a=A):
    return VMobject(stroke_color=col, stroke_width=w, stroke_opacity=op).set_points_as_corners(np.c_[XS, y + a * ys, np.zeros(NS)])


class P209SignalAveraging(WonderLoop2):
    SUBJECT = "Maths"
    TOPIC = "Signal Averaging"
    HOOK = ("How do you hear one tiny signal, like a single neuron firing, through a roar of electrical noise? Record it "
            "again and again, and average. The signal is the same every time, so it stays; the noise is random, so it "
            "cancels. Average N recordings and the noise shrinks by the square root of N.")
    CAPS = [("one recording: the signal is buried in noise", WHITE, 0.3, 5.1),
            ("repeat it and line the recordings up", AMBER, 5.2, 11.0),
            ("average them: noise cancels, the signal stays", GREEN, 11.1, 99)]
    FACTS = [("noise shrinks with the square root of the number of tries", WHITE),
             ("100 recordings cut the noise 10 times", AMBER),
             ("brain-computer chips and radio telescopes use this", CYAN)]

    def build(self):
        t = self.t
        self.reveal(VGroup(L("one recording", 16, WHITE).move_to([X0 + 0.75, Y_ONE + 0.72, 0]),
                           Line([X0, Y_ONE, 0], [X1, Y_ONE, 0], stroke_color=WHITE, stroke_width=1, stroke_opacity=0.25)), 0.1)

        def scene():
            tt = t.get_value(); g = VGroup(); n = ntrials(tt)
            # first recording, drawn in
            k1 = stage(tt, 0.3, 0.4)
            m = max(2, int(NS * min(1, (tt - 0.3) / 2.2))) if tt > 0.3 else 2
            g.add(VMobject(stroke_color=PINK, stroke_width=3, stroke_opacity=k1).set_points_as_corners(np.c_[XS[:m], Y_ONE + A * TRIALS[0, :m], np.zeros(m)]))
            # stack of recordings
            ks = stage(tt, 5.2, 0.5)
            if ks > 1e-3:
                g.add(Line([X0, Y_STACK, 0], [X1, Y_STACK, 0], stroke_color=WHITE, stroke_width=1, stroke_opacity=0.25 * ks))
                shown = min(n, 40)
                for i in range(shown):
                    g.add(trace(Y_STACK, TRIALS[i], PINK, 1.5, ks * max(0.08, 0.6 / np.sqrt(shown))))
                g.add(fo(L("recordings stacked", 16, WHITE).move_to([X0 + 0.95, Y_STACK + 0.72, 0]), ks))
            # average
            ka = stage(tt, 11.1, 0.5)
            if ka > 1e-3:
                g.add(DashedLine([X0, Y_AVG, 0], [X1, Y_AVG, 0], stroke_color=WHITE, stroke_width=1, stroke_opacity=0.25 * ka))
                g.add(trace(Y_AVG, CUM[n - 1] / n, GREEN, 4, ka, 0.6))
                g.add(fo(L("average", 16, GREEN, BOLD).move_to([X0 + 0.5, Y_AVG + 0.72, 0]), ka))
                kt = stage(tt, 20.0, 0.8)
                g.add(VMobject(stroke_color=WHITE, stroke_width=2.5, stroke_opacity=0.7 * kt).set_points_as_corners(np.c_[XS, Y_AVG + 0.6 * SIGNAL, np.zeros(NS)]).shift(DOWN * 0.0))
                g.add(fo(L("the real signal", 15, WHITE).move_to([XS[int(NS * 0.62)] + 0.6, Y_AVG + 0.55, 0]), kt))
            # readouts
            kr = stage(tt, 5.2, 0.5)
            g.add(fo(VGroup(L("recordings", 16, WHITE), L(f"{n}", 30, AMBER, BOLD)).arrange(DOWN, buff=0.08).move_to([3.05, 1.2, 0]), kr))
            noise = 1 / np.sqrt(n)
            g.add(fo(VGroup(L("noise", 16, PINK), L(f"÷ {np.sqrt(n):.0f}" if n > 1 else "× 1", 24, PINK, BOLD)).arrange(DOWN, buff=0.08).move_to([3.05, -0.2, 0]), kr))
            bh = 1.5 * noise
            g.add(fo(Rectangle(width=0.45, height=1.5, stroke_color=WHITE, stroke_width=1.5, stroke_opacity=0.5).move_to([3.05, -1.85, 0]), kr))
            g.add(Rectangle(width=0.35, height=max(bh, 0.02), stroke_width=0).set_fill(PINK, 0.85 * kr).move_to([3.05, -2.6 + 0.05 + max(bh, 0.02) / 2, 0]))
            g.add(fo(M(r"\div \sqrt{N}", 30, WHITE).move_to([3.05, -2.95, 0]).set_opacity(0), 0))
            return g
        self.add(fast_redraw(scene))
