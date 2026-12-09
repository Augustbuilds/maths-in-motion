import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template2 import *

TY = -1.45                         # top of the guideway
CD = 0.5                           # coil spacing in the track
MD = 1.0                           # magnet spacing under the train
BX0, BX1 = -2.9, 2.3               # train body
MAGS = np.arange(BX0 + 0.5, BX1 - 0.3, MD)
VMAX = 603.0


def speed(t):
    if t < 5.6:
        return 0.0
    return VMAX * (1 - np.exp(-(t - 5.6) / 5.2)) / (1 - np.exp(-(24.5 - 5.6) / 5.2)) if t < 24.5 else VMAX


TS = np.linspace(0, 26, 1301)
SCR = np.cumsum([min(speed(x), 400) / VMAX * 7.0 * (26 / 1300) for x in TS])     # track scroll (screen units)


def scroll(t):
    return float(np.interp(t, TS, SCR))


def gap(t):
    return 0.03 + 0.25 * smooth01((t - 1.2) / 1.6)


def mag_pol(k):
    return 1 if k % 2 == 0 else -1          # +1 = N


def coil_pol(x, t):
    """phase 1: coils copy the magnet above (repel = lift). from 5: a quarter-shifted wave (pull ahead, push behind)."""
    ph = (x - MAGS[0]) / MD
    lift = np.cos(np.pi * ph)
    drive = np.cos(np.pi * (ph - 0.5))
    k = stage(t, 5.0, 0.6)
    v = lift * (1 - k) + drive * k
    return 1 if v >= 0 else -1


class P211Maglev(WonderLoop2):
    SUBJECT = "Physics"
    TOPIC = "Maglev"
    HOOK = ("A maglev train floats. Magnets under the train and in the track push it up off the guideway, so there are "
            "no wheels and no rolling friction. Then the track's magnets switch polarity in a travelling wave: each one "
            "pulls the train magnet ahead of it and pushes the one behind, dragging the train along at over 600 km/h.")
    CAPS = [("magnets push the train up: it floats on a gap", WHITE, 0.3, 5.0),
            ("track magnets flip in a wave, pulling it along", AMBER, 5.1, 11.0),
            ("no wheels, no rolling friction: over 600 km/h", GREEN, 11.1, 99)]
    FACTS = [("like poles push apart, opposite poles pull together", WHITE),
             ("a Japanese maglev reached 603 km/h in 2015", AMBER),
             ("the magnets switch on and off as the train passes", CYAN)]

    def build(self):
        t = self.t

        def scene():
            tt = t.get_value(); g = VGroup(); a = stage(tt, 0.1, 0.5)
            s = scroll(tt); v = speed(tt); gp = gap(tt) + 0.02 * np.sin(3 * tt) * stage(tt, 3.0, 0.5)
            # guideway
            g.add(Rectangle(width=8.2, height=0.8, stroke_width=0).set_fill(WHITE, 0.08).move_to([0, TY - 0.45, 0]))
            g.add(Line([-4.1, TY, 0], [4.1, TY, 0], stroke_color=WHITE, stroke_width=3))
            x0 = -4.25 - ((-s) % CD) + CD
            x = -4.25 + ((-s) % CD)
            while x < 4.3:
                p = coil_pol(x, tt)
                col = PINK if p > 0 else CYAN
                g.add(VGroup(Rectangle(width=0.42, height=0.38, stroke_width=0).set_fill(col, 0.85),
                             L("N" if p > 0 else "S", 15, BLACK, BOLD)).move_to([x, TY - 0.27, 0]))
                x += CD
            # train
            by = TY + gp + 0.24
            body = VGroup(Polygon([BX0, by, 0], [BX1, by, 0], [BX1 + 0.9, by + 0.3, 0], [BX1 + 1.1, by + 0.75, 0], [BX1, by + 1.5, 0],
                                  [BX0, by + 1.5, 0], stroke_color=WHITE, stroke_width=3).set_fill(BLACK, 1))
            for k in range(6):
                wx = BX0 + 0.45 + k * 0.72
                body.add(RoundedRectangle(corner_radius=0.05, width=0.5, height=0.4, stroke_width=0).set_fill(CYAN, 0.4).move_to([wx, by + 1.0, 0]))
            body.add(Line([BX0, by + 0.5, 0], [BX1 + 0.6, by + 0.5, 0], stroke_color=AMBER, stroke_width=3))
            for k, mx in enumerate(MAGS):
                p = mag_pol(k)
                body.add(VGroup(Rectangle(width=0.6, height=0.24, stroke_width=0).set_fill(PINK if p > 0 else CYAN, 1),
                                L("N" if p > 0 else "S", 15, BLACK, BOLD)).move_to([mx, by - 0.12, 0]))
            g.add(fo(body, a))
            # lift arrows (phase 1) and push/pull arrows (phase 2+)
            kl = stage(tt, 1.0, 0.5) * (1 - stage(tt, 5.0, 0.5))
            for mx in MAGS:
                g.add(Arrow([mx, TY - 0.05, 0], [mx, by + 0.02, 0], buff=0, stroke_width=4, color=GREEN, max_tip_length_to_length_ratio=0.35).set_opacity(kl))
            kd = stage(tt, 5.4, 0.5)
            if kd > 1e-3:
                for mx in MAGS[1:-1:2]:
                    g.add(Arrow([mx + 0.05, by - 0.4, 0], [mx + 0.55, by - 0.4, 0], buff=0, stroke_width=4, color=AMBER, max_tip_length_to_length_ratio=0.3).set_opacity(kd))
                g.add(fo(VGroup(L("pull ahead", 15, AMBER, BOLD), L("push behind", 15, AMBER, BOLD)).arrange(RIGHT, buff=0.5).move_to([-0.3, TY - 1.2, 0]), kd))
            # gap label
            kg = stage(tt, 2.6, 0.5)
            gx = BX1 + 0.55
            g.add(fo(VGroup(DoubleArrow([gx, TY, 0], [gx, by - 0.02, 0], buff=0, stroke_width=2.5, color=GREEN, tip_length=0.08,
                                        max_tip_length_to_length_ratio=0.5), L("~10 cm", 15, GREEN, BOLD).move_to([gx + 0.48, TY + 0.15, 0])), kg))
            # speed streaks + readout
            if v > 5:
                rs = np.random.default_rng(3)
                for k in range(9):
                    yy = rs.uniform(by + 1.75, by + 2.25); L_ = 0.4 + 1.6 * v / VMAX
                    xx = 4.2 - ((rs.uniform(0, 8) + 2.4 * s) % 8.6)
                    g.add(Line([xx, yy, 0], [xx + L_, yy, 0], stroke_color=WHITE, stroke_width=2, stroke_opacity=0.35 * min(1, v / 150)))
            g.add(fo(VGroup(L(f"{v:.0f}", 40, GREEN if v > 500 else WHITE, BOLD), L("km/h", 20, WHITE)).arrange(RIGHT, buff=0.15, aligned_edge=DOWN)
                     .move_to([-2.4, 1.85, 0]), stage(tt, 5.3, 0.5)))
            g.add(fo(L("wheels touching: none", 17, GREEN, BOLD).move_to([1.9, 1.85, 0]), stage(tt, 11.3, 0.5)))
            return g
        self.add(fast_redraw(scene))
