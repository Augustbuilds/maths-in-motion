import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template2 import *

TX = -2.55                                 # thermometer x
TY0, TY1 = -2.55, 2.25                     # -273 °C .. +30 °C


def ty(c):
    return TY0 + (c + 273) / 303 * (TY1 - TY0)


MARKS = [(20, "room", WHITE, 0.6), (-78, "dry ice", WHITE, 1.1), (-162, "methane boils", CYAN, 1.6),
         (-183, "oxygen boils", AMBER, 2.1), (-253, "hydrogen boils", GREEN, 2.6), (-273, "absolute zero", PINK, 3.1)]
KX, KW, KB, KT = 2.3, 1.8, -2.35, 1.35    # tank
rng = np.random.default_rng(9)
BUBS = [(rng.uniform(0, 30), rng.uniform(-0.75, 0.75), rng.uniform(0.04, 0.08)) for _ in range(140)]
PUFFS = [(5.2 + 0.55 * k, rng.uniform(-0.15, 0.15)) for k in range(40)]


def level(t):
    """liquid level 0..1: boils down from 4.8, topped back up from 10.5."""
    drop = 0.18 * stage(t, 5.0, 4.6)
    refill = 0.18 * stage(t, 10.6, 2.5)
    return 0.82 - drop + refill


class P170Cryogenic(WonderLoop2):
    SUBJECT = "Physics"
    TOPIC = "Cryogenic Propellants & Boil-Off"
    HOOK = ("Rocket propellants are cryogenic: liquid methane at −162 °C, liquid oxygen at −183 °C, liquid hydrogen at "
            "−253 °C. Even in insulated tanks, heat leaks in and they constantly boil away, so rockets vent the gas and "
            "keep topping up their tanks right until the moment of launch.")
    CAPS = [("rocket fuels are liquids colder than −160 °C", WHITE, 0.3, 4.7),
            ("heat leaks in: the liquid boils away and vents", PINK, 4.8, 10.3),
            ("so the tanks keep topping up until launch", GREEN, 10.4, 99)]
    FACTS = [("that white cloud at the launch pad is venting oxygen", WHITE),
             ("chilling propellant extra-cold packs more into the same tank", CYAN),
             ("hydrogen is so cold it can freeze the air around its pipes", GREEN)]

    def build(self):
        t = self.t
        # thermometer scale
        self.reveal(VGroup(RoundedRectangle(corner_radius=0.12, width=0.26, height=TY1 - TY0 + 0.2, stroke_color=WHITE, stroke_width=3).move_to([TX, (TY0 + TY1) / 2, 0]),
                           Rectangle(width=0.12, height=TY1 - TY0, stroke_width=0).set_fill(CYAN, 0.45).move_to([TX, (TY0 + TY1) / 2, 0])), 0.2)
        for c, name, col, st in MARKS:
            y = ty(c)
            self.reveal(VGroup(Line([TX + 0.15, y, 0], [TX + 0.4, y, 0], stroke_color=col, stroke_width=3),
                               L(f"{c} °C", 18, col, BOLD).next_to([TX + 0.45, y, 0], RIGHT, buff=0.05),
                               L(name, 16, col).next_to([TX + 1.55, y, 0], RIGHT, buff=0.05)), st)

        def tank():
            tt = t.get_value(); g = VGroup(); a = stage(tt, 0.4, 0.6)
            lv = level(tt)
            ly = KB + 0.08 + (KT - KB - 0.16) * lv
            g.add(RoundedRectangle(corner_radius=0.45, width=KW, height=KT - KB, stroke_color=WHITE, stroke_width=4).move_to([KX, (KT + KB) / 2, 0]))
            g.add(RoundedRectangle(corner_radius=0.38, width=KW - 0.16, height=ly - KB - 0.06, stroke_width=0).set_fill(AMBER, 0.9)
                  .move_to([KX, (ly + KB + 0.06) / 2, 0]))
            g.add(L("liquid oxygen", 18, BLACK, BOLD).move_to([KX, KB + 0.45, 0]))
            g.add(L("−183 °C", 18, BLACK, BOLD).move_to([KX, KB + 0.8, 0]))
            # vent valve
            g.add(Rectangle(width=0.18, height=0.35, stroke_width=0).set_fill(WHITE, 0.9).move_to([KX, KT + 0.15, 0]))
            # heat leaking in from both sides
            kh = stage(tt, 4.9, 0.5)
            if kh > 1e-3:
                for s in (-1, 1):
                    for j in range(3):
                        y = -1.5 + 0.95 * j
                        ph = (tt * 0.7 + j * 0.33 + (0.5 if s > 0 else 0)) % 1.0
                        x0 = KX + s * (KW / 2 + 0.85 - 0.55 * ph)
                        g.add(Arrow([x0, y, 0], [x0 - s * 0.45, y, 0], buff=0, stroke_width=6, color=PINK,
                                    max_tip_length_to_length_ratio=0.4).set_opacity(kh * np.sin(np.pi * ph)))
                g.add(fo(L("heat", 18, PINK, BOLD).move_to([KX - KW / 2 - 0.6, 1.0, 0]), kh))
            # boiling bubbles
            kb = stage(tt, 4.9, 0.6)
            for t0, dx, r in BUBS:
                u = (tt - t0) % 30
                yb = KB + 1.05 + 0.8 * u
                if yb > ly - r or u < 0:
                    continue
                g.add(Circle(r * 1.3, stroke_color=BLACK, stroke_width=2).set_fill(WHITE, 0.9).move_to([KX + dx, yb, 0]).set_stroke(opacity=kb).set_fill(opacity=0.9 * kb))
            # vented gas
            for t0, dx in PUFFS:
                u = tt - t0
                if 0 <= u <= 2.0:
                    g.add(Circle(0.1 + 0.12 * u, stroke_width=0).set_fill(WHITE, 0.45 * (1 - u / 2.0)).move_to([KX + dx + 0.3 * u, KT + 0.4 + 0.25 * u, 0]))
            kv = stage(tt, 5.4, 0.5)
            g.add(fo(L("vent", 18, WHITE, BOLD).move_to([KX + 0.65, KT + 0.18, 0]), kv))
            # top-up line
            ku = stage(tt, 10.6, 0.5)
            if ku > 1e-3:
                g.add(fo(VGroup(Line([KX + KW / 2 + 0.6, KB - 0.25, 0], [KX + 0.3, KB - 0.25, 0], stroke_color=AMBER, stroke_width=6),
                                Line([KX + 0.3, KB - 0.25, 0], [KX + 0.3, KB, 0], stroke_color=AMBER, stroke_width=6)), ku))
                for k in range(5):
                    s_ = ((tt * 0.8 + k / 5) % 1.0)
                    x = KX + KW / 2 + 0.6 - s_ * (KW / 2 + 0.3)
                    g.add(Dot([x, KB - 0.25, 0], radius=0.06, color=WHITE).set_opacity(ku))
                g.add(fo(L("top-up", 17, AMBER, BOLD).move_to([KX + KW / 2 + 0.3, KB - 0.55, 0]), ku))
            return fo(g, a)
        self.add(fast_redraw(tank))
