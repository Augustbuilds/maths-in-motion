import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template2 import *

YT, YB, YM = 2.25, 0.25, 1.25            # top rail, bottom rail, load height
XB, XL, XR = -3.3, -1.0, 1.8             # battery, left leg, right leg
PX0, PX1, PY, PA = -3.6, 3.7, -1.55, 0.85
SQ0, SQ1 = 0.8, 10.9                     # square-wave era
HALF = 2.2                               # half period of the slow square wave
PW0, PW1 = 11.2, 20.0                    # PWM drawing window
TREF = 4.4; TCAR = 0.2


def square(t):
    return 1 if int((t - SQ0) // HALF) % 2 == 0 else -1


def ref(t):
    return np.sin(2 * np.pi * (t - PW0) / TREF)


def carrier(t):
    f = ((t - PW0) / TCAR) % 1.0
    return 4 * abs(f - 0.5) - 1


def pwm(t):
    return 1 if ref(t) > carrier(t) else -1


def state(t):
    if t < SQ0:
        return 0
    if t < 11.0:
        return square(t)
    return pwm(t)


def plot_x(t, t0, t1):
    return PX0 + (t - t0) / (t1 - t0) * (PX1 - PX0)


def switch(x, y0, y1, closed, label, a):
    """switch on a vertical leg from y0 (top) to y1 (bottom)."""
    gap = 0.22; ym = (y0 + y1) / 2
    col = GREEN if closed else WHITE
    g = VGroup(Line([x, y0, 0], [x, ym + gap, 0], stroke_color=WHITE, stroke_width=3),
               Line([x, ym - gap, 0], [x, y1, 0], stroke_color=WHITE, stroke_width=3),
               Dot([x, ym - gap, 0], radius=0.05, color=col))
    tip = np.array([x, ym + gap]) if closed else np.array([x - 0.32, ym + gap * 0.6])
    g.add(Line([x, ym - gap, 0], [*tip, 0], stroke_color=col, stroke_width=5 if closed else 3))
    g.add(L(label, 16, col, BOLD).move_to([x + 0.42, ym, 0]))
    return fo(g, a)


class P198Inverter(WonderLoop2):
    SUBJECT = "Engineering"
    TOPIC = "Inverter: DC to AC"
    HOOK = ("A battery only pushes current one way, but an electric motor needs it to swing back and forth. The fix is "
            "an inverter: four switches that flip which way the battery is connected. Flip slowly and you get a crude "
            "square wave. Flip thousands of times a second, holding each side for just the right share of time, and "
            "the motor feels a smooth sine wave.")
    CAPS = [("a battery pushes current only one way", WHITE, 0.3, 4.9),
            ("4 switches flip its direction: a crude AC wave", AMBER, 5.0, 10.9),
            ("flip thousands of times a second: a smooth sine", GREEN, 11.0, 99)]
    FACTS = [("EV inverters switch on and off thousands of times a second", WHITE),
             ("change the sine's frequency and the motor changes speed", CYAN),
             ("solar panels need one too: they make DC, homes use AC", AMBER)]

    def build(self):
        t = self.t
        circ = VGroup(Line([XB, YT, 0], [XR, YT, 0], stroke_color=WHITE, stroke_width=3),
                      Line([XB, YB, 0], [XR, YB, 0], stroke_color=WHITE, stroke_width=3),
                      Line([XB, YT, 0], [XB, YM + 0.15, 0], stroke_color=WHITE, stroke_width=3),
                      Line([XB, YM - 0.15, 0], [XB, YB, 0], stroke_color=WHITE, stroke_width=3),
                      Line([XB - 0.4, YM + 0.15, 0], [XB + 0.4, YM + 0.15, 0], stroke_color=WHITE, stroke_width=5),
                      Line([XB - 0.22, YM - 0.15, 0], [XB + 0.22, YM - 0.15, 0], stroke_color=WHITE, stroke_width=8),
                      L("+", 22, GREEN, BOLD).move_to([XB + 0.55, YM + 0.42, 0]),
                      L("battery", 16, WHITE).move_to([XB + 1.1, YM - 0.02, 0]))
        # load (motor winding) between the legs
        xa, xb = XL + 0.6, XR - 0.6
        u = np.linspace(0, 10 * np.pi, 200)
        coil = np.c_[xa + (xb - xa) * u / u[-1] - 0.1 * np.sin(u), YM + 0.2 * np.sin(u) * 0 + 0.2 * (1 - np.cos(u)) / 2 - 0.1, np.zeros_like(u)]
        circ.add(Line([XL, YM, 0], [xa, YM, 0], stroke_color=WHITE, stroke_width=3), Line([xb, YM, 0], [XR, YM, 0], stroke_color=WHITE, stroke_width=3))
        circ.add(VMobject(stroke_color=AMBER, stroke_width=4).set_points_smoothly(coil))
        circ.add(L("motor", 16, AMBER, BOLD).move_to([(xa + xb) / 2, YM - 0.42, 0]))
        self.reveal(circ, 0.1)

        def scene():
            tt = t.get_value(); g = VGroup(); a = stage(tt, 0.2, 0.5)
            s = state(tt)
            g.add(switch(XL, YT, YM, s == 1, "S1", a)); g.add(switch(XL, YM, YB, s == -1, "S2", a))
            g.add(switch(XR, YT, YM, s == -1, "S3", a)); g.add(switch(XR, YM, YB, s == 1, "S4", a))
            # current through the motor: follows the switches (square era) or the smooth average (PWM era)
            cur = s if tt < 11.0 else ref(tt) * stage(tt, 11.2, 0.4)
            if tt >= SQ0 and abs(cur) > 0.05:
                for j in range(5):
                    f = (j / 5 + 0.5 * tt * np.sign(cur)) % 1.0
                    x = XL + 0.15 + (XR - XL - 0.3) * f
                    g.add(Dot([x, YM + 0.28, 0], radius=0.065, color=CYAN).set_opacity(min(1, abs(cur) * 1.5)))
                d = np.sign(cur)
                g.add(Arrow([(XL + XR) / 2 - 0.45 * d, YM + 0.62, 0], [(XL + XR) / 2 + 0.45 * d, YM + 0.62, 0], buff=0, stroke_width=5,
                            color=CYAN, max_tip_length_to_length_ratio=0.3).set_opacity(min(1, abs(cur) * 1.5)))
            # plot frame
            g.add(fo(VGroup(Line([PX0, PY, 0], [PX1, PY, 0], stroke_color=WHITE, stroke_width=1.5, stroke_opacity=0.5),
                            Line([PX0, PY - PA - 0.1, 0], [PX0, PY + PA + 0.1, 0], stroke_color=WHITE, stroke_width=2),
                            L("voltage at the motor", 16, WHITE).move_to([PX0, PY + PA + 0.3, 0], aligned_edge=LEFT)), a))
            # square wave era
            ksq = 1 - stage(tt, 10.9, 0.4)
            if tt > SQ0 and ksq > 1e-3:
                ts = np.arange(SQ0, min(tt, 10.95), 0.01)
                if len(ts) > 1:
                    pts = [[plot_x(x, SQ0, 10.95), PY + PA * square(x), 0] for x in ts]
                    g.add(VMobject(stroke_color=AMBER, stroke_width=4, stroke_opacity=ksq).set_points_as_corners(pts))
            # PWM era
            if tt > PW0:
                ts = np.arange(PW0, min(tt, PW1), 0.004)
                if len(ts) > 1:
                    pts = [[plot_x(x, PW0, PW1), PY + PA * pwm(x), 0] for x in ts]
                    g.add(VMobject(stroke_color=CYAN, stroke_width=1.6, stroke_opacity=0.55).set_points_as_corners(pts))
                    kr = stage(tt, 12.0, 0.6)
                    pr = [[plot_x(x, PW0, PW1), PY + PA * ref(x), 0] for x in ts[::5]]
                    if len(pr) > 1:
                        g.add(VMobject(stroke_color=GREEN, stroke_width=6, stroke_opacity=kr).set_points_smoothly(pr))
                g.add(fo(VGroup(VGroup(Line(ORIGIN, RIGHT * 0.35, stroke_color=CYAN, stroke_width=3), L("fast switching", 15, CYAN)).arrange(RIGHT, buff=0.1),
                                VGroup(Line(ORIGIN, RIGHT * 0.35, stroke_color=GREEN, stroke_width=6), L("what the motor feels", 15, GREEN, BOLD)).arrange(RIGHT, buff=0.1))
                         .arrange(RIGHT, buff=0.4).move_to([0.6, PY - PA - 0.35, 0]), stage(tt, 12.4, 0.5)))
            ksl = stage(tt, 1.0, 0.4) * (1 - stage(tt, 10.9, 0.4))
            g.add(fo(L("square wave", 15, AMBER).move_to([PX1 - 0.7, PY + PA + 0.3, 0]), ksl * stage(tt, 5.0, 0.5)))
            return g
        self.add(fast_redraw(scene))
