import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template2 import *
from space import streaks

EC, ER = np.array([-2.05, -0.85]), 1.3
OR = ER * (6771 / 6371) + 0.18              # orbit drawn a little wider so it reads clearly
CB = np.array([1.75, -0.3]); CW, CH = 2.7, 3.5    # cabin
T_CUT = 5.2


def person(base, op, float_k, tt):
    """stick figure; base = feet position. float_k lifts and tilts it."""
    lift = float_k * (0.35 + 0.08 * np.sin(1.3 * tt))
    tilt = float_k * 0.35 * np.sin(0.7 * tt + 0.5)
    b = np.array(base) + [0, lift]
    R = lambda v: b + np.array([np.cos(tilt) * v[0] - np.sin(tilt) * v[1], np.sin(tilt) * v[0] + np.cos(tilt) * v[1]])
    arm = 0.35 * float_k
    g = VGroup(Circle(0.17, stroke_color=WHITE, stroke_width=4).move_to([*R((0, 1.48)), 0]),
               Line([*R((0, 1.3)), 0], [*R((0, 0.65)), 0], stroke_color=WHITE, stroke_width=5),
               Line([*R((0, 0.65)), 0], [*R((-0.22, 0)), 0], stroke_color=WHITE, stroke_width=5),
               Line([*R((0, 0.65)), 0], [*R((0.22, 0)), 0], stroke_color=WHITE, stroke_width=5),
               Line([*R((0, 1.15)), 0], [*R((-0.38, 0.75 + arm)), 0], stroke_color=WHITE, stroke_width=5),
               Line([*R((0, 1.15)), 0], [*R((0.38, 0.75 + arm)), 0], stroke_color=WHITE, stroke_width=5))
    return fo(g, op)


class P179FreeFall(WonderLoop2):
    SUBJECT = "Physics"
    TOPIC = "Weightlessness Is Free Fall"
    HOOK = ("Astronauts don't float because there's no gravity up there: at the space station's height, gravity is still "
            "about 90% as strong as on the ground. They float because the station and everyone in it are falling together, "
            "all the time. Orbit is a never-ending fall that keeps missing the Earth.")
    CAPS = [("gravity at the space station: still about 90%", WHITE, 0.3, 4.9),
            ("cut the cable: you and the cabin fall together", PINK, 5.0, 9.6),
            ("an orbit is a fall that never ends: you float", GREEN, 9.7, 99)]
    FACTS = [("the space station falls around Earth every 90 minutes", WHITE),
             ("aircraft on steep dives give 20 seconds of floating", CYAN),
             ("'zero-g' should really be called free fall", AMBER)]

    def build(self):
        t = self.t
        self.reveal(VGroup(Circle(ER, stroke_color=CYAN, stroke_width=4).set_fill(CYAN, 0.25).move_to([*EC, 0]),
                           L("Earth", 20, CYAN, BOLD).move_to([*EC, 0])), 0.1)
        self.reveal(DashedVMobject(Circle(OR).move_to([*EC, 0]), num_dashes=50).set_stroke(WHITE, 2, opacity=0.45), 0.3)

        def scene():
            tt = t.get_value(); g = VGroup(); a = stage(tt, 0.1, 0.5)
            # station on its orbit, with its gravity arrow
            th = np.pi / 2 - 0.25 * tt
            S = EC + OR * np.array([np.cos(th), np.sin(th)])
            g.add(fo(VGroup(Rectangle(width=0.36, height=0.12, stroke_width=0).set_fill(WHITE, 1).move_to([*S, 0]),
                            Rectangle(width=0.1, height=0.34, stroke_width=0).set_fill(AMBER, 1).move_to([*(S + [-0.25, 0]), 0]),
                            Rectangle(width=0.1, height=0.34, stroke_width=0).set_fill(AMBER, 1).move_to([*(S + [0.25, 0]), 0])), a))
            d = (EC - S) / np.linalg.norm(EC - S)
            g.add(Arrow([*S, 0], [*(S + d * 0.75), 0], buff=0.1, stroke_width=6, color=PINK, max_tip_length_to_length_ratio=0.3).set_opacity(stage(tt, 0.8, 0.5)))
            g.add(fo(VGroup(L("gravity there", 17, WHITE), L("90%", 30, PINK, BOLD)).arrange(DOWN, buff=0.06).move_to([EC[0], EC[1] + ER + 0.95 + 0.0, 0]).shift(DOWN * 0.0), stage(tt, 1.2, 0.5) * 1.0))
            # the cabin
            falling = tt >= T_CUT
            fk = stage(tt, T_CUT + 0.2, 1.4)
            g.add(streaks(-max(tt - T_CUT, 0) ** 1.4 * 1.6, 1.2, n=12, box=(CB[0] - 1.6, CB[0] + 1.6, -2.9, 2.6), op=0.4 * stage(tt, T_CUT, 0.4), length_k=0.25))
            g.add(fo(Rectangle(width=CW, height=CH, stroke_color=WHITE, stroke_width=4).set_fill(BLACK, 1).move_to([*CB, 0]), a))
            cut = stage(tt, T_CUT - 0.1, 0.2)
            top = CB[1] + CH / 2
            g.add(Line([CB[0], top, 0], [CB[0], 2.65 if not falling else top + 0.35, 0], stroke_color=WHITE, stroke_width=3).set_stroke(opacity=a))
            floor = CB[1] - CH / 2
            g.add(fo(Rectangle(width=0.8, height=0.14, stroke_width=0).set_fill(WHITE, 0.8).move_to([CB[0] - 0.45, floor + 0.07, 0]), a))
            g.add(person((CB[0] - 0.45, floor + 0.14), a, fk, tt))
            apple = np.array([CB[0] + 0.7, floor + 0.12 + fk * (1.1 + 0.12 * np.sin(1.1 * tt))])
            g.add(fo(VGroup(Circle(0.14, stroke_width=0).set_fill(PINK, 1).move_to([*apple, 0])), a))
            kg = "70 kg" if not falling else ("0 kg" if fk > 0.5 else "70 kg")
            g.add(fo(VGroup(L("scale", 16, WHITE), L(kg, 22, GREEN if fk > 0.5 else WHITE, BOLD)).arrange(RIGHT, buff=0.12).move_to([CB[0], floor - 0.35, 0]), a))
            g.add(fo(L("falling!", 22, PINK, BOLD).move_to([CB[0], top + 0.32, 0]).shift(RIGHT * 0.9), stage(tt, T_CUT + 0.3, 0.4) * (1 - stage(tt, 9.6, 0.4))))
            return g
        self.add(fast_redraw(scene))
