import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template import *

CC = np.array([0, -1.45, 0]); RCR = 0.55; LROD = 1.75
HEAD = 1.55; HW = 0.72; PH = 0.7
T_RUN, RUN = 4.2, 12.6
D = 18.5
STROKES = [("intake", CYAN, "suck"), ("compression", GREEN, "squeeze"), ("power", AMBER, "bang"), ("exhaust", PINK, "blow")]


def theta(t):
    return 4 * PI * np.clip((t - T_RUN) / RUN, 0, 1)        # two full cycles (720° each)


def pin_y(th):
    return CC[1] + RCR * np.cos(th) + np.sqrt(LROD ** 2 - (RCR * np.sin(th)) ** 2)


def stroke(th):
    return int((np.degrees(th) % 720) // 180)


def valve_open(th, which):
    d = np.degrees(th) % 720
    if which == 0: return np.sin(np.radians(d)) if d < 180 else 0
    return np.sin(np.radians(d - 540)) if d >= 540 else 0


class P098Engine(WonderLoop):
    SUBJECT = "Engineering"
    TOPIC = "Four-Stroke Engine"
    DURATION = D
    HOOK = ("Inside almost every car engine, the same four beats repeat thousands of times a minute: suck in air and "
            "fuel, squeeze it, ignite it with a spark, blow out the exhaust. Suck, squeeze, bang, blow.")

    def build(self):
        t = self.t
        H2 = HEAD + 0.35
        walls = VGroup(Line([-HW, HEAD, 0], [-HW, -0.35, 0]), Line([HW, HEAD, 0], [HW, -0.35, 0]),
                       Line([-1.9, HEAD, 0], [-0.55, HEAD, 0]), Line([-0.25, HEAD, 0], [0.25, HEAD, 0]), Line([0.55, HEAD, 0], [1.9, HEAD, 0]),
                       Line([-1.9, H2, 0], [-0.25, H2, 0]), Line([0.25, H2, 0], [1.9, H2, 0]),
                       Line([-0.25, H2, 0], [-0.25, HEAD, 0]), Line([0.25, H2, 0], [0.25, HEAD, 0])).set_stroke(WHITE, 3)
        self.draw(walls, 0.3, 1.0)
        self.reveal(T("cylinder", size=13, opacity=0.6).move_to([-HW - 0.55, 0.2, 0]), 0.9)
        self.reveal(T("air + fuel in", size=14, color=CYAN).move_to([-1.55, HEAD + 0.62, 0]), 1.8)
        self.reveal(T("exhaust out", size=14, color=PINK).move_to([1.55, HEAD + 0.62, 0]), 2.0)

        def gas():
            tt = t.get_value(); fk = self.k(T_RUN - 0.2); th = theta(tt); g = VGroup()
            top = pin_y(th) + 0.5
            if tt < T_RUN: return g
            k = stroke(th); d = np.degrees(th) % 180 / 180
            if k == 0: c, o = CYAN, 0.12 + 0.25 * d
            elif k == 1: c, o = CYAN, 0.37 + 0.3 * d
            elif k == 2: c, o = (interpolate_color(ManimColor(AMBER), ManimColor(PINK), d), 0.75 - 0.45 * d)
            else: c, o = WHITE, 0.22 * (1 - d)
            r = Rectangle(width=2 * HW - 0.06, height=max(HEAD - top, 0.01), stroke_width=0).set_fill(c, o * fk)
            g.add(r.move_to([0, (HEAD + top) / 2, 0]))
            return g
        self.add(always_redraw(gas))

        def flash():
            tt = t.get_value(); fk = self.kf(); th = theta(tt); g = VGroup()
            d = np.degrees(th) % 720
            if tt > T_RUN and 355 <= d < 400:
                a = 1 - (d - 355) / 45
                g.add(Star(n=8, outer_radius=0.32 * (0.6 + a), inner_radius=0.12, color=AMBER).set_fill(AMBER, 0.9 * a * fk).set_stroke(width=0).move_to([0, HEAD - 0.15, 0]))
            return g
        self.add(always_redraw(flash))

        plug = VGroup(Rectangle(width=0.16, height=0.42, stroke_color=WHITE, stroke_width=2.5).move_to([0, HEAD + 0.23, 0]),
                      Line([0, HEAD + 0.44, 0], [0, HEAD + 0.62, 0], stroke_color=WHITE, stroke_width=3))
        self.reveal(plug, 1.2)
        self.reveal(T("spark plug", size=13, color=AMBER).move_to([0, HEAD + 0.85, 0]), 1.4)

        def valves():
            tt = t.get_value(); fk = self.k(1.0); th = theta(tt); g = VGroup()
            for which, x in ((0, -0.4), (1, 0.4)):
                o = valve_open(th, which) * 0.2 if tt > T_RUN else 0
                y = HEAD - o
                c = CYAN if which == 0 else PINK
                g.add(Line([x, y + 0.02, 0], [x, HEAD + 0.55, 0], stroke_color=c, stroke_width=3),
                      Line([x - 0.15, y, 0], [x + 0.15, y, 0], stroke_color=c, stroke_width=6))
            return fade_group(g, fk)
        self.add(always_redraw(valves))

        def flow():
            tt = t.get_value(); fk = self.kf(); th = theta(tt); g = VGroup()
            if tt < T_RUN: return g
            for which, c, sgn in ((0, CYAN, 1), (1, WHITE, -1)):
                o = valve_open(th, which)
                if o <= 0.05: continue
                for k in range(7):
                    u = ((tt * 1.6 + k / 7) % 1)
                    x = (-1.9 + 1.5 * u) if which == 0 else (0.4 + 1.5 * u)
                    g.add(Dot([x, HEAD + 0.17, 0], radius=0.04, color=c).set_opacity(0.8 * o * fk))
            return g
        self.add(always_redraw(flow))

        def mech():
            tt = t.get_value(); fk = self.k(0.6); th = theta(tt); g = VGroup()
            py = pin_y(th); cp = CC + RCR * np.array([np.sin(th), np.cos(th), 0])
            piston = RoundedRectangle(corner_radius=0.05, width=2 * HW - 0.08, height=PH, stroke_color=WHITE, stroke_width=3).set_fill(BLACK, 1).move_to([0, py + 0.5 - PH / 2, 0])
            rings = VGroup(*[Line([-HW + 0.06, py + 0.36 - 0.1 * k, 0], [HW - 0.06, py + 0.36 - 0.1 * k, 0], stroke_color=WHITE, stroke_width=1.2, stroke_opacity=0.4) for k in range(2)])
            disk = Circle(RCR + 0.28, stroke_color=WHITE, stroke_width=2, stroke_opacity=0.5).move_to(CC)
            g.add(disk, Dot(CC, radius=0.07, color=WHITE),
                  Line(CC, cp, stroke_color=GREEN, stroke_width=6),
                  Line(cp, [0, py, 0], stroke_color=WHITE, stroke_width=5),
                  piston, rings, Dot([0, py, 0], radius=0.06, color=WHITE), Dot(cp, radius=0.08, color=GREEN))
            return fade_group(g, fk)
        self.add(always_redraw(mech))
        self.reveal(T("piston", size=13, opacity=0.65).move_to([HW + 0.6, 0.7, 0]), 0.9)
        self.reveal(T("crankshaft", size=13, color=GREEN).move_to(CC + RIGHT * 1.45), 1.1)
        self.reveal(T("four beats, one cylinder", size=17, opacity=0.75).move_to([0, 3.07, 0]), 0.7)

        def strokes_row():
            tt = t.get_value(); fk = self.k(T_RUN - 0.6); th = theta(tt); cur = stroke(th) if tt > T_RUN else -1
            row = VGroup()
            for k, (name, c, word) in enumerate(STROKES):
                on = k == cur
                box = RoundedRectangle(corner_radius=0.08, width=1.75, height=0.62, stroke_color=c, stroke_width=3 if on else 1.2,
                                       stroke_opacity=1 if on else 0.35).set_fill(c, 0.18 if on else 0)
                txt = VGroup(T(f"{k + 1}. {name}", size=14, color=c if on else WHITE, opacity=1 if on else 0.55, weight=MEDIUM),
                             T(word, size=12, opacity=0.8 if on else 0.4)).arrange(DOWN, buff=0.04)
                row.add(VGroup(box, txt.move_to(box)))
            return fade_group(row.arrange(RIGHT, buff=0.12).move_to([0, -2.85, 0]), fk)
        self.add(always_redraw(strokes_row))
        self.reveal(T("one power stroke for every two turns of the crankshaft", size=14, opacity=0.6).move_to([0, -3.55, 0]), T_RUN + 3.0)
