import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template import *

C0 = np.array([0, 0.7, 0]); SC = 1.6
NU, NV = 90, 4
T_ANT, ANT = 4.2, 9.0
TILT = np.deg2rad(28)
D = 19.0


def mob(u, v):
    return np.array([(1 + v / 2 * np.cos(u / 2)) * np.cos(u), (1 + v / 2 * np.cos(u / 2)) * np.sin(u), v / 2 * np.sin(u / 2)])


def proj(p, t):
    yaw = 0.25 * t
    x, y, z = p
    x, y = x * np.cos(yaw) - y * np.sin(yaw), x * np.sin(yaw) + y * np.cos(yaw)
    y2 = y * np.cos(TILT) - z * np.sin(TILT); z2 = y * np.sin(TILT) + z * np.cos(TILT)
    return C0 + SC * np.array([x, z2, 0]), y2


class P063Mobius(WonderLoop):
    SUBJECT = "Maths"
    TOPIC = "Möbius Strip"
    DURATION = D
    HOOK = ("Take a strip of paper, give it half a twist and join the ends. It now has only one side and one edge. "
            "An ant walking along it covers both 'sides' without ever crossing an edge.")

    def build(self):
        t = self.t
        us = np.linspace(0, TAU, NU + 1); vs = np.linspace(-0.65, 0.65, NV + 1)

        def strip():
            tt = t.get_value(); fk = self.kf(); a = stage(tt, 0.3, 2.0)
            quads = []
            for i in range(int(NU * a)):
                for j in range(NV):
                    P = [mob(us[i], vs[j]), mob(us[i + 1], vs[j]), mob(us[i + 1], vs[j + 1]), mob(us[i], vs[j + 1])]
                    pp = [proj(p, tt) for p in P]
                    depth = np.mean([d for _, d in pp])
                    quads.append((depth, [q for q, _ in pp], i))
            quads.sort(key=lambda q: -q[0])
            g = VGroup()
            for depth, pts, i in quads:
                shade = 0.35 + 0.45 * (1 - (depth + 1.5) / 3)
                g.add(Polygon(*pts, stroke_color=WHITE, stroke_width=0.6, stroke_opacity=0.25 * fk, fill_color=CYAN, fill_opacity=np.clip(shade, 0.15, 0.85) * fk))
            return g
        self.add(always_redraw(strip))

        def ant():
            tt = t.get_value(); fk = self.kf(); g = VGroup()
            if tt < T_ANT: return g
            a = np.clip((tt - T_ANT) / ANT, 0, 1)
            us_ = np.linspace(0, 2 * TAU * a, max(int(300 * a), 2))
            pts = [proj(mob(u, 0.4), tt)[0] for u in us_]
            tr = VMobject(stroke_color=GREEN, stroke_width=4).set_points_as_corners(pts)
            g.add(tr.copy().set_stroke(GREEN, 11, opacity=0.18 * fk), tr.set_stroke(opacity=fk))
            g.add(Dot(pts[-1], radius=0.1, color=AMBER).set_opacity(fk))
            return g
        self.add(always_redraw(ant))
        self.reveal(VGroup(Dot(radius=0.07, color=AMBER), T("an ant walking the strip", size=15, color=AMBER)).arrange(RIGHT, buff=0.1).move_to([0, -1.6, 0]), T_ANT)

        def cap():
            tt = t.get_value(); fk = self.kf()
            a = np.clip((tt - T_ANT) / ANT, 0, 1)
            m1 = stage(tt, T_ANT + 0.5, 0.4) * (1 - stage(tt, T_ANT + ANT * 0.5, 0.3))
            m2 = stage(tt, T_ANT + ANT * 0.5, 0.4)
            return VGroup(T("one lap… it's now on the 'other side'", size=17, opacity=0.85).set_opacity(0.85 * m1 * fk).move_to([0, -2.3, 0]),
                          T("two laps: back to the start, never crossing an edge", size=17, color=GREEN).set_opacity(m2 * fk).move_to([0, -2.3, 0]))
        self.add(always_redraw(cap))
        self.reveal(T("half a twist, ends joined", size=16, opacity=0.7).move_to([0, 3.05, 0]), 1.4)
        self.reveal(T("1 side · 1 edge", size=26, color=GREEN, weight=BOLD).move_to([0, -3.2, 0]), T_ANT + ANT + 0.2)
