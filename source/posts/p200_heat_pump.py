import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template2 import *

YT, YB = 1.2, -1.4
XO, XI = -2.2, 1.2                       # outdoor coil, indoor coil
COMP = np.array([-0.8, YB]); VALVE = np.array([-0.8, YT])


def zig(x, y0, y1, n=7, amp=0.28):
    ys = np.linspace(y0, y1, 2 * n + 1)
    return [np.array([x + (amp if k % 2 else -amp) * (0 < k < 2 * n), y]) for k, y in enumerate(ys)]


PATH = ([np.array([-0.48, YB]), np.array([XI, YB]), np.array([XI, YB + 0.35])] + zig(XI, YB + 0.35, YT - 0.35)[1:] +
        [np.array([XI, YT]), np.array([-0.6, YT]), np.array([-1.0, YT]), np.array([XO, YT]), np.array([XO, YT - 0.35])] +
        zig(XO, YT - 0.35, YB + 0.35)[1:] + [np.array([XO, YB]), np.array([-1.12, YB])])
SEG = np.array([np.linalg.norm(b - a) for a, b in zip(PATH, PATH[1:])])
CUM = np.concatenate([[0], np.cumsum(SEG)]); LEN = CUM[-1]


def idx_s(i):
    return CUM[i] / LEN


S_IN_END = idx_s(len(zig(XI, 0, 1)) + 2)               # end of indoor coil
S_V0, S_V1 = idx_s(S_IN_END and len(zig(XI, 0, 1)) + 3), idx_s(len(zig(XI, 0, 1)) + 4)
TEMP_KEYS = [(0.0, 70), (S_IN_END, 35), (S_V0, 35), (S_V1, -15), (0.97, -5), (1.0, 70)]


def temp(s):
    return float(np.interp(s, [k for k, _ in TEMP_KEYS], [v for _, v in TEMP_KEYS]))


def tcol(T):
    stops = [(-15, CYAN), (15, WHITE), (40, AMBER), (70, PINK)]
    for (t0, c0), (t1, c1) in zip(stops, stops[1:]):
        if T <= t1:
            return interpolate_color(ManimColor(c0), ManimColor(c1), np.clip((T - t0) / (t1 - t0), 0, 1))
    return ManimColor(PINK)


def at(s):
    d = (s % 1.0) * LEN
    i = min(np.searchsorted(CUM, d, side="right") - 1, len(SEG) - 1)
    return PATH[i] + (PATH[i + 1] - PATH[i]) * (d - CUM[i]) / SEG[i]


def heat_arrow(p0, p1, tt, col, op):
    d = p1 - p0; n = np.array([-d[1], d[0]]) / np.linalg.norm(d)
    u = np.linspace(0, 1, 30)
    pts = [[*(p0 + d * x + n * 0.08 * np.sin(14 * x - 6 * tt)), 0] for x in u]
    g = VGroup(VMobject(stroke_color=col, stroke_width=4, stroke_opacity=op).set_points_smoothly(pts))
    g.add(Triangle(stroke_width=0).set_fill(col, op).scale(0.11).rotate(np.arctan2(d[1], d[0]) - np.pi / 2).move_to([*p1, 0]))
    return g


