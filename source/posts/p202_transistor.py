import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template2 import *

SX, DX = -2.3, 1.5                         # source / drain centres
GX0, GX1 = -1.5, 0.7                       # gate span
YS, YW = -0.2, 1.55                        # silicon surface, top wire
CHY = -0.33
LAMP = np.array([-0.4, YW])
rng = np.random.default_rng(6)
SE = np.c_[rng.uniform(-0.6, 0.6, 16), rng.uniform(-0.7, -0.1, 16)]; SP = rng.uniform(0, 6.28, 16)
BITS = [1, 0, 1, 1, 0, 1, 0, 0, 1, 1, 0, 1, 0, 1, 1, 0, 0, 1, 0, 1]
B0, BH = 11.0, 0.72
LOOP = [np.array([SX, -0.55]), np.array([GX0 - 0.05, CHY]), np.array([GX1 + 0.05, CHY]), np.array([DX, -0.55]),
        np.array([DX, YW]), np.array([SX, YW]), np.array([SX, -0.55])]
LL = [np.linalg.norm(b - a) for a, b in zip(LOOP, LOOP[1:])]


def gate(t):
    if t < 5.2:
        return 0
    if t < B0:
        return 1 if t < 9.6 else 0
    i = int((t - B0) / BH)
    return BITS[i] if i < len(BITS) else 1


def gate_s(t):
    """smoothed gate state for fades."""
    return np.mean([gate(t - d) for d in np.linspace(0, 0.18, 7)])


def along(f):
    d = (f % 1.0) * sum(LL)
    for (a, b), l in zip(zip(LOOP, LOOP[1:]), LL):
        if d <= l:
            return a + (b - a) * d / l
        d -= l
    return LOOP[-1]


class P202Transistor(WonderLoop2):
    SUBJECT = "Physics"
    TOPIC = "How a Transistor Switches"
    HOOK = ("A transistor is a switch with no moving parts. Between two pockets of electron-rich silicon sits a gap that "
            "electrons can't cross. Put a small voltage on the gate above it and it pulls electrons up into a thin "
            "channel, a bridge, and current flows. Remove it and the bridge vanishes. On is 1, off is 0: every chip is "
            "billions of these.")
    CAPS = [("gate off: electrons have no path across the gap", WHITE, 0.3, 5.0),
            ("voltage on the gate pulls electrons into a channel", AMBER, 5.1, 10.9),
            ("on = 1, off = 0: the switch inside every chip", GREEN, 11.0, 99)]
    FACTS = [("a modern chip holds tens of billions of transistors", WHITE),
             ("they can switch billions of times every second", CYAN),
             ("the first transistor was built in 1947", AMBER)]

    def build(self):
        t = self.t
        dev = VGroup(Rectangle(width=6.1, height=2.2, stroke_color=WHITE, stroke_width=3).set_fill(PINK, 0.12).move_to([-0.4, YS - 1.1, 0]))
        for x in (SX, DX):
            dev.add(Rectangle(width=1.4, height=0.8, stroke_color=CYAN, stroke_width=2).set_fill(CYAN, 0.2).move_to([x, YS - 0.4, 0]))
        dev.add(Rectangle(width=GX1 - GX0, height=0.1, stroke_width=0).set_fill(WHITE, 0.8).move_to([(GX0 + GX1) / 2, YS + 0.05, 0]))
        dev.add(Rectangle(width=GX1 - GX0, height=0.42, stroke_width=0).set_fill(AMBER, 0.9).move_to([(GX0 + GX1) / 2, YS + 0.31, 0]))
        dev.add(L("gate", 17, BLACK, BOLD).move_to([(GX0 + GX1) / 2, YS + 0.31, 0]))
        dev.add(Line([(GX0 + GX1) / 2, YS + 0.52, 0], [(GX0 + GX1) / 2, 0.95, 0], stroke_color=WHITE, stroke_width=3))
        dev.add(VMobject(stroke_color=WHITE, stroke_width=3).set_points_as_corners([[SX, YS, 0], [SX, YW, 0], [DX, YW, 0], [DX, YS, 0]]))
        dev.add(L("source", 16, CYAN, BOLD).move_to([SX, YS - 1.05, 0]), L("drain", 16, CYAN, BOLD).move_to([DX, YS - 1.05, 0]),
                L("silicon", 16, PINK).move_to([-0.4, YS - 1.9, 0]))
        self.reveal(dev, 0.1)

        def scene():
            tt = t.get_value(); g = VGroup(); a = stage(tt, 0.2, 0.5)
            gs = gate_s(tt); on = gate(tt)
            # electrons waiting in source and drain
            for x in (SX, DX):
                for i in range(16):
                    p = np.array([x, YS]) + SE[i] + 0.04 * np.array([np.cos(3 * tt + SP[i]), np.sin(2.6 * tt + SP[i])])
                    g.add(Dot([*p, 0], radius=0.055, color=CYAN).set_opacity(0.85 * a))
            # channel: electrons pulled up under the gate
            if gs > 1e-3:
                for j in range(14):
                    x = GX0 + (j + 0.5) / 14 * (GX1 - GX0)
                    g.add(Dot([x, CHY + 0.03 * np.sin(5 * tt + j), 0], radius=0.055, color=CYAN).set_opacity(gs))
                g.add(Rectangle(width=GX1 - GX0, height=0.16, stroke_width=0).set_fill(CYAN, 0.25 * gs).move_to([(GX0 + GX1) / 2, CHY, 0]))
                g.add(fo(L("+ + + + +", 18, AMBER, BOLD).move_to([(GX0 + GX1) / 2, YS + 0.68, 0]), gs))
                # current round the circuit
                for j in range(16):
                    p = along(j / 16 + 0.07 * tt)
                    if np.linalg.norm(p - LAMP) < 0.33:
                        continue
                    g.add(Dot([*p, 0], radius=0.065, color=CYAN).set_opacity(gs))
            # lamp
            g.add(Circle(0.6, stroke_width=0).set_fill(AMBER, 0.28 * gs).move_to([*LAMP, 0]))
            g.add(fo(Circle(0.26, stroke_color=WHITE, stroke_width=3).set_fill(AMBER, 0.1 + 0.85 * gs).move_to([*LAMP, 0]), a))
            # gate terminal
            g.add(fo(VGroup(Dot([(GX0 + GX1) / 2, 0.95, 0], radius=0.07, color=WHITE),
                            L("+V" if on else "0 V", 18, AMBER if on else WHITE, BOLD).move_to([(GX0 + GX1) / 2 + 0.45, 0.95, 0])), a))
            # state panel
            g.add(fo(VGroup(L("switch", 16, WHITE), L("ON" if on else "OFF", 30, GREEN if on else PINK, BOLD),
                            L("1" if on else "0", 34, GREEN if on else PINK, BOLD)).arrange(DOWN, buff=0.1).move_to([3.2, 0.6, 0]), a))
            # bit ticker
            kb = stage(tt, B0, 0.5)
            if kb > 1e-3:
                n = min(int((tt - B0) / BH) + 1, len(BITS))
                shown = BITS[max(0, n - 13):n]
                row = VGroup(*[L(str(b), 24, (GREEN if b else PINK) if i == len(shown) - 1 else WHITE, BOLD) for i, b in enumerate(shown)]).arrange(RIGHT, buff=0.22)
                g.add(fo(row.move_to([-0.4, -2.85, 0]), kb))
            return g
        self.add(fast_redraw(scene))
