import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template2 import *

EC = np.array([0.0, -9.9]); RE = 8.4
HS = 1.13                                  # orbit radius factor (altitude exaggerated for clarity)
A0, A1 = np.radians(90 + 24), np.radians(90 - 24)
KM_ARC = 10000.0                           # ground distance between the cities
C_VAC, C_GLASS = 300000.0, 204000.0
T0 = 4.9; VS = 6.0 / (KM_ARC / C_GLASS * 1000)   # video seconds per millisecond (fibre race takes 6 s)


def pol(r, a):
    return EC + r * np.array([np.cos(a), np.sin(a)])


CITY_A, CITY_B = pol(RE, A0), pol(RE, A1)
SATS = [pol(RE * HS, a) for a in np.linspace(A0, A1, 6)]
SPACE_PATH = [CITY_A] + SATS + [CITY_B]
FIBRE_PATH = [pol(RE - 0.08, a) for a in np.linspace(A0, A1, 60)]


def plen(P):
    return sum(np.linalg.norm(b - a) for a, b in zip(P, P[1:]))


SCALE_KM = KM_ARC / plen(FIBRE_PATH)        # km per screen unit along the ground
SPACE_KM = KM_ARC * 1.1 + 2 * 550
T_FIBRE = KM_ARC / C_GLASS * 1000; T_SPACE = SPACE_KM / C_VAC * 1000


def along(P, f):
    L_ = plen(P) * np.clip(f, 0, 1)
    for a, b in zip(P, P[1:]):
        d = np.linalg.norm(b - a)
        if L_ <= d:
            return a + (b - a) * L_ / d
        L_ -= d
    return P[-1]


class P191LaserLinks(WonderLoop2):
    SUBJECT = "Physics"
    TOPIC = "Laser Links: Faster than Fibre"
    HOOK = ("Light is slower in glass. In an optical fibre it travels about a third slower than in empty space. So "
            "satellites passing data between them with lasers, through vacuum, can beat undersea cables over long "
            "distances, even though the signal climbs to orbit and back down.")
    CAPS = [("light in glass fibre is about ⅓ slower than in vacuum", WHITE, 0.3, 4.7),
            ("race: cable under the sea vs lasers between satellites", CYAN, 4.8, 11.3),
            ("over long distances, the space route wins", GREEN, 11.4, 99)]
    FACTS = [("glass slows light because its refractive index is about 1.47", WHITE),
             ("for traders and gamers, milliseconds matter", AMBER),
             ("laser links between satellites need no ground stations", CYAN)]

    def build(self):
        t = self.t
        self.reveal(VGroup(Circle(RE, stroke_color=CYAN, stroke_width=4).set_fill(CYAN, 0.18).move_to([*EC, 0])), 0.1)
        for c, name in ((CITY_A, "city A"), (CITY_B, "city B")):
            self.reveal(VGroup(Dot([*c, 0], radius=0.1, color=WHITE), L(name, 17, WHITE, BOLD).move_to([c[0], c[1] - 0.35, 0])), 0.3)

        def scene():
            tt = t.get_value(); g = VGroup()
            # speed bars (intro)
            kb = stage(tt, 0.6, 0.5)
            for i, (name, v, col) in enumerate((("vacuum", C_VAC, GREEN), ("glass fibre", C_GLASS, CYAN))):
                y = 2.15 - 0.5 * i
                w = 3.2 * v / C_VAC * stage(tt, 0.8 + 0.4 * i, 0.8)
                g.add(fo(L(name, 18, col, BOLD).next_to([-1.75, y, 0], LEFT, buff=0.15), kb))
                if w > 1e-3:
                    g.add(Rectangle(width=w, height=0.3, stroke_width=0).set_fill(col, 0.85).move_to([-1.7 + w / 2, y, 0]))
                g.add(fo(L(f"{v:,.0f} km/s", 17, WHITE).next_to([-1.7 + 3.2 * v / C_VAC, y, 0], RIGHT, buff=0.12), stage(tt, 1.6 + 0.4 * i, 0.4)))
            # routes
            kr = stage(tt, 4.6, 0.5)
            g.add(VMobject(stroke_color=CYAN, stroke_width=4, stroke_opacity=0.5 * kr).set_points_as_corners([[*p, 0] for p in FIBRE_PATH]))
            g.add(VMobject(stroke_color=GREEN, stroke_width=2.5, stroke_opacity=0.5 * kr).set_points_as_corners([[*p, 0] for p in SPACE_PATH]))
            for s in SATS:
                g.add(fo(VGroup(Rectangle(width=0.16, height=0.12, stroke_width=0).set_fill(WHITE, 1).move_to([*s, 0]),
                                Rectangle(width=0.42, height=0.06, stroke_width=0).set_fill(CYAN, 1).move_to([*s, 0])), kr))
            g.add(fo(L("undersea cable", 17, CYAN, BOLD).move_to([*(pol(RE - 0.5, np.pi / 2)), 0]), kr))
            g.add(fo(L("laser links", 17, GREEN, BOLD).move_to([*(pol(RE * HS + 0.4, np.pi / 2)), 0]), kr))
            # the race
            ms = max(tt - T0, 0) / VS
            for P, T, col, y, name in ((SPACE_PATH, T_SPACE, GREEN, -2.5, "space"), (FIBRE_PATH, T_FIBRE, CYAN, -2.95, "fibre")):
                if tt >= T0:
                    f = ms / T
                    p = along(P, f)
                    g.add(Dot([*p, 0], radius=0.12, color=col))
                    g.add(Circle(0.22, stroke_color=col, stroke_width=2).move_to([*p, 0]).set_stroke(opacity=0.5))
                done = ms >= T
                g.add(fo(VGroup(L(name, 19, col, BOLD), L(f"{min(ms, T):.0f} ms", 22, col, BOLD), L("✓" if False else "", 18, col)).arrange(RIGHT, buff=0.2)
                         .move_to([-0.6, y, 0]), kr))
            kw = stage(tt, T0 + T_SPACE * VS, 0.3)
            g.add(fo(L("arrives first!", 18, GREEN, BOLD).move_to([1.15, -2.5, 0]), kw))
            return g
        self.add(fast_redraw(scene))
