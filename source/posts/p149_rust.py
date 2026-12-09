import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template2 import *

TXS = [-2.3, 0.0, 2.3]
TW, TOP, BOT = 1.0, 1.55, -2.0           # tube width, rim, bottom (round end)
NAIL_TOP, NAIL_BOT = 0.9, -1.75
T_DAYS = 4.8
RUST = (0xC8, 0x5A, 0x1E)
rng = np.random.default_rng(12)
# rust spots on nail 1: (y, side, size, start time)
SPOTS = [(rng.uniform(NAIL_BOT + 0.1, NAIL_TOP - 0.05), rng.choice([-1, 1]), rng.uniform(0.05, 0.11), T_DAYS + 0.3 + 0.13 * k) for k in range(45)]
FLAKES = [(rng.uniform(NAIL_BOT + 0.2, -0.2), rng.choice([-1, 1]), 10.5 + 0.9 * k) for k in range(18)]
LEVEL = [-0.35, None, 1.25]                # water level in tubes 1 and 3 (2 is dry)


def tube_outline(x):
    pts = [[x - TW / 2, TOP, 0], [x - TW / 2, BOT + TW / 2, 0]]
    pts += [[x - TW / 2 * np.cos(a), BOT + TW / 2 - TW / 2 * np.sin(a), 0] for a in np.linspace(0, np.pi, 20)]
    pts += [[x + TW / 2, BOT + TW / 2, 0], [x + TW / 2, TOP, 0]]
    return VMobject(stroke_color=WHITE, stroke_width=4).set_points_as_corners(pts)


def liquid(x, top, col, op):
    pts = [[x - TW / 2 + 0.05, top, 0], [x - TW / 2 + 0.05, BOT + TW / 2, 0]]
    pts += [[x - (TW / 2 - 0.05) * np.cos(a), BOT + TW / 2 - (TW / 2 - 0.05) * np.sin(a), 0] for a in np.linspace(0, np.pi, 20)]
    pts += [[x + TW / 2 - 0.05, BOT + TW / 2, 0], [x + TW / 2 - 0.05, top, 0]]
    return Polygon(*pts, stroke_width=0).set_fill(col, op)


def nail(x, op=1.0):
    return VGroup(Polygon([x - 0.07, NAIL_TOP, 0], [x - 0.07, NAIL_BOT + 0.2, 0], [x, NAIL_BOT, 0], [x + 0.07, NAIL_BOT + 0.2, 0], [x + 0.07, NAIL_TOP, 0],
                          stroke_width=0).set_fill(WHITE, 0.85 * op),
                  Rectangle(width=0.36, height=0.08, stroke_width=0).set_fill(WHITE, 0.85 * op).move_to([x, NAIL_TOP + 0.04, 0]))


class P149Rust(WonderLoop2):
    SUBJECT = "Chemistry"
    TOPIC = "How Iron Rusts"
    HOOK = ("How iron rusts: put iron nails in three tubes. One gets air and water, one gets dry air, one gets water "
            "with no air. Days later only the first has rusted. Iron needs both oxygen and water to turn into rust, "
            "and the flaky rust then exposes fresh iron underneath.")
    CAPS = [("3 iron nails: air + water, dry air, water without air", WHITE, 0.3, 4.7),
            ("days later: only one has rusted", AMBER, 4.8, 9.9),
            ("iron + oxygen + water → rust", GREEN, 10.0, 99)]
    FACTS = [("salt water makes iron rust much faster", WHITE),
             ("rust flakes off and exposes fresh iron underneath", AMBER),
             ("paint, oil or a zinc coat keeps air and water away", CYAN)]

    def build(self):
        t = self.t
        labels = [("air + water", GREEN), ("no water", WHITE), ("no air", WHITE)]
        for i, x in enumerate(TXS):
            st = 0.2 + 0.4 * i
            if i == 0:
                self.reveal(liquid(x, LEVEL[0], CYAN, 0.35), st)
            if i == 1:
                self.reveal(VGroup(*[Circle(0.06, stroke_width=0).set_fill(WHITE, 0.7).move_to([x + rng.uniform(-0.35, 0.35), BOT + 0.12 + rng.uniform(0, 0.28), 0])
                                     for _ in range(26)]), st)
                self.reveal(L("drying powder", 15, WHITE).move_to([x, BOT - 0.28, 0]), st + 0.4)
                self.reveal(Rectangle(width=TW + 0.12, height=0.28, stroke_width=0).set_fill(WHITE, 0.6).move_to([x, TOP + 0.1, 0]), st + 0.2)
            if i == 2:
                self.reveal(liquid(x, LEVEL[2], CYAN, 0.35), st)
                self.reveal(Rectangle(width=TW - 0.1, height=0.18, stroke_width=0).set_fill(WHITE, 0.55).move_to([x, LEVEL[2] + 0.09, 0]), st + 0.2)
                self.reveal(L("oil", 15, WHITE).move_to([x + 0.82, LEVEL[2] + 0.09, 0]), st + 0.4)
                self.reveal(Rectangle(width=TW + 0.12, height=0.28, stroke_width=0).set_fill(WHITE, 0.6).move_to([x, TOP + 0.1, 0]), st + 0.2)
            self.reveal(tube_outline(x), st)
            self.reveal(nail(x), st + 0.3)
            self.reveal(L(labels[i][0], 20, labels[i][1], BOLD).move_to([x, BOT - 0.62 if i != 1 else BOT - 0.62, 0]), st + 0.5)

        def scene():
            tt = t.get_value(); g = VGroup()
            # day counter
            kd = stage(tt, T_DAYS, 0.4)
            if kd > 1e-3:
                days = int(np.clip((tt - T_DAYS) / 5.0 * 7, 0, 7)) if tt < 10 else 7
                g.add(fo(L(f"day {days}", 24, WHITE, BOLD).move_to([0, 2.35, 0]), kd))
            # rust spreading on nail 1
            x = TXS[0]
            for y, sd, r, t0 in SPOTS:
                f = stage(tt, t0, 0.8)
                if f > 1e-3:
                    g.add(Ellipse(width=2.2 * r * f + 0.02, height=3.0 * r * f + 0.02, stroke_width=0)
                          .set_fill(AMBER, 0.95).move_to([x + sd * 0.04, y, 0]))
            kt = stage(tt, T_DAYS + 3.5, 1.5)
            if kt > 1e-3:
                g.add(Rectangle(width=0.16, height=NAIL_TOP - NAIL_BOT - 0.15, stroke_width=0).set_fill(AMBER, 0.55 * kt)
                      .move_to([x, (NAIL_TOP + NAIL_BOT) / 2 + 0.05, 0]))
            # flakes drifting down
            for y, sd, t0 in FLAKES:
                u = tt - t0
                if 0 <= u <= 3.0:
                    yy = y - 0.35 * u
                    if yy < BOT + 0.2:
                        continue
                    g.add(Square(0.08, stroke_width=0).set_fill(AMBER, 1 - u / 3.0)
                          .rotate(2 * u).move_to([x + sd * (0.14 + 0.05 * u), yy, 0]))
            # verdicts
            kv = stage(tt, 8.4, 0.5)
            for i, (word, col) in enumerate((("rusted", AMBER), ("no rust", CYAN), ("no rust", CYAN))):
                g.add(fo(L(word, 20, col, BOLD).move_to([TXS[i], 1.95, 0]), kv))
            return g
        self.add(fast_redraw(scene))
