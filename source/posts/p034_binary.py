import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template import *

BITS = 8
XS = np.linspace(-2.9, 2.9, BITS)
Y = 0.95
T_SLOW, SLOW_N, SLOW_DT = 3.2, 16, 0.42
T_FAST, FAST = T_SLOW + SLOW_N * SLOW_DT + 0.5, 3.0
D = 18.0


def value(t):
    if t < T_SLOW: return 0
    if t < T_SLOW + SLOW_N * SLOW_DT:
        return int((t - T_SLOW) / SLOW_DT)
    if t < T_FAST: return 15
    a = smooth01((t - T_FAST) / FAST)
    return int(15 + a * (255 - 15))


class P034Binary(WonderLoop):
    SUBJECT = "Maths"
    TOPIC = "Binary Numbers"
    DURATION = D
    HOOK = ("Every photo, song and message on your phone is stored with just two symbols: 0 and 1. Eight "
            "switches, each worth double the last, can count from 0 to 255.")

    def build(self):
        t = self.t
        for i, x in enumerate(XS):
            pv = 2 ** (BITS - 1 - i)
            self.reveal(MathTex(str(pv), font_size=30, color=AMBER).move_to([x, Y + 0.85, 0]), 0.4 + 0.12 * i)
            self.reveal(Circle(radius=0.3, stroke_color=WHITE, stroke_width=2, stroke_opacity=0.5).move_to([x, Y, 0]), 0.3 + 0.1 * i)
        self.reveal(T("each switch is worth double the one to its right", size=16, color=AMBER).move_to([0, Y + 1.5, 0]), 1.6)

        def bulbs():
            tt = t.get_value(); fk = self.k(2.4); v = value(tt); g = VGroup()
            for i, x in enumerate(XS):
                on = (v >> (BITS - 1 - i)) & 1
                if on:
                    g.add(Dot([x, Y, 0], radius=0.5, color=GREEN).set_opacity(0.15 * fk), Dot([x, Y, 0], radius=0.27, color=GREEN).set_opacity(fk))
                g.add(MathTex(str(on), font_size=40, color=GREEN if on else WHITE).set_opacity(fk * (1 if on else 0.4)).move_to([x, Y - 0.7, 0]))
            return g
        self.add(always_redraw(bulbs))

        def decimal():
            tt = t.get_value(); fk = self.k(2.8); v = value(tt)
            parts = [str(2 ** (BITS - 1 - i)) for i in range(BITS) if (v >> (BITS - 1 - i)) & 1]
            s = " + ".join(parts) if parts else "0"
            big = VGroup(T("decimal", size=16, opacity=0.6), Integer(v, font_size=64, color=WHITE)).arrange(DOWN, buff=0.1).move_to([0, -1.2, 0])
            sums = MathTex(s + f" = {v}", font_size=30, color=AMBER).move_to([0, -2.25, 0])
            if sums.width > 7.2: sums.scale_to_fit_width(7.2)
            return VGroup(big, sums).set_opacity(fk)
        self.add(always_redraw(decimal))

        leg = legend((GREEN, "on = 1"), (WHITE, "off = 0"), size=16).move_to([0, -2.95, 0])
        self.reveal(leg, 2.4)
        self.reveal(T("8 switches = 256 values: 0 to 255", size=17, color=GREEN, weight=MEDIUM).move_to([0, -3.5, 0]), T_FAST + FAST + 0.3)
