import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template2 import *

BX, BY0, LQ = 2.6, -2.55, 0.0         # beaker half-width, bottom, liquid top
ZX, CX = -1.6, 1.6                    # plates
PT, PB = 0.95, -2.2                   # plate top / bottom
WY = 2.15                             # wire height
BULB = np.array([0.0, WY])
T_FLOW = 4.7
PATH = [np.array(p) for p in ([ZX, PT], [ZX, WY], [CX, WY], [CX, PT])]
SEG = [np.linalg.norm(b - a) for a, b in zip(PATH, PATH[1:])]
PLEN = sum(SEG)
rng = np.random.default_rng(8)
IONS = [(T_FLOW + 0.42 * i, rng.uniform(-1.9, -0.3), rng.uniform(-0.5, 0.5)) for i in range(60)]
BUBS = [(T_FLOW + 0.6 + 0.23 * i, rng.uniform(-2.0, -0.4), rng.uniform(0.07, 0.12)) for i in range(100)]


def along(s):
    for a, b, L_ in zip(PATH, PATH[1:], SEG):
        if s <= L_:
            return a + (b - a) * s / L_
        s -= L_
    return PATH[-1]


def zinc_w(t):
    return 0.42 - 0.2 * stage(t, 9.5, 16.0)


class P145Battery(WonderLoop2):
    SUBJECT = "Chemistry"
    TOPIC = "How a Battery Works"
    HOOK = ("How a battery works: put zinc and copper in an acid, even lemon juice, and join them with a wire. Zinc "
            "lets go of electrons more easily than copper, so they flow through the wire, and that flow is electric "
            "current. The zinc slowly dissolves; when it's used up, the battery is flat.")
    CAPS = [("zinc and copper in an acid (even lemon juice)", WHITE, 0.3, 4.6),
            ("zinc lets go of electrons: they flow to the copper", GREEN, 4.7, 9.4),
            ("the zinc is eaten away: when it's gone, it's flat", AMBER, 9.5, 99)]
    FACTS = [("Alessandro Volta built the first battery in 1800", WHITE),
             ("the 'volt' is named after him", CYAN),
             ("phone batteries shuttle lithium ions instead of zinc", AMBER)]

    def build(self):
        t = self.t
        # beaker + acid
        self.reveal(Rectangle(width=2 * BX, height=LQ - BY0, stroke_width=0).set_fill(CYAN, 0.16).move_to([0, (LQ + BY0) / 2, 0]), 0.2)
        self.reveal(VMobject(stroke_color=WHITE, stroke_width=4).set_points_as_corners(
            [[-BX - 0.05, 0.6, 0], [-BX - 0.05, BY0 - 0.05, 0], [BX + 0.05, BY0 - 0.05, 0], [BX + 0.05, 0.6, 0]]), 0.2)
        self.reveal(L("acid", 19, CYAN).move_to([0, -2.25, 0]), 0.5)
        # copper plate (zinc is redrawn, it thins)
        self.reveal(Rectangle(width=0.42, height=PT - PB, stroke_width=0).set_fill(AMBER, 0.95).move_to([CX, (PT + PB) / 2, 0]), 0.5)
        self.reveal(L("copper", 20, AMBER, BOLD).move_to([CX + 0.62, PT + 0.28, 0]), 0.7)
        self.reveal(L("zinc", 20, WHITE, BOLD).move_to([ZX - 0.5, PT + 0.28, 0]), 0.7)
        self.draw(VMobject(stroke_color=WHITE, stroke_width=4).set_points_as_corners([[*p, 0] for p in PATH]), 1.0, 1.0)
        self.reveal(L("−", 34, WHITE, BOLD).move_to([ZX - 0.35, 1.55, 0]), 1.4)
        self.reveal(L("+", 30, WHITE, BOLD).move_to([CX + 0.35, 1.55, 0]), 1.4)

        def scene():
            tt = t.get_value(); g = VGroup(); a = stage(tt, 0.5, 0.6)
            w = zinc_w(tt)
            g.add(Rectangle(width=w, height=PT - PB, stroke_width=0).set_fill(WHITE, 0.75 * a).move_to([ZX, (PT + PB) / 2, 0]))
            # bulb
            glow = stage(tt, T_FLOW + 1.6, 0.8)
            g.add(Circle(0.34, stroke_color=WHITE, stroke_width=3).set_fill(AMBER, 0.15 + 0.8 * glow).move_to([*BULB, 0]).set_stroke(opacity=a))
            if glow > 1e-3:
                for k in range(8):
                    an = k * np.pi / 4 + 0.3 * np.sin(2 * tt)
                    d = np.array([np.cos(an), np.sin(an)])
                    if d[1] < -0.5:
                        continue
                    g.add(Line([*(BULB + d * 0.45), 0], [*(BULB + d * (0.62 + 0.05 * np.sin(6 * tt + k))), 0],
                               stroke_color=AMBER, stroke_width=4, stroke_opacity=glow))
            # electrons along the wire
            ke = stage(tt, T_FLOW, 0.5)
            if ke > 1e-3:
                off = (tt - T_FLOW) * 1.0
                n = int(PLEN / 0.5)
                for j in range(n + 1):
                    s = (off + j * 0.5) % (PLEN + 0.5)
                    if s > PLEN or (j * 0.5 > off and False):
                        continue
                    if s > off:          # the stream starts from the zinc end
                        continue
                    p = along(s)
                    g.add(Dot([*p, 0], radius=0.09, color=GREEN).set_opacity(ke))
                g.add(fo(L("electrons", 19, GREEN, BOLD).move_to([-0.92, WY - 0.62, 0]), ke))
                g.add(fo(Arrow([-1.3, WY - 0.3, 0], [-0.55, WY - 0.3, 0], buff=0, stroke_width=4, color=GREEN, max_tip_length_to_length_ratio=0.3), ke))
            # zinc ions leaving the plate
            for t0, y, dy in IONS:
                u = tt - t0
                if u < 0 or u > 4.5:
                    continue
                x = ZX + w / 2 + 0.15 + 0.55 * u + 0.08 * np.sin(3 * u + y * 7)
                yy = y + dy * u * 0.4
                f = min(1, u * 3) * (1 - smooth01((u - 3.5) / 1.0))
                g.add(Circle(0.11, stroke_color=WHITE, stroke_width=2.5).set_fill(BLACK, 0).set_stroke(opacity=f).move_to([x, yy, 0]))
            # hydrogen bubbles at the copper
            for t0, y, r in BUBS:
                u = tt - t0
                if u < 0:
                    continue
                yy = y + 0.75 * u
                if yy > LQ - r:
                    continue
                x = CX - 0.21 - 0.18 + 0.05 * np.sin(5 * u + y * 9)
                g.add(Circle(r, stroke_color=WHITE, stroke_width=2).set_fill(WHITE, 0.15).move_to([x, yy, 0]))
            # labels for what's in the acid
            kl = stage(tt, T_FLOW + 1.0, 0.5)
            g.add(fo(L("zinc ions", 18, WHITE).move_to([-0.3, -0.25, 0]), kl))
            g.add(fo(L("hydrogen bubbles", 18, WHITE).move_to([CX - 0.25, -2.85, 0]), kl))
            kz = stage(tt, 10.0, 0.6)
            g.add(fo(VGroup(Arrow([ZX - 0.9, -1.0, 0], [ZX - w / 2 - 0.05, -1.0, 0], buff=0, stroke_width=4, color=AMBER, max_tip_length_to_length_ratio=0.35)), kz))
            return g
        self.add(fast_redraw(scene))
