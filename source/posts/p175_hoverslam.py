import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template2 import *
from space import rocket

G, TW = 9.8, 2.5
DEC = G * (TW - 1)                       # net deceleration with the engine on
V0, H0 = 200.0, 3000.0
H_IGN = V0 ** 2 / (2 * DEC)
T_IGN = (H0 - H_IGN) / V0
T_LAND = T_IGN + V0 / DEC
VT0, VT1 = 0.6, 10.2                     # video span of the descent
BX, GND, TOPY = -2.6, -2.35, 1.0
GX0, GX1, GY0, GY1 = -0.55, 3.45, -2.35, 1.6


def descent(ts):
    if ts < T_IGN:
        return H0 - V0 * ts, V0
    u = min(ts - T_IGN, V0 / DEC)
    return H_IGN - V0 * u + 0.5 * DEC * u * u, V0 - DEC * u


def sim_t(tv):
    return np.clip((tv - VT0) / (VT1 - VT0), 0, 1) * T_LAND


def hy(h):
    return GND + h / H0 * (TOPY - GND)


def gp(h, v):
    return np.array([GX0 + h / H0 * (GX1 - GX0 - 0.2), GY0 + v / 220 * (GY1 - GY0)])


def burn_curve(h_ign, n=80):
    """speed vs height once the engine lights at h_ign (falling at V0)."""
    us = np.linspace(0, V0 / DEC, n)
    hs = h_ign - V0 * us + 0.5 * DEC * us * us
    vs = V0 - DEC * us
    m = hs >= 0
    return hs[m], vs[m]


class P175Hoverslam(WonderLoop2):
    SUBJECT = "Physics"
    TOPIC = "Hoverslam Landing"
    HOOK = ("The hoverslam: a returning booster's engine is so powerful that even at its lowest setting it pushes harder "
            "than the booster weighs, so it can't hover. It must light at exactly the right moment, so its speed reaches "
            "zero just as it touches the ground. Too early and it stops in mid-air; too late and it crashes.")
    CAPS = [("falling at about 700 km/h, the engine is still off", WHITE, 0.3, 4.4),
            ("light it at just the right height…", AMBER, 4.5, 10.3),
            ("…speed hits zero exactly at the ground", GREEN, 10.4, 99)]
    FACTS = [("its engine can't throttle low enough to hover", WHITE),
             ("light too early: it stops in mid-air and starts to climb", CYAN),
             ("light too late: it hits the ground still moving", PINK)]

    def build(self):
        t = self.t
        self.reveal(VGroup(Line([BX - 0.9, GND, 0], [BX + 0.9, GND, 0], stroke_color=WHITE, stroke_width=5),
                           Rectangle(width=1.1, height=0.08, stroke_width=0).set_fill(AMBER, 0.9).move_to([BX, GND - 0.06, 0]),
                           L("pad", 16, AMBER).move_to([BX - 0.75, GND + 0.2, 0])), 0.1)
        self.reveal(VGroup(Arrow([GX0, GY0, 0], [GX1, GY0, 0], buff=0, stroke_width=3, color=WHITE, max_tip_length_to_length_ratio=0.03),
                           Arrow([GX0, GY0, 0], [GX0, GY1 + 0.15, 0], buff=0, stroke_width=3, color=WHITE, max_tip_length_to_length_ratio=0.06),
                           L("height", 16, WHITE).move_to([GX1 - 0.4, GY0 - 0.25, 0]),
                           L("speed", 16, WHITE).move_to([GX0 + 0.45, GY1 + 0.3, 0]),
                           L("ground", 15, WHITE).move_to([GX0, GY0 - 0.25, 0])), 0.3)

        def scene():
            tt = t.get_value(); g = VGroup()
            ts = sim_t(tt); h, v = descent(ts)
            on = ts >= T_IGN and ts < T_LAND - 0.05
            legs = stage(h, 900, -600) if False else np.clip((900 - h) / 600, 0, 1)
            c = np.array([BX, hy(h) + 0.62])
            g.add(rocket(c, h=1.2, w=0.3, fuel=0.12, flame=1.0 if on else 0.0, t=tt, op=stage(tt, 0.1, 0.4), fuel_col=AMBER))
            for s in (-1, 1):
                foot = c + np.array([s * (0.15 + 0.3 * legs), -0.6 - 0.05 * legs])
                g.add(Line([c[0] + s * 0.14, c[1] - 0.3, 0], [*foot, 0], stroke_color=WHITE, stroke_width=3).set_stroke(opacity=legs))
            if not on and ts < T_IGN:
                for k in range(3):
                    x = BX + (k - 1) * 0.3
                    y1 = min(c[1] + 1.25, 2.45)
                    if y1 > c[1] + 0.8:
                        g.add(Line([x, c[1] + 0.75, 0], [x, y1, 0], stroke_color=WHITE, stroke_width=2, stroke_opacity=0.4 * stage(tt, 0.3, 0.4)))
            g.add(fo(VGroup(L(f"{h:,.0f} m", 19, WHITE, BOLD), L(f"{v * 3.6:,.0f} km/h", 19, GREEN, BOLD)).arrange(DOWN, buff=0.06)
                     .move_to([BX + 1.15, max(c[1] + 0.2, -1.7), 0]), stage(tt, 0.5, 0.4)))
            # graph: speed against height
            hs = np.linspace(H0, max(h, 0), 2)
            pts = [gp(H0, V0), gp(max(h, H_IGN), V0)]
            g.add(Line([*pts[0], 0], [*pts[1], 0], stroke_color=GREEN, stroke_width=5).set_stroke(opacity=stage(tt, 0.5, 0.4)))
            if ts >= T_IGN:
                bh, bv = burn_curve(H_IGN)
                m = bh >= h - 1e-6
                if m.sum() > 1:
                    P = np.array([gp(a_, b_) for a_, b_ in zip(bh[m], bv[m])])
                    g.add(VMobject(stroke_color=GREEN, stroke_width=5).set_points_as_corners(np.c_[P, np.zeros(len(P))]))
            g.add(Dot([*gp(h, v), 0], radius=0.09, color=GREEN).set_opacity(stage(tt, 0.5, 0.4)))
            ki = stage(tt, VT0 + T_IGN / T_LAND * (VT1 - VT0), 0.4)
            if ki > 1e-3:
                p = gp(H_IGN, V0)
                g.add(Dot([*p, 0], radius=0.1, color=AMBER).set_opacity(ki))
                g.add(fo(L("light engine", 17, AMBER, BOLD).next_to([*p, 0], UP, buff=0.15), ki))
            # too early / too late ghosts
            for h_i, col, name, st in ((2300.0, CYAN, "too early", 11.0), (850.0, PINK, "too late", 11.8)):
                k = stage(tt, st, 0.6)
                if k > 1e-3:
                    bh, bv = burn_curve(h_i)
                    P = np.array([gp(H0, V0)] + [gp(a_, b_) for a_, b_ in zip(bh, bv)])
                    g.add(DashedVMobject(VMobject().set_points_as_corners(np.c_[P, np.zeros(len(P))]), num_dashes=40).set_stroke(col, 3, opacity=0.9 * k))
                    end = P[-1]
                    lab = L(name, 17, col, BOLD)
                    lab.next_to([*end, 0], DOWN if col == CYAN else LEFT, buff=0.15)
                    g.add(fo(lab, k))
            return g
        self.add(fast_redraw(scene))
