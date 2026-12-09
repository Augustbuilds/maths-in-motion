import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template2 import *

ENG = [("solid", 270, PINK), ("kerosene", 340, AMBER), ("methane", 370, CYAN), ("hydrogen", 450, GREEN)]
XS = [-2.75, -0.92, 0.92, 2.75]
T0, K = 1.4, 40.0                      # race start, Isp seconds per video second
TK0, TK1 = -0.05, 1.45                 # tank bottom/top


def burned(t, isp):
    return np.clip((t - T0) * K, 0, isp)


class P167SpecificImpulse(WonderLoop2):
    SUBJECT = "Physics"
    TOPIC = "Specific Impulse"
    HOOK = ("Specific impulse is a rocket engine's fuel efficiency, measured in seconds: how long one kilogram of "
            "propellant can push with one kilogram of force. Solid fuel manages about 270 s, hydrogen about 450 s. "
            "Higher means faster exhaust, and more speed from every kilogram.")
    CAPS = [("Isp: how long 1 kg of fuel can push with 1 kg of force", WHITE, 0.3, 5.4),
            ("better propellants keep pushing for longer", CYAN, 5.5, 11.0),
            ("higher Isp = faster exhaust = more speed per kg", GREEN, 11.1, 99)]
    FACTS = [("exhaust speed = Isp × 9.81 m/s²", WHITE),
             ("ion thrusters reach 1,500 to 3,000 s, but with tiny thrust", AMBER),
             ("methane can be made on Mars from CO₂ and water", CYAN)]

    def build(self):
        t = self.t

        def scene():
            tt = t.get_value(); g = VGroup(); a = stage(tt, 0.1, 0.5)
            for x, (name, isp, col) in zip(XS, ENG):
                b = burned(tt, isp); left = 1 - b / isp
                running = 0 < b < isp
                # 1 kg weight being held up
                g.add(VGroup(Rectangle(width=0.9, height=0.5, stroke_width=0).set_fill(WHITE, 0.9).move_to([x, 2.05, 0]),
                             L("1 kg", 18, BLACK, BOLD).move_to([x, 2.05, 0])))
                g.add(Line([x, 1.8, 0], [x, TK1, 0], stroke_color=WHITE, stroke_width=4))
                # tank
                g.add(Rectangle(width=0.7, height=TK1 - TK0, stroke_color=WHITE, stroke_width=3).move_to([x, (TK0 + TK1) / 2, 0]))
                if left > 1e-3:
                    h = (TK1 - TK0 - 0.1) * left
                    g.add(Rectangle(width=0.6, height=h, stroke_width=0).set_fill(col, 0.85).move_to([x, TK0 + 0.05 + h / 2, 0]))
                # engine + flame
                g.add(Polygon([x - 0.12, TK0, 0], [x + 0.12, TK0, 0], [x + 0.26, TK0 - 0.38, 0], [x - 0.26, TK0 - 0.38, 0], stroke_width=0).set_fill(WHITE, 0.8))
                fl = stage(tt, T0 - 0.2, 0.25) * (1 - smooth01((b - isp + 8) / 8))
                if fl > 1e-3:
                    ln = 0.85 * fl * (1 + 0.1 * np.sin(29 * tt + x))
                    g.add(Polygon([x - 0.2, TK0 - 0.38, 0], [x + 0.2, TK0 - 0.38, 0], [x, TK0 - 0.38 - ln, 0], stroke_width=0).set_fill(AMBER, 0.85))
                    g.add(Polygon([x - 0.09, TK0 - 0.38, 0], [x + 0.09, TK0 - 0.38, 0], [x, TK0 - 0.38 - ln * 0.55, 0], stroke_width=0).set_fill(WHITE, 0.9))
                g.add(L(name, 20, col, BOLD).move_to([x, -1.55, 0]))
                g.add(VGroup(L(f"{b:.0f}", 30, WHITE if running else col, BOLD), L("s", 20, WHITE)).arrange(RIGHT, buff=0.08, aligned_edge=DOWN).move_to([x, -2.1, 0]))
                kv = stage(tt, 11.4, 0.6)
                g.add(fo(L(f"{isp * 9.81 / 1000:.1f} km/s", 19, WHITE).move_to([x, -2.65, 0]), kv))
            kv = stage(tt, 11.4, 0.6)
            return fo(g, a)
        self.add(fast_redraw(scene))
