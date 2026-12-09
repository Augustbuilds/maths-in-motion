import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template2 import *

SUN = np.array([-0.3, 0.5])
R1, R2 = 1.15, 1.15 * 1.524
YR = 3.0                                    # video seconds per year
W1, W2 = 2 * np.pi / YR, 2 * np.pi / (YR * 1.881)
SYN = 2 * np.pi / (W1 - W2)                 # synodic period in video seconds (~26 months)
T_W1 = 3.0                                  # first window
LEAD = np.radians(44)
TH_E0 = np.pi / 2 - W1 * T_W1
TH_M0 = TH_E0 + LEAD + (W1 - W2) * T_W1
WINDOWS = [T_W1 + k * SYN for k in range(5)]
TX0, TX1, TY = -3.3, 3.3, -2.35              # timeline
TSPAN = 26.0


def angles(t):
    return TH_E0 + W1 * t, TH_M0 + W2 * t


def pos(r, th):
    return SUN + r * np.array([np.cos(th), np.sin(th)])


def tx(t):
    return TX0 + t / TSPAN * (TX1 - TX0)


class P181LaunchWindows(WonderLoop2):
    SUBJECT = "Space"
    TOPIC = "Mars Launch Windows"
    HOOK = ("Why do Mars missions all launch together, roughly every two years? Earth circles the Sun faster than Mars "
            "and laps it every 26 months. The cheap path to Mars only works when Mars is about 44° ahead of Earth, so "
            "that's when the launch window opens, and everyone goes at once.")
    CAPS = [("Earth is faster: it laps Mars every 26 months", WHITE, 0.3, 4.7),
            ("the cheap route opens only when Mars is 44° ahead", AMBER, 4.8, 9.6),
            ("so Mars launch windows come every ~2 years", GREEN, 9.7, 99)]
    FACTS = [("each window lasts only a few weeks", WHITE),
             ("miss it, and you wait about two more years", PINK),
             ("Earth and Mars come closest roughly every 26 months too", CYAN)]

    def build(self):
        t = self.t
        self.reveal(VGroup(Circle(0.24, stroke_width=0).set_fill(AMBER, 1).move_to([*SUN, 0]),
                           DashedVMobject(Circle(R1).move_to([*SUN, 0]), num_dashes=50).set_stroke(CYAN, 2, opacity=0.5),
                           DashedVMobject(Circle(R2).move_to([*SUN, 0]), num_dashes=70).set_stroke(PINK, 2, opacity=0.5)), 0.1)
        self.reveal(VGroup(Line([TX0, TY, 0], [TX1, TY, 0], stroke_color=WHITE, stroke_width=3),
                           *[VGroup(Line([tx(y * YR), TY - 0.08, 0], [tx(y * YR), TY + 0.08, 0], stroke_color=WHITE, stroke_width=2),
                                    L(f"year {y}", 14, WHITE).move_to([tx(y * YR), TY - 0.3, 0])) for y in range(0, 9)]), 0.3)

        def scene():
            tt = t.get_value(); g = VGroup()
            ae, am = angles(tt)
            pe, pm = pos(R1, ae), pos(R2, am)
            lead = (am - ae) % (2 * np.pi)
            near = np.exp(-((np.degrees(lead) - 44) / 10) ** 2) if lead < np.pi else 0.0
            g.add(Line([*pe, 0], [*pm, 0], stroke_color=GREEN if near > 0.4 else WHITE, stroke_width=3, stroke_opacity=0.35 + 0.5 * near))
            g.add(Arc(radius=0.62, start_angle=ae, angle=lead, arc_center=[*SUN, 0], stroke_color=AMBER, stroke_width=4))
            g.add(L(f"{np.degrees(lead):.0f}°", 19, AMBER, BOLD).move_to([*pos(0.42 if lead > 0.6 else 0.85, ae + lead / 2), 0]))
            g.add(Circle(0.15, stroke_width=0).set_fill(CYAN, 1).move_to([*pe, 0]))
            g.add(Circle(0.12, stroke_width=0).set_fill(PINK, 1).move_to([*pm, 0]))
            g.add(L("Earth", 16, CYAN, BOLD).move_to([*(pe + (pe - SUN) / R1 * 0.36), 0]))
            g.add(L("Mars", 16, PINK, BOLD).move_to([*(pm + (pm - SUN) / R2 * 0.36), 0]))
            if near > 0.05:
                g.add(fo(L("window open!", 26, GREEN, BOLD).move_to([2.55, 1.8, 0]), near))
            # timeline: windows so far
            for w in WINDOWS:
                if w <= tt + 0.25 and w < TSPAN:
                    k = stage(tt, w - 0.25, 0.3)
                    g.add(Rectangle(width=0.22, height=0.5, stroke_width=0).set_fill(GREEN, 0.9 * k).move_to([tx(w), TY + 0.3, 0]))
            g.add(Triangle(stroke_width=0).set_fill(WHITE, 1).scale(0.09).rotate(PI).move_to([tx(min(tt, TSPAN)), TY + 0.9, 0]))
            kg = stage(tt, 9.8, 0.5)
            if kg > 1e-3 and len([w for w in WINDOWS if w < tt]) >= 2:
                a_, b_ = tx(WINDOWS[0]), tx(WINDOWS[1])
                g.add(fo(VGroup(DoubleArrow([a_, TY + 0.68, 0], [b_, TY + 0.68, 0], buff=0, stroke_width=3, color=GREEN, max_tip_length_to_length_ratio=0.08),
                                L("every 26 months", 20, GREEN, BOLD).move_to([2.55, TY + 1.05, 0])), kg))
            return g
        self.add(fast_redraw(scene))
