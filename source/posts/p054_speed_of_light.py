import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template import *

LANES = [("to the Moon", 1.28, "1.3 seconds", CYAN), ("to the Sun", 499.0, "8 min 19 s", AMBER),
         ("to Neptune", 14900.0, "about 4 hours", PINK), ("to the nearest star", 1.33e8, "4.2 years", GREEN)]
X0, X1 = -2.6, 3.4
YS = [2.05, 0.95, -0.15, -1.25]
T0, RUN, GAP = 2.2, 2.2, 0.55
D = 19.0


def lane_t(i):
    return T0 + i * (RUN + GAP)


def fmt_secs(s):
    if s < 60: return f"{s:.1f} s"
    if s < 3600: return f"{int(s // 60)} min {int(s % 60)} s"
    if s < 86400 * 3: return f"{s / 3600:.1f} hours"
    return f"{s / 31557600:.1f} years"


class P054SpeedOfLight(WonderLoop):
    SUBJECT = "Space"
    TOPIC = "Speed of Light"
    DURATION = D
    HOOK = ("Light is the fastest thing there is: 300,000 km every second. It still takes 8 minutes to reach us "
            "from the Sun, and over 4 years from the next nearest star. When you look up, you see the past.")

    def build(self):
        t = self.t
        for i, (nm, secs, lab, c) in enumerate(LANES):
            st = lane_t(i) - 0.6
            y = YS[i]
            self.reveal(VGroup(Dot([X0, y, 0], radius=0.09, color=CYAN), Line([X0, y, 0], [X1, y, 0], stroke_color=WHITE, stroke_width=1.5, stroke_opacity=0.25),
                               Dot([X1, y, 0], radius=0.11, color=c), T(nm, size=16, color=c, weight=MEDIUM).move_to([X0 + 0.85, y + 0.32, 0])), st)
        self.reveal(T("Earth", size=14, color=CYAN, opacity=0.8).move_to([X0 - 0.55, YS[0], 0]), 1.2)

        def photons():
            tt = t.get_value(); fk = self.kf(); g = VGroup()
            for i, (nm, secs, lab, c) in enumerate(LANES):
                a = np.clip((tt - lane_t(i)) / RUN, 0, 1)
                if tt < lane_t(i): continue
                x = X0 + (X1 - X0) * smooth01(a); y = YS[i]
                trail = Line([X0, y, 0], [x, y, 0], stroke_color=c, stroke_width=4)
                g.add(trail.copy().set_stroke(c, 12, opacity=0.18 * fk), trail.set_stroke(opacity=fk))
                g.add(Dot([x, y, 0], radius=0.17, color=WHITE).set_opacity(0.25 * fk), Dot([x, y, 0], radius=0.08, color=WHITE).set_opacity(fk))
                shown = secs * smooth01(a)
                txt = fmt_secs(shown) if a < 1 else lab
                g.add(T(txt, size=17, color=c if a >= 1 else WHITE, weight=MEDIUM).move_to([X1 - 0.8, y - 0.32, 0]).set_opacity(fk))
            return g
        self.add(always_redraw(photons))
        self.reveal(T("the same light, the same speed, very different distances", size=16, opacity=0.75).move_to([0, 3.05, 0]), 1.6)
        eq = MathTex(r"c", "=", r"299{,}792\ \text{km/s}", font_size=44, color=WHITE)
        eq[0].set_color(GREEN)
        eq.move_to([0, -2.4, 0])
        self.reveal(eq, lane_t(3) + RUN + 0.3)
        self.reveal(T("looking at the stars = looking back in time", size=16, color=GREEN).move_to([0, -3.2, 0]), lane_t(3) + RUN + 0.8)
