import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template2 import *

# overflow can: tank full to the spout, the block pushes water out into a beaker
TX0, TX1, TB, WL = -3.1, -0.5, -2.75, 0.2          # tank walls, bottom, water level (= spout)
BW, BH = 1.2, 1.5                                    # block
BX = (TX0 + TX1) / 2
SCALE_Y = 2.25
BK0, BK1, BKB, BKT = 1.0, 2.6, -2.75, -0.55          # beaker


def block_bottom(t):
    hi, lo = 0.3, WL - BH - 0.35                    # in the air .. fully under
    return hi + (lo - hi) * smooth01((t - 2.6) / 5.4)


def sub(t):
    return float(np.clip((WL - block_bottom(t)) / BH, 0, 1))


class P127Archimedes(WonderLoop2):
    SUBJECT = "Physics"
    TOPIC = "Archimedes' Principle"
    HOOK = ("Archimedes' principle: anything in water is pushed up by a force equal to the weight of the water it "
            "pushes aside. Lower a 10 N block into a full tank, 4 N of water spills out, and the block now weighs just 6 N.")
    CAPS = [("a 10 N block, hanging in air", WHITE, 0.3, 2.5),
            ("lower it into a full tank: water spills out", CYAN, 2.6, 8.4),
            ("the water pushes up with exactly that weight", GREEN, 8.5, 99)]
    FACTS = [("a steel ship floats: its hollow hull pushes aside lots of water", WHITE),
             ("you feel lighter in a pool for the same reason", CYAN),
             ("legend says Archimedes shouted 'Eureka!' in his bath", AMBER)]

    def build(self):
        t = self.t
        # tank + spout + beaker outlines
        tank = VMobject(stroke_color=WHITE, stroke_width=4).set_points_as_corners(
            [[TX0, 1.3, 0], [TX0, TB, 0], [TX1, TB, 0], [TX1, 1.3, 0]])
        spout = VMobject(stroke_color=WHITE, stroke_width=4).set_points_as_corners([[TX1, WL - 0.02, 0], [0.55, WL - 0.02, 0], [0.75, WL - 0.25, 0]])
        beaker = VMobject(stroke_color=WHITE, stroke_width=4).set_points_as_corners(
            [[BK0, BKT, 0], [BK0, BKB, 0], [BK1, BKB, 0], [BK1, BKT, 0]])
        for m in (tank, spout, beaker):
            self.reveal(m.set_stroke(opacity=0.8), 0.2)
        self.reveal(Rectangle(width=TX1 - TX0 - 0.06, height=WL - TB, stroke_width=0).set_fill(CYAN, 0.28)
                    .move_to([BX, (WL + TB) / 2, 0]), 0.2)
        self.reveal(Line([TX0, WL, 0], [TX1, WL, 0], stroke_color=CYAN, stroke_width=3), 0.2)

        def scene():
            tt = t.get_value(); g = VGroup(); s = sub(tt); bb = block_bottom(tt)
            # spring scale
            g.add(RoundedRectangle(corner_radius=0.1, width=1.5, height=0.8, stroke_color=WHITE, stroke_width=3).move_to([BX, SCALE_Y, 0]))
            g.add(L(f"{10 - 4 * s:.1f} N", 28, AMBER, BOLD).move_to([BX, SCALE_Y, 0]))
            g.add(Line([BX, SCALE_Y - 0.4, 0], [BX, bb + BH, 0], stroke_color=WHITE, stroke_width=2.5, stroke_opacity=0.8))
            g.add(Rectangle(width=BW, height=BH, stroke_color=AMBER, stroke_width=3).set_fill(AMBER, 0.55).move_to([BX, bb + BH / 2, 0]))
            # spilled water in the beaker
            lvl = (BKT - BKB - 0.35) * s
            if lvl > 0.01:
                g.add(Rectangle(width=BK1 - BK0 - 0.06, height=lvl, stroke_width=0).set_fill(CYAN, 0.55).move_to([(BK0 + BK1) / 2, BKB + lvl / 2, 0]))
            # stream while the block is moving down into the water
            if 0.005 < s < 0.995 and 2.6 < tt < 8.0:
                g.add(Line([0.75, WL - 0.25, 0], [0.82, BKB + lvl + 0.02, 0], stroke_color=CYAN, stroke_width=6, stroke_opacity=0.8))
            g.add(fo(L(f"spilled water: {4 * s:.1f} N", 19, CYAN, MEDIUM).move_to([2.0, BKT + 0.22, 0]), stage(tt, 3.0, 0.5)))
            # buoyancy arrow
            ka = stage(tt, 8.6, 0.6)
            if ka > 1e-3:
                y0 = bb - 0.05
                ax = BX - 0.3
                g.add(Arrow([ax, y0 - 0.9, 0], [ax, y0 + 0.5, 0], buff=0, stroke_width=9, color=GREEN,
                            max_tip_length_to_length_ratio=0.25).set_opacity(ka))
                g.add(fo(VGroup(L("push up", 18, GREEN, BOLD), L("= 4 N", 18, GREEN, BOLD)).arrange(DOWN, buff=0.08)
                         .move_to([BX + 0.42, y0 - 0.5, 0]), ka))
            return g
        self.add(fast_redraw(scene))

        eq = VGroup(L("10 N", 24, AMBER, BOLD), L("−", 24), L("4 N", 24, CYAN, BOLD), L("=", 24), L("6 N", 24, GREEN, BOLD),
                    L("in water", 19)).arrange(RIGHT, buff=0.18).move_to([1.6, 1.55, 0])
        self.reveal(eq, 10.6)
        self.reveal(L("weight lost = weight of", 19, WHITE).move_to([1.6, 1.0, 0]), 12.0)
        self.reveal(L("the water pushed aside", 19, WHITE).move_to([1.6, 0.62, 0]), 12.0)
