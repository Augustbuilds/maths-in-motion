import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template2 import *

MX0, MX1, MY0, MY1 = -3.8, 3.8, -1.45, 2.35
INC = np.radians(53); FOOT = np.radians(13)
PER = 9.0                                   # video seconds per orbit
STAGES = [(0.4, 1), (4.9, 4), (9.8, 10), (12.0, 20), (14.2, 32)]     # (time, number of orbital planes), 6 satellites per plane
EARTH_SPIN = 2 * np.pi / (PER * 16)
gl = np.radians(np.arange(-52, 53, 4)); gn = np.radians(np.arange(-180, 180, 4))
GLAT, GLON = np.meshgrid(gl, gn)
GV = np.stack([np.cos(GLAT) * np.cos(GLON), np.cos(GLAT) * np.sin(GLON), np.sin(GLAT)], -1).reshape(-1, 3)


def planes(t):
    n = 1
    for st, k in STAGES:
        if t >= st:
            n = k
    return n


def sats(t, nplanes):
    out = []
    for p in range(nplanes):
        raan = 2 * np.pi * p / nplanes
        for s in range(6):
            u = 2 * np.pi * (t / PER + s / 6 + p / (nplanes * 6) * 2)
            lat = np.arcsin(np.sin(INC) * np.sin(u))
            lon = raan + np.arctan2(np.cos(INC) * np.sin(u), np.cos(u)) - EARTH_SPIN * t
            lon = (lon + np.pi) % (2 * np.pi) - np.pi
            out.append((lat, lon))
    return np.array(out)


def mp(lat, lon):
    return np.array([MX0 + (lon + np.pi) / (2 * np.pi) * (MX1 - MX0), MY0 + (lat + np.pi / 2) / np.pi * (MY1 - MY0)])


def coverage(S):
    v = np.stack([np.cos(S[:, 0]) * np.cos(S[:, 1]), np.cos(S[:, 0]) * np.sin(S[:, 1]), np.sin(S[:, 0])], -1)
    cosang = GV @ v.T
    return float(np.mean(cosang.max(1) > np.cos(FOOT)))


class P190Constellation(WonderLoop2):
    SUBJECT = "Maths"
    TOPIC = "Satellite Constellation Coverage"
    HOOK = ("Why does internet from space need thousands of satellites? A satellite in low orbit is close enough for fast "
            "signals, but it only sees a small patch of Earth and races past in minutes. To keep at least one overhead "
            "everywhere, all the time, you have to tile the sky with them.")
    CAPS = [("one low satellite sees only a small patch", WHITE, 0.3, 4.8),
            ("more orbits, more satellites: the gaps shrink", CYAN, 4.9, 9.7),
            ("enough of them and one is always overhead", GREEN, 9.8, 99)]
    FACTS = [("low orbits: fast signals, but each pass lasts only minutes", WHITE),
             ("satellites at 550 km circle Earth in about 95 minutes", AMBER),
             ("tilted orbits cover the busiest latitudes most", CYAN)]

    def build(self):
        t = self.t
        grid = VGroup(Rectangle(width=MX1 - MX0, height=MY1 - MY0, stroke_color=WHITE, stroke_width=2.5).move_to([(MX0 + MX1) / 2, (MY0 + MY1) / 2, 0]))
        for lat in (-60, -30, 0, 30, 60):
            y = mp(np.radians(lat), 0)[1]
            grid.add(Line([MX0, y, 0], [MX1, y, 0], stroke_color=WHITE, stroke_width=1, stroke_opacity=0.25 if lat else 0.5))
        for lon in range(-150, 180, 30):
            x = mp(0, np.radians(lon))[0]
            grid.add(Line([x, MY0, 0], [x, MY1, 0], stroke_color=WHITE, stroke_width=1, stroke_opacity=0.25))
        self.reveal(grid, 0.1)
        self.reveal(VGroup(L("equator", 15, WHITE).move_to([MX0 + 0.5, mp(0, 0)[1] + 0.16, 0])), 0.4)

        def scene():
            tt = t.get_value(); g = VGroup()
            n = planes(tt)
            S = sats(tt, n)
            kn = stage(tt, [st for st, k in STAGES if k == n][0], 0.5)
            for i, (lat, lon) in enumerate(S):
                p = mp(lat, lon)
                rx = FOOT / np.cos(lat) / (2 * np.pi) * (MX1 - MX0); ry = FOOT / np.pi * (MY1 - MY0)
                g.add(Ellipse(width=2 * rx, height=2 * ry, stroke_color=CYAN, stroke_width=1.5).set_fill(CYAN, 0.22).move_to([*p, 0])
                      .set_stroke(opacity=0.7 * kn).set_fill(opacity=0.22 * kn))
                g.add(Dot([*p, 0], radius=0.045, color=WHITE).set_opacity(kn))
            # one ground track in phase 1
            k1 = 1 - stage(tt, 4.9, 0.5)
            if k1 > 1e-3:
                pts = []
                for u in np.linspace(0, 2 * np.pi, 160):
                    lat = np.arcsin(np.sin(INC) * np.sin(u)); lon = (np.arctan2(np.cos(INC) * np.sin(u), np.cos(u)) - EARTH_SPIN * tt + np.pi) % (2 * np.pi) - np.pi
                    pts.append(mp(lat, lon))
                pts = np.array(pts)
                segs = np.split(pts, np.where(np.abs(np.diff(pts[:, 0])) > 3)[0] + 1)
                for sg in segs:
                    if len(sg) > 1:
                        g.add(VMobject(stroke_color=AMBER, stroke_width=2, stroke_opacity=0.6 * k1).set_points_as_corners(np.c_[sg, np.zeros(len(sg))]))
            for sx in (-1, 1):
                g.add(Rectangle(width=0.5, height=MY1 - MY0 + 0.6, stroke_width=0).set_fill(BLACK, 1).move_to([sx * (MX1 + 0.25), (MY0 + MY1) / 2, 0]))
            g.add(Rectangle(width=MX1 - MX0, height=MY1 - MY0, stroke_color=WHITE, stroke_width=2.5).move_to([(MX0 + MX1) / 2, (MY0 + MY1) / 2, 0]))
            cov = coverage(S)
            g.add(fo(VGroup(L(f"{len(S)} satellites", 22, WHITE, BOLD), L("·", 22, WHITE), L("covered", 19, WHITE), L(f"{cov * 100:.0f}%", 26, GREEN, BOLD))
                     .arrange(RIGHT, buff=0.18).move_to([0, -2.05, 0]), stage(tt, 0.6, 0.4)))
            g.add(fo(L("of the ground between 52°N and 52°S", 16, WHITE).move_to([0, -2.5, 0]), stage(tt, 0.6, 0.4)))
            return g
        self.add(fast_redraw(scene))
