import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template2 import *

EY = 1.75
GX0, GX1, GY0, GY1 = -3.0, 3.3, -2.75, -0.95
OF0, OF1 = 2.0, 5.0


def isp(of):
    """qualitative methane/oxygen vacuum Isp curve, peaking slightly fuel-rich."""
    return 1 - 0.55 * ((of - 3.5) / 1.5) ** 2 - 0.06 * np.maximum(of - 3.5, 0) ** 2


def gp(of, v):
    lo, hi = isp(5.0) - 0.05, 1.02
    return np.array([GX0 + (of - OF0) / (OF1 - OF0) * (GX1 - GX0 - 0.3), GY0 + (v - lo) / (hi - lo) * (GY1 - GY0)])


def atom(c, r, col, op):
    return Circle(r, stroke_color=BLACK, stroke_width=2).set_fill(col, op).move_to([*c, 0]).set_stroke(opacity=op)


def mol(kind, c, op, s=1.0):
    c = np.array(c); g = VGroup()
    if kind == "CH4":
        for d in ((-1, 1), (1, 1), (-1, -1), (1, -1)):
            g.add(atom(c + np.array(d) * 0.17 * s, 0.1 * s, WHITE, op))
        g.add(atom(c, 0.2 * s, CYAN, op))
    elif kind == "O2":
        g.add(atom(c + [-0.13 * s, 0], 0.17 * s, AMBER, op), atom(c + [0.13 * s, 0], 0.17 * s, AMBER, op))
    elif kind == "CO2":
        g.add(atom(c + [-0.3 * s, 0], 0.17 * s, AMBER, op), atom(c + [0.3 * s, 0], 0.17 * s, AMBER, op), atom(c, 0.2 * s, CYAN, op))
    else:
        g.add(atom(c + [-0.2 * s, -0.13 * s], 0.1 * s, WHITE, op), atom(c + [0.2 * s, -0.13 * s], 0.1 * s, WHITE, op), atom(c, 0.17 * s, AMBER, op))
    return g


class P169OFRatio(WonderLoop2):
    SUBJECT = "Chemistry"
    TOPIC = "Oxidiser-to-Fuel Ratio"
    HOOK = ("Oxidiser-to-fuel ratio: a rocket carries its own oxygen. Burning methane completely takes two oxygen molecules "
            "per methane, about 4 kg of oxygen for every kilogram of fuel. Yet engines run a little fuel-rich: lighter "
            "exhaust molecules fly out faster, and the cooler flame spares the engine.")
    CAPS = [("methane + 2 oxygen → carbon dioxide + 2 water", WHITE, 0.3, 4.7),
            ("by mass: 4 kg of oxygen for every 1 kg of methane", AMBER, 4.8, 9.6),
            ("engines run a bit fuel-rich: lighter, faster exhaust", GREEN, 9.7, 99)]
    FACTS = [("in space there's no air, so rockets carry their own oxygen", WHITE),
             ("about 3/4 of a methane rocket's propellant is oxygen", AMBER),
             ("a hydrogen engine runs best at about 6 kg of oxygen per kg", CYAN)]

    def build(self):
        t = self.t
        row = [("CH4", -3.25, 0.3), ("+", -2.6, 0.5), ("O2", -1.95, 0.7), ("O2", -1.1, 0.8), ("→", -0.3, 1.6),
               ("CO2", 0.7, 2.2), ("+", 1.55, 2.3), ("H2O", 2.15, 2.4), ("H2O", 3.0, 2.5)]

        def scene():
            tt = t.get_value(); g = VGroup()
            for kind, x, st in row:
                k = stage(tt, st, 0.5)
                if k < 1e-3:
                    continue
                if kind in ("+", "→"):
                    g.add(fo(L(kind, 30, WHITE, BOLD).move_to([x, EY, 0]), k))
                else:
                    wob = 0.04 * np.sin(2.2 * tt + x * 3)
                    g.add(mol(kind, (x, EY + wob), k, 1.22))
            kl = stage(tt, 2.9, 0.5)
            for txt, x in (("methane", -3.25), ("oxygen", -1.52), ("CO₂", 0.7), ("water", 2.58)):
                g.add(fo(L(txt, 16, WHITE).move_to([x, EY - 0.6, 0]), kl))
            # mass bars
            km = stage(tt, 5.0, 0.6)
            if km > 1e-3:
                sc = 0.055
                for i, (name, m, col, st) in enumerate((("methane", 16, CYAN, 5.0), ("oxygen", 64, AMBER, 5.6))):
                    y = 0.6 - 0.55 * i
                    w = m * sc * stage(tt, st, 0.9)
                    g.add(fo(L(name, 19, col, BOLD).move_to([-2.65, y, 0]), km))
                    if w > 1e-3:
                        g.add(Rectangle(width=w, height=0.34, stroke_width=0).set_fill(col, 0.85).move_to([-1.85 + w / 2, y, 0]))
                    g.add(fo(L(f"{m // 16} kg", 19, WHITE, BOLD).next_to([-1.85 + m * sc, y, 0], RIGHT, buff=0.15), stage(tt, st + 0.8, 0.4)))
                g.add(fo(L("ratio 4 : 1", 24, AMBER, BOLD).move_to([2.55, 0.6, 0]), stage(tt, 6.8, 0.5)))
            # Isp vs ratio graph
            kg = stage(tt, 9.8, 0.6)
            if kg > 1e-3:
                g.add(fo(VGroup(Arrow([GX0, GY0, 0], [GX1, GY0, 0], buff=0, stroke_width=3, color=WHITE, max_tip_length_to_length_ratio=0.03),
                                Arrow([GX0, GY0, 0], [GX0, GY1 + 0.2, 0], buff=0, stroke_width=3, color=WHITE, max_tip_length_to_length_ratio=0.12),
                                L("oxygen ÷ fuel", 16, WHITE).move_to([GX1 - 0.75, GY0 - 0.25, 0]),
                                L("efficiency", 16, GREEN).move_to([GX0 + 0.7, GY1 + 0.3, 0])), kg))
                for v in (2, 3, 4):
                    g.add(fo(L(str(v), 15, WHITE).move_to([gp(v, 0)[0], GY0 - 0.22, 0]), kg))
                n = stage(tt, 10.0, 1.4)
                ofs = np.linspace(OF0, OF0 + (OF1 - OF0) * max(n, 0.01), 80)
                pts = np.array([gp(o, isp(o)) for o in ofs])
                g.add(VMobject(stroke_color=GREEN, stroke_width=4).set_points_as_corners(np.c_[pts, np.zeros(len(pts))]))
                for of, col, txt, st, dy in ((4.0, PINK, "burns all fuel", 11.6, 0.0), (3.5, GREEN, "best: ~3.5", 12.3, 0.0)):
                    k = stage(tt, st, 0.5)
                    if k > 1e-3:
                        p = gp(of, isp(of))
                        g.add(DashedLine([p[0], GY0, 0], [*p, 0], dash_length=0.06, stroke_color=col, stroke_width=2.5, stroke_opacity=k))
                        g.add(Dot([*p, 0], radius=0.08, color=col).set_opacity(k))
                        g.add(fo(L(txt, 17, col, BOLD).next_to([p[0], p[1] + 0.28, 0], RIGHT if col == PINK else LEFT, buff=0.05), k))
            return g
        self.add(fast_redraw(scene))
