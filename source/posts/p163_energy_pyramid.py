import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template2 import *

LV = [("plants", "10,000", GREEN, 5.6), ("plant-eaters", "1,000", CYAN, 4.1), ("meat-eaters", "100", AMBER, 2.6), ("top predators", "10", PINK, 1.15)]
CX, Y0, H, GAP = -0.65, -2.35, 0.72, 0.1
SHOW = [0.8, 4.8, 6.6, 8.4]
AX = 2.75                                   # column of '10%' arrows


def lvl_y(i):
    return Y0 + i * (H + GAP) + H / 2


class P163EnergyPyramid(WonderLoop2):
    SUBJECT = "Biology"
    TOPIC = "Energy Pyramid"
    HOOK = ("The energy pyramid: plants catch sunlight, but each step up the food chain keeps only about 10% of the "
            "energy. The rest is lost as heat and movement. 10,000 units in grass become just 10 in a top predator, "
            "which is why there are so few lions.")
    CAPS = [("plants catch sunlight: 10,000 units of energy", GREEN, 0.3, 4.7),
            ("each step up keeps only about 10%", AMBER, 4.8, 10.2),
            ("the rest is lost as heat: so few top predators", PINK, 10.3, 99)]
    FACTS = [("that's why there are far fewer lions than zebras", WHITE),
             ("food chains rarely go beyond 4 or 5 steps", CYAN),
             ("eating plants directly wastes far less energy", GREEN)]

    def build(self):
        t = self.t
        for i, (name, val, col, w) in enumerate(LV):
            y = lvl_y(i)
            bar = Rectangle(width=w, height=H, stroke_width=0).set_fill(col, 0.85).move_to([CX, y, 0])
            txt = L(f"{name}: {val}", 20, BLACK, BOLD) if i < 3 else L(val, 22, BLACK, BOLD)
            grp = VGroup(bar, txt.move_to([CX, y, 0]))
            if i == 3:
                grp.add(L(name, 19, PINK, BOLD).next_to(bar, RIGHT, buff=0.2))
            self.reveal(grp, SHOW[i])
            if i > 0:
                arr = VGroup(Arrow([AX, lvl_y(i - 1), 0], [AX, lvl_y(i), 0], buff=0.08, stroke_width=6, color=GREEN, max_tip_length_to_length_ratio=0.3),
                             L("10%", 20, GREEN, BOLD).move_to([AX + 0.6, (lvl_y(i - 1) + lvl_y(i)) / 2, 0]))
                self.reveal(arr, SHOW[i] + 0.3)

        def scene():
            tt = t.get_value(); g = VGroup()
            ks = stage(tt, 0.4, 0.6)
            sun = np.array([-3.3, 1.75])
            g.add(Circle(0.36, stroke_width=0).set_fill(AMBER, ks).move_to([*sun, 0]))
            for k, xt in enumerate((-3.35, -3.1, -2.85)):
                tgt = np.array([xt, lvl_y(0) + H / 2])
                ph = (tt * 0.7 + k * 0.33) % 1.0
                a0, a1 = 0.18 + 0.75 * ph, min(0.18 + 0.75 * ph + 0.12, 1.0)
                g.add(Line([*(sun + (tgt - sun) * 0.18), 0], [*tgt, 0], stroke_color=AMBER, stroke_width=1.5, stroke_opacity=0.3 * ks))
                g.add(Line([*(sun + (tgt - sun) * a0), 0], [*(sun + (tgt - sun) * a1), 0], stroke_color=AMBER, stroke_width=5, stroke_opacity=0.9 * ks))
            # heat drifting off every level (90% lost at each step)
            for i in range(1, 4):
                kh = stage(tt, SHOW[i] + 0.6, 0.6) * stage(tt, 5.0, 0.5)
                if kh < 1e-3:
                    continue
                x0 = CX - LV[i][3] / 2 - 0.1; y = lvl_y(i)
                for j in range(3):
                    ph = (tt * 0.5 + j / 3 + i * 0.17) % 1.0
                    g.add(L("~", 30, PINK, BOLD).move_to([x0 - 0.7 * ph, y + 0.35 * ph - 0.1, 0]).set_opacity(kh * np.sin(np.pi * ph)))
            return g
        self.add(fast_redraw(scene))
        self.reveal(VGroup(L("~", 28, PINK, BOLD), L("about 90% lost as heat at every step", 19, PINK)).arrange(RIGHT, buff=0.15)
                    .move_to([0.6, 1.9, 0]), 10.4)
