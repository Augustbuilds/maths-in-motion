import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template2 import *

SUN = np.array([0.45, -0.3])
R1, R2 = 1.42, 1.42 * 1.524
P1 = 8.0                                   # video seconds per Earth year
P2 = P1 * 1.881
A = (R1 + R2) / 2; EC = (R2 - R1) / (R2 + R1)
PT = P1 * (A / R1) ** 1.5
TL = 4.8; TA = TL + PT / 2
TH_E0 = np.pi - 2 * np.pi / P1 * TL         # Earth sits at the left (angle pi) at launch
TH_M0 = np.pi + np.radians(44) - 2 * np.pi / P2 * TL


def planet(th0, P, t):
    th = th0 + 2 * np.pi / P * t
    return SUN + R1 * 0 + np.array([np.cos(th), np.sin(th)]), th


def pos(r, th):
    return SUN + r * np.array([np.cos(th), np.sin(th)])


def ship(t):
    if t <= TL:
        th = TH_E0 + 2 * np.pi / P1 * t
        return pos(R1, th)
    if t >= TA:
        th = TH_M0 + 2 * np.pi / P2 * t
        return pos(R2, th)
    M = 2 * np.pi * (t - TL) / PT
    E = M
    for _ in range(30):
        E = E - (E - EC * np.sin(E) - M) / (1 - EC * np.cos(E))
    nu = 2 * np.arctan2(np.sqrt(1 + EC) * np.sin(E / 2), np.sqrt(1 - EC) * np.cos(E / 2))
    r = A * (1 - EC * np.cos(E))
    return pos(r, np.pi + nu)


class P180Hohmann(WonderLoop2):
    SUBJECT = "Space"
    TOPIC = "Hohmann Transfer Orbit"
    HOOK = ("The Hohmann transfer is the cheapest way to get from Earth to Mars. One burn stretches your orbit around the Sun "
            "into an ellipse that just touches Mars's orbit on the far side. You coast half way round, about eight and a "
            "half months, and if you launched at the right moment, Mars is right there when you arrive.")
    CAPS = [("Earth and Mars circle the Sun at different speeds", WHITE, 0.3, 4.7),
            ("one burn: your orbit stretches out to reach Mars's", CYAN, 4.8, 10.4),
            ("half an orbit later, Mars arrives right on time", GREEN, 10.5, 99)]
    FACTS = [("Walter Hohmann worked it out in 1925", WHITE),
             ("launch when Mars is about 44° ahead of Earth", AMBER),
             ("the trip takes about 8½ months, one way", CYAN)]

    def build(self):
        t = self.t
        self.reveal(VGroup(Circle(0.3, stroke_width=0).set_fill(AMBER, 1).move_to([*SUN, 0]),
                           Circle(0.42, stroke_width=0).set_fill(AMBER, 0.2).move_to([*SUN, 0]),
                           DashedVMobject(Circle(R1).move_to([*SUN, 0]), num_dashes=60).set_stroke(CYAN, 2, opacity=0.5),
                           DashedVMobject(Circle(R2).move_to([*SUN, 0]), num_dashes=80).set_stroke(PINK, 2, opacity=0.5)), 0.1)

        def scene():
            tt = t.get_value(); g = VGroup()
            pe = pos(R1, TH_E0 + 2 * np.pi / P1 * tt); pm = pos(R2, TH_M0 + 2 * np.pi / P2 * tt)
            # transfer ellipse
            ke = stage(tt, TL - 0.4, 0.5)
            if ke > 1e-3:
                ths = np.linspace(0, np.pi, 80)
                pts = [SUN + A * (1 - EC * EC) / (1 + EC * np.cos(n)) * np.array([np.cos(np.pi + n), np.sin(np.pi + n)]) for n in ths]
                g.add(DashedVMobject(VMobject().set_points_smoothly([[*p, 0] for p in pts]), num_dashes=40).set_stroke(GREEN, 3, opacity=0.8 * ke))
            g.add(Circle(0.16, stroke_width=0).set_fill(CYAN, 1).move_to([*pe, 0]))
            g.add(Circle(0.13, stroke_width=0).set_fill(PINK, 1).move_to([*pm, 0]))
            g.add(L("Earth", 17, CYAN, BOLD).move_to([*(pe + (pe - SUN) / np.linalg.norm(pe - SUN) * 0.42), 0]))
            g.add(L("Mars", 17, PINK, BOLD).move_to([*(pm + (pm - SUN) / np.linalg.norm(pm - SUN) * 0.42), 0]))
            # the ship
            ks = stage(tt, TL - 0.6, 0.4)
            ps = ship(tt)
            if ks > 1e-3:
                g.add(Dot([*ps, 0], radius=0.075, color=WHITE).set_opacity(ks))
                if TL <= tt <= TA:
                    p0 = ship(max(TL, tt - 1.2))
                    trail = [ship(x) for x in np.linspace(TL, tt, 40)]
                    g.add(VMobject(stroke_color=WHITE, stroke_width=3).set_points_smoothly([[*p, 0] for p in trail]) if len(trail) > 2 else VGroup())
            # burns
            for tb, lab in ((TL, "burn 1"), (TA, "burn 2")):
                kb = stage(tt, tb - 0.1, 0.2) * (1 - stage(tt, tb + 0.9, 0.4))
                if kb > 1e-3:
                    p = ship(tb); d = np.array([-(p - SUN)[1], (p - SUN)[0]]); d /= np.linalg.norm(d)
                    g.add(Arrow([*p, 0], [*(p + d * 0.7), 0], buff=0.1, stroke_width=6, color=AMBER, max_tip_length_to_length_ratio=0.3).set_opacity(kb))
                    g.add(fo(L(lab, 19, AMBER, BOLD).move_to([*(p + d * 0.35 + (p - SUN) / np.linalg.norm(p - SUN) * 0.95), 0]), kb))
            # launch window angle
            kw = stage(tt, 2.6, 0.5) * (1 - stage(tt, TL + 0.8, 0.4))
            if kw > 1e-3:
                a0 = TH_E0 + 2 * np.pi / P1 * tt; a1 = TH_M0 + 2 * np.pi / P2 * tt
                g.add(Arc(radius=0.9, start_angle=a0, angle=(a1 - a0) % (2 * np.pi), arc_center=[*SUN, 0], stroke_color=AMBER, stroke_width=4).set_stroke(opacity=kw))
                g.add(fo(L(f"{np.degrees((a1 - a0) % (2 * np.pi)):.0f}°", 19, AMBER, BOLD).move_to([*pos(1.15, (a0 + a1) / 2 if a1 > a0 else a0 + ((a1 - a0) % (2 * np.pi)) / 2), 0]), kw))
            # trip clock
            kc = stage(tt, TL, 0.4)
            months = np.clip((tt - TL) / (TA - TL), 0, 1) * 8.5
            g.add(fo(VGroup(L("days in flight", 17, WHITE), L(f"{months * 30.4:.0f}", 26, GREEN, BOLD)).arrange(DOWN, buff=0.08).move_to([-2.85, 1.9, 0]), kc))
            return g
        self.add(fast_redraw(scene))
