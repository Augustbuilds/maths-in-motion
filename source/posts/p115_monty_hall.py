import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template2 import *

DX = [-2.1, 0.0, 2.1]; DY, DW, DH = 0.55, 1.4, 2.0
OPEN = {2: 2.6, 1: 7.4, 0: 8.2}            # door index -> time it opens (host opens 3, then we reveal 2 and 1)
BEHIND = ["goat", "car", "goat"]
G0, G1, NG = 9.4, 13.4, 300
rng = np.random.default_rng(2)
for _ in range(50):                         # a run of 300 games that lands close to 1/3 vs 2/3
    car = rng.integers(0, 3, NG); pick = rng.integers(0, 3, NG)
    if abs((car == pick).sum() - 100) <= 3:
        break
STAY = np.cumsum(car == pick); SWITCH = np.arange(1, NG + 1) - STAY


def goat(c, a):
    x, y = c
    g = VGroup(Ellipse(width=0.7, height=0.38, stroke_width=0).set_fill(PINK, a).move_to([x, y, 0]),
               Circle(0.15, stroke_width=0).set_fill(PINK, a).move_to([x + 0.38, y + 0.22, 0]),
               Line([x + 0.45, y + 0.1, 0], [x + 0.47, y - 0.02, 0], stroke_color=PINK, stroke_width=5, stroke_opacity=a))
    for dx in (-0.22, 0.2):
        g.add(Line([x + dx, y - 0.12, 0], [x + dx, y - 0.42, 0], stroke_color=PINK, stroke_width=7, stroke_opacity=a))
    g.add(Line([x + 0.33, y + 0.3, 0], [x + 0.25, y + 0.45, 0], stroke_color=PINK, stroke_width=3, stroke_opacity=a),
          Line([x + 0.42, y + 0.3, 0], [x + 0.46, y + 0.46, 0], stroke_color=PINK, stroke_width=3, stroke_opacity=a))
    return g


def car(c, a):
    x, y = c
    return VGroup(RoundedRectangle(corner_radius=0.08, width=0.95, height=0.28, stroke_width=0).set_fill(AMBER, a).move_to([x, y, 0]),
                  RoundedRectangle(corner_radius=0.08, width=0.5, height=0.22, stroke_width=0).set_fill(AMBER, a).move_to([x - 0.05, y + 0.22, 0]),
                  Circle(0.11, stroke_width=0).set_fill(WHITE, a).move_to([x - 0.28, y - 0.16, 0]),
                  Circle(0.11, stroke_width=0).set_fill(WHITE, a).move_to([x + 0.28, y - 0.16, 0]))


class P115MontyHall(WonderLoop2):
    SUBJECT = "Maths"
    TOPIC = "Monty Hall Problem"
    HOOK = ("The Monty Hall problem: pick one of three doors, the host opens another to show a goat, then offers you a "
            "swap. Should you switch? Yes: switching wins 2 times out of 3. It feels wrong, so we played 300 games to check.")
    CAPS = [("pick a door. The host opens a goat door", WHITE, 0.3, 5.0),
            ("switch? The other door holds a 2/3 chance", GREEN, 5.1, 9.2),
            ("300 games: switching wins twice as often", AMBER, 9.3, 99)]
    FACTS = [("the host knows where the car is: that's the leak", WHITE),
             ("with 100 doors, switching wins 99 times in 100", GREEN),
             ("in 1990 thousands of readers, many PhDs, said 2/3 was wrong", AMBER)]

    def build(self):
        t = self.t

        def doors():
            tt = t.get_value(); g = VGroup(); a = stage(tt, 0.2, 0.6)
            for i, x in enumerate(DX):
                op = stage(tt, OPEN[i], 0.7)
                g.add(Rectangle(width=DW, height=DH, stroke_color=WHITE, stroke_width=3, stroke_opacity=0.7 * a).set_fill(BLACK, 1).move_to([x, DY, 0]))
                if op > 1e-3:
                    g.add((goat if BEHIND[i] == "goat" else car)((x - 0.05, DY + 0.05, ), a * op))
                    g.add(fo(L(BEHIND[i], 20, PINK if BEHIND[i] == "goat" else AMBER, BOLD).move_to([x, DY - 0.6, 0]), a * op))
                w = DW * (1 - op)
                if w > 0.01:   # the door swings open from its left hinge
                    g.add(Rectangle(width=w, height=DH, stroke_width=0).set_fill(WHITE, 0.16 * a).move_to([x - DW / 2 + w / 2, DY, 0]))
                    g.add(fo(L(str(i + 1), 40, WHITE, BOLD).move_to([x - DW / 2 + w / 2, DY + 0.1, 0]).stretch(max(w / DW, 0.02), 0), a))
            kp = stage(tt, 1.2, 0.5)
            if kp > 1e-3:
                g.add(Rectangle(width=DW + 0.16, height=DH + 0.16, stroke_color=CYAN, stroke_width=6, stroke_opacity=kp).move_to([DX[0], DY, 0]))
                g.add(fo(L("your pick", 19, CYAN, BOLD).move_to([DX[0], DY + DH / 2 + 0.3, 0]), kp))
            kh = stage(tt, 2.4, 0.4) * (1 - stage(tt, 4.6, 0.4))
            if kh > 1e-3:
                g.add(fo(L("host opens", 19, PINK, BOLD).move_to([DX[2], DY + DH / 2 + 0.3, 0]), kh))
            ks = stage(tt, 4.0, 0.5) * (1 - stage(tt, 9.0, 0.4))
            if ks > 1e-3:
                g.add(CurvedArrow([DX[0] + 0.62, DY + DH / 2 + 0.05, 0], [DX[1] - 0.3, DY + DH / 2 + 0.05, 0], angle=-1.2,
                                  color=GREEN, stroke_width=5, tip_length=0.2).set_opacity(ks))
                g.add(fo(L("switch?", 20, GREEN, BOLD).move_to([(DX[0] + DX[1]) / 2, DY + DH / 2 + 0.75, 0]), ks))
            # chances under the doors
            kc = stage(tt, 5.3, 0.6)
            if kc > 1e-3:
                for i, (s, c) in enumerate([("1/3", CYAN), ("2/3", GREEN), ("0", PINK)]):
                    g.add(fo(L(s, 34, c, BOLD).move_to([DX[i], DY - DH / 2 - 0.4, 0]), kc))
            return g
        self.add(fast_redraw(doors))

        def tally():
            tt = t.get_value(); g = VGroup(); a = stage(tt, G0, 0.5)
            if a < 1e-3:
                return g
            n = int(np.clip((tt - G0) / (G1 - G0), 0, 1) * (NG - 1)) + 1
            st, sw = STAY[n - 1], SWITCH[n - 1]; full = 3.6
            g.add(fo(L(f"games played: {n}", 19, WHITE).move_to([0, -1.45, 0]), a))
            for y, name, v, c in ((-2.0, "stay", st, CYAN), (-2.6, "switch", sw, GREEN)):
                g.add(fo(L(name, 20, c, BOLD).move_to([-2.75, y, 0]), a))
                w = max(full * v / NG * 1.4, 0.01)
                g.add(Rectangle(width=w, height=0.34, stroke_width=0).set_fill(c, 0.9 * a).move_to([-2.1 + w / 2, y, 0]))
                g.add(fo(L(f"{v} wins ({100 * v / n:.0f}%)", 19, c).next_to([-2.1 + w, y, 0], RIGHT, buff=0.15), a))
            return g
        self.add(fast_redraw(tally))
