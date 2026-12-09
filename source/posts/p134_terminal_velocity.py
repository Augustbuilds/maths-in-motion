import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template2 import *

G, VT1, VT2 = 9.8, 55.6, 5.5            # m/s: belly-down skydiver, then under canopy
JUMP, CHUTE, SC = 1.0, 10.2, 1.6        # animation times; 1 s of animation = 1.6 s of real fall
TT = np.arange(0, 26.01, 0.01); V = np.zeros_like(TT); VTN = np.zeros_like(TT)
for i in range(1, len(TT)):
    t = TT[i]
    vt = VT1 if t < CHUTE else VT2 + (VT1 - VT2) * np.exp(-(t - CHUTE) * SC / 0.8)
    VTN[i] = vt
    if t >= JUMP:
        V[i] = V[i - 1] + G * (1 - (V[i - 1] / vt) ** 2) * 0.01 * SC
SX, SY = -2.0, 0.55                     # skydiver position
GX0, GX1, GY0, GY1 = 0.45, 3.55, -1.75, 1.55


def v_at(t):
    return V[min(int(t / 0.01), len(V) - 1)]


def diver(a, chute):
    g = VGroup(Ellipse(width=0.55, height=0.2, stroke_width=0).set_fill(WHITE, a).move_to([SX, SY, 0]),
               Circle(0.11, stroke_width=0).set_fill(WHITE, a).move_to([SX + 0.36, SY + 0.02, 0]))
    for dx, dy in ((0.15, 0.25), (0.15, -0.25), (-0.25, 0.28), (-0.25, -0.28)):
        g.add(Line([SX + dx * 0.6, SY, 0], [SX + dx + (0.1 if dx > 0 else -0.15), SY + dy, 0], stroke_color=WHITE, stroke_width=5, stroke_opacity=a))
    if chute > 1e-3:
        r = 0.95 * chute
        g.add(Arc(radius=r, start_angle=0.25, angle=np.pi - 0.5, arc_center=[SX, SY + 0.35, 0], stroke_color=AMBER, stroke_width=6, stroke_opacity=a)
              .set_fill(AMBER, 0.35 * a))
        for s in (-1, 1):
            g.add(Line([SX, SY + 0.1, 0], [SX + s * r * np.cos(0.25), SY + 0.35 + r * np.sin(0.25), 0], stroke_color=WHITE, stroke_width=1.5, stroke_opacity=0.7 * a))
    return g


