import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template2 import *

CY = -0.35; HW = 0.9                     # channel centre line and half-width
XA, XE = -3.0, 1.0                      # anode, exit
rng = np.random.default_rng(10)
NG = 150
LANE = rng.uniform(-0.75, 0.75, NG); XI = rng.uniform(-0.1, 0.8, NG); PH = rng.uniform(0, 1, NG)
SPREAD = rng.uniform(-0.35, 0.35, NG)
V_GAS, V_ION = 0.5, 3.2
T_IN = (XI - XA) / V_GAS
T_OUT = (5.0 - XI) / V_ION
PER = T_IN + T_OUT
NE = 26
E_X = rng.uniform(0.0, 0.9, NE); E_Y = rng.uniform(-0.7, 0.7, NE); E_PH = rng.uniform(0, 6.28, NE)


def particle(i, t):
    u = (t + PH[i] * PER[i]) % PER[i]
    if u < T_IN[i]:
        return np.array([XA + V_GAS * u, CY + LANE[i]]), False
    w = u - T_IN[i]
    x = XI[i] + V_ION * w
    y = CY + LANE[i] + SPREAD[i] * max(x - XE, 0)
    return np.array([x, y]), True


class P188HallThruster(WonderLoop2):
    SUBJECT = "Physics"
    TOPIC = "Hall-Effect Ion Thruster"
    HOOK = ("A Hall-effect thruster pushes a satellite with charged gas. Atoms of krypton or xenon drift into a ring-shaped "
            "channel, where electrons trapped by a magnetic field knock electrons off them. The now-charged ions are flung "
            "out by an electric field at over 20 km/s: a tiny push, but it needs far less propellant than a chemical rocket.")
    CAPS = [("gas atoms drift into a narrow channel", WHITE, 0.3, 4.7),
            ("trapped electrons knock them into charged ions", CYAN, 4.8, 9.6),
            ("an electric field flings the ions out at 20+ km/s", GREEN, 9.7, 99)]
    FACTS = [("the push is tiny: about the weight of a coin or two", WHITE),
             ("but it can keep pushing for months on a little gas", AMBER),
             ("thousands of satellites use them to raise their orbits", CYAN)]

    def build(self):
        t = self.t
        walls = VGroup()
        for s in (-1, 1):
            walls.add(Rectangle(width=XE - XA, height=0.22, stroke_width=0).set_fill(WHITE, 0.75).move_to([(XA + XE) / 2, CY + s * (HW + 0.11), 0]))
            walls.add(VGroup(Rectangle(width=0.7, height=0.4, stroke_width=0).set_fill(PINK if s > 0 else CYAN, 0.85).move_to([XE - 0.5, CY + s * (HW + 0.45), 0]),
                             L("N" if s > 0 else "S", 18, BLACK, BOLD).move_to([XE - 0.5, CY + s * (HW + 0.45), 0])))
        walls.add(Rectangle(width=0.16, height=2 * HW, stroke_width=0).set_fill(AMBER, 0.9).move_to([XA - 0.08, CY, 0]))
        walls.add(L("+", 30, AMBER, BOLD).move_to([XA - 0.4, CY, 0]))
        self.reveal(walls, 0.1)
        self.reveal(VGroup(L("gas in", 16, WHITE).move_to([XA + 0.6, CY + HW + 0.45, 0]),
                           L("magnets", 16, WHITE).move_to([XE - 0.5, CY + HW + 0.95, 0])), 0.6)

        def scene():
            tt = t.get_value(); g = VGroup(); a = stage(tt, 0.2, 0.6)
            # ionisation glow + E-field arrow
            kz = stage(tt, 4.8, 0.6)
            g.add(Rectangle(width=1.0, height=2 * HW, stroke_width=0).set_fill(CYAN, (0.12 + 0.05 * np.sin(5 * tt)) * kz).move_to([0.45, CY, 0]))
            ke = stage(tt, 9.8, 0.5)
            g.add(fo(VGroup(Arrow([-1.9, CY - HW - 0.65, 0], [0.4, CY - HW - 0.65, 0], buff=0, stroke_width=5, color=GREEN, max_tip_length_to_length_ratio=0.12),
                            L("electric field", 17, GREEN, BOLD).move_to([-0.75, CY - HW - 0.95, 0])), ke))
            # gas atoms and ions
            ion_on = stage(tt, 4.8, 0.8)
            for i in range(NG):
                p, ionised = particle(i, tt)
                if ionised and ion_on < 0.5:
                    p = np.array([XA + V_GAS * ((tt + PH[i] * PER[i]) % T_IN[i]), CY + LANE[i]]); ionised = False
                if p[0] > 3.95:
                    continue
                if ionised:
                    tail = 0.06 + 0.25 * min(1, (p[0] - XI[i]) / 1.5)
                    g.add(Line([p[0] - tail, p[1], 0], [p[0], p[1], 0], stroke_color=PINK, stroke_width=4, stroke_opacity=a))
                    g.add(Dot([*p, 0], radius=0.05, color=PINK).set_opacity(a))
                else:
                    g.add(Dot([*p, 0], radius=0.045, color=WHITE).set_opacity(0.7 * a))
            # trapped electrons circling near the exit
            kt = stage(tt, 4.8, 0.6)
            for j in range(NE):
                c = np.array([E_X[j], CY + E_Y[j]])
                p = c + 0.09 * np.array([np.cos(9 * tt + E_PH[j]), np.sin(9 * tt + E_PH[j])])
                g.add(Dot([*p, 0], radius=0.035, color=CYAN).set_opacity(kt))
            # cathode outside spraying electrons into the plume
            kc = stage(tt, 9.8, 0.5)
            cat = np.array([1.75, CY + HW + 0.85])
            g.add(fo(Rectangle(width=0.5, height=0.2, stroke_width=0).set_fill(WHITE, 0.8).move_to([*cat, 0]), a))
            g.add(fo(L("cathode", 15, WHITE).move_to([cat[0], cat[1] + 0.3, 0]), a))
            for j in range(6):
                ph = (tt * 0.9 + j / 6) % 1.0
                p = cat + np.array([0.3 + 1.4 * ph, -1.0 * ph - 0.1])
                g.add(Dot([*p, 0], radius=0.035, color=CYAN).set_opacity(kc * (1 - ph)))
            # legend
            kl = stage(tt, 5.2, 0.5)
            g.add(fo(VGroup(VGroup(Dot(radius=0.06, color=WHITE), L("gas atom", 16, WHITE)).arrange(RIGHT, buff=0.1),
                            VGroup(Dot(radius=0.06, color=CYAN), L("electron", 16, CYAN)).arrange(RIGHT, buff=0.1),
                            VGroup(Dot(radius=0.06, color=PINK), L("ion", 16, PINK)).arrange(RIGHT, buff=0.1))
                     .arrange(RIGHT, buff=0.4).move_to([-0.9, 2.15, 0]), kl))
            kv = stage(tt, 10.4, 0.5)
            g.add(fo(VGroup(L("exhaust", 17, WHITE), L("~20 km/s", 24, PINK, BOLD), L("chemical: ~4", 16, WHITE)).arrange(DOWN, buff=0.06).move_to([2.85, -1.75, 0]), kv))
            return g
        self.add(fast_redraw(scene))