class P200HeatPump(WonderLoop2):
    SUBJECT = "Physics"
    TOPIC = "Heat Pump"
    HOOK = ("A heat pump warms your home using cold winter air. A fluid colder than the air outside soaks up heat from "
            "it. A compressor then squeezes that gas, which makes it hot, and indoors it gives the heat away. The "
            "electricity only moves heat around instead of making it, so you get about 3 units of heat for every 1 you "
            "pay for.")
    CAPS = [("a fluid colder than winter air soaks up its heat", CYAN, 0.3, 5.0),
            ("the compressor squeezes the gas: it gets hot", PINK, 5.1, 10.9),
            ("indoors: 1 unit of power gives 3 units of heat", AMBER, 11.0, 99)]
    FACTS = [("a fridge is a heat pump moving heat out of the box", WHITE),
             ("the same machine runs in reverse as an air conditioner", CYAN),
             ("EVs use one to warm the cabin without draining the battery", AMBER)]

    def build(self):
        t = self.t
        house = VGroup(VMobject(stroke_color=WHITE, stroke_width=3).set_points_as_corners(
            [[0.2, YT + 0.08, 0], [0.2, -1.95, 0], [3.75, -1.95, 0], [3.75, 1.35, 0], [1.98, 2.35, 0], [0.2, 1.35, 0], [0.2, YT + 0.32, 0]]))
        self.reveal(house, 0.1)
        self.reveal(VGroup(L("inside", 17, WHITE), L("21°C", 24, AMBER, BOLD)).arrange(DOWN, buff=0.06).move_to([2.85, 0.0, 0]), 0.2)
        self.reveal(VGroup(L("outside", 17, WHITE), L("−5°C", 24, CYAN, BOLD)).arrange(RIGHT, buff=0.15).move_to([-2.4, 2.15, 0]), 0.2)

        def scene():
            tt = t.get_value(); g = VGroup(); a = stage(tt, 0.1, 0.5)
            # pipe coloured by temperature
            n = 160
            for k in range(n):
                s0, s1 = k / n, (k + 1) / n
                g.add(Line([*at(s0), 0], [*at(s1), 0], stroke_color=tcol(temp((s0 + s1) / 2)), stroke_width=7, stroke_opacity=0.55 * a))
            # fluid parcels
            for j in range(26):
                s = (j / 26 + 0.045 * tt) % 1.0
                g.add(Dot([*at(s), 0], radius=0.075, color=tcol(temp(s))).set_opacity(a))
            # compressor and valve
            pulse = 1 + 0.08 * np.sin(10 * tt) * stage(tt, 5.0, 0.4)
            g.add(fo(VGroup(Circle(0.34 * pulse, stroke_color=WHITE, stroke_width=4).set_fill(BLACK, 1),
                            L("C", 20, WHITE, BOLD)).move_to([*COMP, 0]), a))
            g.add(fo(L("compressor", 16, WHITE, BOLD).move_to([COMP[0], COMP[1] - 0.52, 0]), a))
            g.add(fo(VGroup(Polygon([-0.2, 0.15, 0], [0.2, -0.15, 0], [0.2, 0.15, 0], [-0.2, -0.15, 0], stroke_color=WHITE, stroke_width=3).set_fill(BLACK, 1))
                     .move_to([*VALVE, 0]), a))
            g.add(fo(L("valve", 16, WHITE, BOLD).move_to([VALVE[0], VALVE[1] + 0.4, 0]), a))
            # temperature tags
            g.add(fo(L("−15°C", 20, CYAN, BOLD).move_to([-1.45, YT - 0.38, 0]), stage(tt, 0.9, 0.5)))
            g.add(fo(L("70°C", 20, PINK, BOLD).move_to([0.75, YB - 0.32, 0]), stage(tt, 5.6, 0.5)))
            # heat flows
            k1 = stage(tt, 0.8, 0.5)
            for y in (0.55, -0.6):
                g.add(heat_arrow(np.array([-3.85, y]), np.array([XO - 0.42, y]), tt, AMBER, k1))
            g.add(fo(L("heat from\ncold air", 15, AMBER).move_to([-3.3, 0.0, 0]), k1))
            k3 = stage(tt, 11.0, 0.5)
            for y in (0.7, -0.75):
                g.add(heat_arrow(np.array([XI + 0.4, y]), np.array([2.4, y]), tt, PINK, k3))
            # ledger
            kl = stage(tt, 12.0, 0.6)
            if kl > 1e-3:
                def blocks(k, col, label):
                    b = VGroup(*[Square(0.34, stroke_width=0).set_fill(col, 0.9) for _ in range(k)]).arrange(RIGHT, buff=0.06)
                    return VGroup(b, L(label, 15, col, BOLD)).arrange(DOWN, buff=0.1)
                row = VGroup(blocks(1, GREEN, "power"), L("+", 26, WHITE, BOLD), blocks(2, CYAN, "from outside"),
                             L("=", 26, WHITE, BOLD), blocks(3, PINK, "heat inside")).arrange(RIGHT, buff=0.25)
                g.add(fo(row.move_to([-0.1, -2.6, 0]), kl))
            return g
        self.add(fast_redraw(scene))
