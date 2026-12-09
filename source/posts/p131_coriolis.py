import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template2 import *

C1, C2, R = np.array([-1.8, 0.75]), np.array([1.8, 0.75]), 1.45
W, V = 1.25, 0.95                        # disk spin (rad/s, anticlockwise), ball speed
THROWS = list(np.arange(1.0, 26.0, 3.0))
FLY = R / V


def rot(v, a):
    c, s = np.cos(a), np.sin(a)
    return np.array([c * v[0] - s * v[1], s * v[0] + c * v[1]])


def spiral(cx, cy, r, turns, sign, col, a):
    th = np.linspace(0, 2 * np.pi * turns, 80)
    rr = r * (1 - th / th[-1]) + 0.04
    pts = [[cx + q * np.cos(sign * t0), cy + q * np.sin(sign * t0), 0] for q, t0 in zip(rr, th)]
    m = VMobject(stroke_color=col, stroke_width=4, stroke_opacity=a).set_points_smoothly(pts)
    tip = pts[8]; prev = pts[4]
    arr = Arrow(prev, tip, buff=0, stroke_width=4, color=col, max_tip_length_to_length_ratio=0.9).set_opacity(a)
    return VGroup(m, arr)


class P131Coriolis(WonderLoop2):
    SUBJECT = "Physics"
    TOPIC = "Coriolis Effect"
    HOOK = ("The Coriolis effect: roll a ball straight out across a spinning disk. From above, it goes perfectly straight. "
            "But riding the disk, you'd swear it curved. Earth spins too, which is why hurricanes swirl one way in the "
            "north and the other way in the south.")
    CAPS = [("a ball rolled straight out from the centre", WHITE, 0.3, 4.4),
            ("riding the spinning disk, its path looks curved", CYAN, 4.5, 9.4),
            ("Earth spins too, so big storms swirl", GREEN, 9.5, 99)]
    FACTS = [("there's no real push: the ground turns under the ball", WHITE),
             ("long-range shells and missiles must correct for it", AMBER),
             ("it's too weak to decide which way your sink drains", CYAN)]

    def build(self):
        t = self.t
        self.reveal(L("seen from above", 19, WHITE).move_to([C1[0], C1[1] - R - 0.32, 0]), 0.5)
        self.reveal(L("riding the disk", 19, CYAN).move_to([C2[0], C2[1] - R - 0.32, 0]), 4.6)

        def scene():
            tt = t.get_value(); g = VGroup(); a = stage(tt, 0.1, 0.6); a2 = stage(tt, 4.5, 0.7)
            ang = W * tt
            for c, aa, spin in ((C1, a, ang), (C2, a2, 0.0)):
                if aa < 1e-3:
                    continue
                g.add(Circle(R, stroke_color=WHITE, stroke_width=3, stroke_opacity=0.7 * aa).set_fill(WHITE, 0.05 * aa).move_to([*c, 0]))
                for k in range(6):          # spokes show the disk turning (left) or still (right: we ride with it)
                    d = rot(np.array([R, 0]), spin + k * np.pi / 3)
                    g.add(Line([*c, 0], [*(c + d), 0], stroke_color=WHITE, stroke_width=1.5, stroke_opacity=0.35 * aa))
                if spin != 0.0:       # only the outside view sees the disk turning
                    g.add(Arc(radius=R + 0.14, start_angle=0.3, angle=1.0, arc_center=[*c, 0], stroke_color=WHITE, stroke_width=3,
                              stroke_opacity=0.6 * aa).add_tip(tip_length=0.15))
            # balls and trails
            for k, t0 in enumerate(THROWS):
                age = tt - t0
                if age < 0 or age > FLY + 1.4:
                    continue
                fade = 1 - smooth01((age - FLY - 0.6) / 0.8)
                tau = np.linspace(0, min(age, FLY), 40)
                p_in = np.c_[V * tau, np.zeros_like(tau)]
                if a > 1e-3:
                    g.add(VMobject(stroke_color=AMBER, stroke_width=4, stroke_opacity=a * fade).set_points_as_corners([[*(C1 + p), 0] for p in p_in]))
                    if age < FLY:
                        g.add(Dot([*(C1 + p_in[-1]), 0], radius=0.09, color=AMBER).set_opacity(a))
                if a2 > 1e-3:
                    p_rot = np.array([rot(p, -W * s) for p, s in zip(p_in, tau)])
                    g.add(VMobject(stroke_color=AMBER, stroke_width=4, stroke_opacity=a2 * fade).set_points_as_corners([[*(C2 + p), 0] for p in p_rot]))
                    if age < FLY:
                        g.add(Dot([*(C2 + p_rot[-1]), 0], radius=0.09, color=AMBER).set_opacity(a2))
            for c, aa in ((C1, a), (C2, a2)):
                if aa > 1e-3:
                    g.add(Dot([*c, 0], radius=0.07, color=WHITE).set_opacity(aa))
            return g
        self.add(fast_redraw(scene))

        def storms():
            tt = t.get_value(); k = stage(tt, 10.0, 0.8); g = VGroup()
            if k < 1e-3:
                return g
            rot_a = -1.6 * (tt - 10)
            n = spiral(0, 0, 0.42, 1.6, 1, CYAN, k).rotate(-rot_a).move_to([-1.8, -1.95, 0])
            s = spiral(0, 0, 0.42, 1.6, -1, PINK, k).rotate(rot_a).move_to([1.8, -1.95, 0])
            g.add(n, s)
            g.add(fo(L("north: anticlockwise", 18, CYAN, BOLD).move_to([-1.8, -2.65, 0]), k))
            g.add(fo(L("south: clockwise", 18, PINK, BOLD).move_to([1.8, -2.65, 0]), k))
            g.add(fo(L("hurricanes", 18, WHITE).move_to([0, -1.95, 0]), k))
            return g
        self.add(fast_redraw(storms))
