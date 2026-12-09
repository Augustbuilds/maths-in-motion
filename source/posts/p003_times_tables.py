import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template import *

P = 240                          # points on the circle
R = 2.32
CENTER = np.array([0, 0.38, 0])
M_LO, M_HI = 2.0, 5.0            # multiplier sweeps 2 -> 5 -> 2 (seamless)
SHAPES = {2: "cardioid  ·  1 cusp", 3: "nephroid  ·  2 cusps", 4: "3 cusps", 5: "4 cusps"}


def mult(t, dur):
    # ease that rests a moment on each whole number
    x = (1 - np.cos(TAU * t / dur)) / 2 * (M_HI - M_LO)       # 0 -> 3 -> 0
    k = np.floor(x); f = x - k
    return M_LO + k + smooth01(np.clip((f - 0.18) / 0.64, 0, 1))


def pt(i):
    a = PI / 2 - TAU * i / P
    return CENTER + R * np.array([np.cos(a), np.sin(a), 0])


class P003TimesTables(WonderLoop):
    SUBJECT = "Maths"
    TOPIC = "Times Tables on a Circle"
    DURATION = 24.0
    HOOK = ("Put 240 dots on a circle and join every number n to 2 × n. A heart appears: the cardioid. "
            "Change the times table and new shapes grow on their own. Hidden inside plain multiplication.")

    def build(self):
        t = self.t
        ring = Circle(radius=R, stroke_color=WHITE, stroke_width=1.5, stroke_opacity=0.3).move_to(CENTER)
        dots = VGroup(*[Dot(pt(i), radius=0.012, color=WHITE).set_opacity(0.5) for i in range(P)])
        cols = [CYAN, PINK, AMBER]

        def chords():
            m = mult(t.get_value(), self.DURATION)
            g = VGroup()
            for i in range(1, P):
                j = (i * m) % P
                a1 = PI / 2 - TAU * i / P; a2 = PI / 2 - TAU * j / P
                p1 = CENTER + R * np.array([np.cos(a1), np.sin(a1), 0])
                p2 = CENTER + R * np.array([np.cos(a2), np.sin(a2), 0])
                s = i / P * 3
                c = interpolate_color(ManimColor(cols[int(s) % 3]), ManimColor(cols[(int(s) + 1) % 3]), s - int(s))
                g.add(Line(p1, p2, stroke_color=c, stroke_width=1.3, stroke_opacity=0.75))
            return g

        # envelope glow in brand green when m is a whole number (the named shape)
        def shape_name():
            m = mult(t.get_value(), self.DURATION)
            k = int(round(m)); on = 1 - smooth01(abs(m - k) / 0.12)
            txt = T(SHAPES.get(k, ""), size=24, weight=MEDIUM, color=GREEN).set_opacity(on)
            return txt.move_to([0, -2.72, 0])

        num = DecimalNumber(2.0, num_decimal_places=2, font_size=44, color=WHITE)
        times = MathTex(r"\times", font_size=44, color=WHITE)
        readout = VGroup(times, num)
        def upd(m):
            num.set_value(mult(t.get_value(), self.DURATION))
            readout.arrange(RIGHT, buff=0.12).move_to([0, -2.2, 0])
        readout.add_updater(upd); upd(readout)

        rule = MathTex(r"n", r"\;\longrightarrow\;", r"m\times n", r"\pmod{240}", font_size=30, color=WHITE)
        rule[0].set_color(CYAN); rule[2].set_color(PINK); rule[3].set_opacity(0.6)
        rule.move_to([0, -3.35, 0])
        cap = T("240 dots on a circle · each line joins n to m × n", size=18, opacity=0.6).move_to([0, 3.05, 0])

        self.add(ring, always_redraw(chords), dots, readout, always_redraw(shape_name), rule, cap)