class P134TerminalVelocity(WonderLoop2):
    SUBJECT = "Physics"
    TOPIC = "Terminal Velocity"
    HOOK = ("Why don't skydivers just keep speeding up? The faster you fall, the harder the air pushes back, until air "
            "drag equals your weight. Then you stop accelerating: about 200 km/h. That's terminal velocity. A parachute "
            "adds so much drag that the top speed drops to about 20 km/h.")
    CAPS = [("falling: gravity pulls down, air pushes up", WHITE, 0.3, 4.7),
            ("faster fall, more drag, until they balance", CYAN, 4.8, 10.0),
            ("parachute: far more drag, a gentle new top speed", GREEN, 10.1, 99)]
    FACTS = [("a skydiver hits ~200 km/h in about 12 seconds", WHITE),
             ("head-down divers can go faster than 250 km/h", PINK),
             ("a big raindrop tops out at only ~30 km/h", CYAN)]

    def build(self):
        t = self.t
        ax = VGroup(Arrow([GX0, GY0, 0], [GX1 + 0.1, GY0, 0], buff=0, stroke_width=3, color=WHITE, max_tip_length_to_length_ratio=0.04),
                    Arrow([GX0, GY0, 0], [GX0, GY1 + 0.15, 0], buff=0, stroke_width=3, color=WHITE, max_tip_length_to_length_ratio=0.05)).set_opacity(0.6)
        self.reveal(ax, 0.3)
        self.reveal(L("speed", 18, WHITE).move_to([GX0 + 0.45, GY1 + 0.35, 0]), 0.4)
        self.reveal(L("time", 18, WHITE).move_to([GX1 - 0.2, GY0 - 0.3, 0]), 0.4)

        def ypix(v):
            return GY0 + (GY1 - GY0) * v / 60.0

        def xpix(tt):
            return GX0 + (GX1 - GX0) * (tt - JUMP) / (26 - JUMP)

        def scene():
            tt = t.get_value(); g = VGroup(); a = stage(tt, 0.1, 0.6)
            v = v_at(tt); vt = VTN[min(int(tt / 0.01), len(V) - 1)] or VT1
            # air streaks rushing past (speed shown by how fast they move)
            off = sum(V[: int(tt / 0.01)]) * 0.01 * 0.06
            for k in range(14):
                x = -3.5 + (k % 7) * 0.5 + (0.2 if k >= 7 else 0)
                y = ((k * 0.73 + off) % 4.6) - 2.0
                ln = 0.08 + min(v / VT1, 1) * 0.5
                g.add(Line([x, y, 0], [x, y + ln, 0], stroke_color=WHITE, stroke_width=2, stroke_opacity=0.35 * a))
            ch = stage(tt, CHUTE, 0.6)
            g.add(diver(a, ch))
            # forces
            kw = stage(tt, 1.2, 0.5)
            if kw > 1e-3:
                W = 1.1; D = min(W * (v / vt) ** 2, 1.5)
                g.add(Arrow([SX - 1.3, SY, 0], [SX - 1.3, SY - W, 0], buff=0, stroke_width=8, color=PINK, max_tip_length_to_length_ratio=0.25).set_opacity(kw))
                g.add(fo(L("weight", 18, PINK, BOLD).move_to([SX - 1.3, SY - W - 0.25, 0]), kw))
                if D > 0.05:
                    g.add(Arrow([SX - 1.3, SY + 0.05, 0], [SX - 1.3, SY + 0.05 + D, 0], buff=0, stroke_width=8, color=CYAN,
                                max_tip_length_to_length_ratio=min(0.25, 0.25 / max(D, 0.3))).set_opacity(kw))
                    g.add(fo(L("air drag", 18, CYAN, BOLD).move_to([SX - 1.3, SY + 0.3 + D, 0]), kw * stage(tt, 2.0, 0.5)))
            g.add(fo(VGroup(L(f"{v * 3.6:.0f}", 30, AMBER, BOLD), L("km/h", 18, WHITE)).arrange(RIGHT, buff=0.12).move_to([SX + 0.2, -1.6, 0]), stage(tt, 1.2, 0.5)))
            # speed graph
            if tt > JUMP:
                n = int((tt - JUMP) / 0.05)
                pts = [[xpix(JUMP + i * 0.05), ypix(v_at(JUMP + i * 0.05)), 0] for i in range(n + 1)]
                if len(pts) > 1:
                    g.add(VMobject(stroke_color=AMBER, stroke_width=4, stroke_opacity=a).set_points_as_corners(pts))
            kt = stage(tt, 7.0, 0.6)
            if kt > 1e-3:
                g.add(DashedLine([GX0, ypix(VT1), 0], [GX1, ypix(VT1), 0], dash_length=0.08, stroke_color=WHITE, stroke_width=2, stroke_opacity=0.6 * kt))
                g.add(fo(L("terminal velocity ≈ 200 km/h", 17, WHITE).move_to([2.2, ypix(VT1) + 0.22, 0]), kt))
            kc = stage(tt, 12.5, 0.6)
            if kc > 1e-3:
                g.add(fo(L("parachute ≈ 20 km/h", 17, GREEN).move_to([2.68, ypix(VT2) + 0.3, 0]), kc))
            return g
        self.add(fast_redraw(scene))
        self.reveal(VGroup(L("top speed when", 19, WHITE), L("drag = weight", 22, GREEN, BOLD)).arrange(RIGHT, buff=0.2).move_to([0, -2.6, 0]), 8.0)
