import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template2 import *

C = np.array([-0.85, -0.2]); RR = 2.25
T_SPIN, T_FULL, WV = 4.9, 7.4, 0.42


def phi(t):
    if t < T_SPIN:
        return 0.0
    if t < T_FULL:
        u = t - T_SPIN
        return 0.5 * WV / (T_FULL - T_SPIN) * u * u
    return 0.5 * WV * (T_FULL - T_SPIN) + WV * (t - T_FULL)


def spin_k(t):
    return np.clip((t - T_SPIN) / (T_FULL - T_SPIN), 0, 1)


def figure(base, up, op, sway=0.0):
    """stick figure standing at base, head pointing along unit vector up."""
    side = np.array([-up[1], up[0]])
    k = 1.45
    P = lambda a, b: [*(base + up * a * k + side * b * k), 0]
    g = VGroup(Circle(0.13, stroke_color=WHITE, stroke_width=3).move_to(P(0.66, sway)),
               Line(P(0.56, sway * 0.8), P(0.25, 0), stroke_color=WHITE, stroke_width=3.5),
               Line(P(0.25, 0), P(0, -0.1), stroke_color=WHITE, stroke_width=3.5),
               Line(P(0.25, 0), P(0, 0.1), stroke_color=WHITE, stroke_width=3.5),
               Line(P(0.48, sway * 0.6), P(0.3, -0.16), stroke_color=WHITE, stroke_width=3.5),
               Line(P(0.48, sway * 0.6), P(0.3, 0.16), stroke_color=WHITE, stroke_width=3.5))
    return fo(g, op)


class P185ArtificialGravity(WonderLoop2):
    SUBJECT = "Physics"
    TOPIC = "Artificial Gravity by Spinning"
    HOOK = ("Artificial gravity by spinning: in a ring-shaped space station, you float. Spin the ring, and the floor "
            "has to keep pushing you inwards to carry you round the circle. That push feels exactly like weight. A ring "
            "100 m across, turning about 3 times a minute, would feel like Earth's gravity.")
    CAPS = [("in space, the crew in this ring just float", WHITE, 0.3, 4.7),
            ("spin it: the floor must push them round the circle", CYAN, 4.8, 9.6),
            ("that push feels just like weight: g = ω² r", GREEN, 9.7, 99)]
    FACTS = [("a 100 m radius ring at 3 turns a minute gives 1 g", WHITE),
             ("small rings must spin fast, which can make people dizzy", AMBER),
             ("the film 2001 showed one in 1968; none is built yet", CYAN)]

    def build(self):
        t = self.t

        def scene():
            tt = t.get_value(); g = VGroup(); a = stage(tt, 0.1, 0.5)
            ph = phi(tt); sk = spin_k(tt)
            ring = VGroup(Annulus(inner_radius=RR - 0.08, outer_radius=RR + 0.28, stroke_color=WHITE, stroke_width=3).set_fill(CYAN, 0.18).move_to([*C, 0]),
                          Circle(0.3, stroke_color=WHITE, stroke_width=3).set_fill(BLACK, 1).move_to([*C, 0]))
            for k in range(4):
                an = ph + k * np.pi / 2 + np.pi / 4
                d = np.array([np.cos(an), np.sin(an)])
                ring.add(Line([*(C + d * 0.3), 0], [*(C + d * (RR - 0.08)), 0], stroke_color=WHITE, stroke_width=4))
            for k in range(12):                                      # floor marks show the turning
                an = ph + k * np.pi / 6
                d = np.array([np.cos(an), np.sin(an)])
                ring.add(Line([*(C + d * (RR + 0.02)), 0], [*(C + d * (RR + 0.2)), 0], stroke_color=WHITE, stroke_width=2, stroke_opacity=0.5))
            g.add(fo(ring, a))
            # crew: floating before the spin, standing on the floor after
            for k in range(4):
                an = ph + k * np.pi / 2
                d = np.array([np.cos(an), np.sin(an)])
                float_off = (1 - sk) * (0.45 + 0.12 * np.sin(1.3 * tt + k))
                base = C + d * (RR - 0.1 - float_off)
                up = -d
                tilt = (1 - sk) * 0.6 * np.sin(0.8 * tt + k)
                up = np.array([np.cos(tilt) * up[0] - np.sin(tilt) * up[1], np.sin(tilt) * up[0] + np.cos(tilt) * up[1]])
                g.add(figure(base, up, a, sway=(1 - sk) * 0.1 * np.sin(2 * tt + k)))
            # force arrows on one crew member
            kf = stage(tt, 5.8, 0.5) * sk
            if kf > 1e-3:
                d = np.array([np.cos(ph), np.sin(ph)])
                foot = C + d * (RR - 0.1)
                g.add(Arrow([*(foot + d * 0.05), 0], [*(foot - d * 0.95), 0], buff=0, stroke_width=6, color=PINK, max_tip_length_to_length_ratio=0.25).set_opacity(kf))
                tan = np.array([-d[1], d[0]])
                g.add(Arrow([*(foot - d * 0.35), 0], [*(foot - d * 0.35 + tan * 0.75), 0], buff=0, stroke_width=5, color=AMBER, max_tip_length_to_length_ratio=0.3).set_opacity(kf))
            # spin arrow
            ks = sk * a
            if ks > 1e-3:
                g.add(fo(VGroup(Arc(radius=RR + 0.55, start_angle=np.pi * 0.62, angle=0.6, arc_center=[*C, 0], stroke_color=GREEN, stroke_width=5),
                                Arrow([*(C + (RR + 0.55) * np.array([np.cos(np.pi * 0.62 + 0.55), np.sin(np.pi * 0.62 + 0.55)])), 0],
                                      [*(C + (RR + 0.55) * np.array([np.cos(np.pi * 0.62 + 0.62), np.sin(np.pi * 0.62 + 0.62)])), 0],
                                      buff=0, stroke_width=5, color=GREEN, max_tip_length_to_length_ratio=1)), ks))
            # key + readout
            kk = stage(tt, 6.2, 0.5)
            g.add(fo(VGroup(VGroup(Line(ORIGIN, RIGHT * 0.4, stroke_color=PINK, stroke_width=5), L("floor pushes in", 17, PINK, BOLD)).arrange(RIGHT, buff=0.12),
                            VGroup(Line(ORIGIN, RIGHT * 0.4, stroke_color=AMBER, stroke_width=5), L("moving round", 17, AMBER, BOLD)).arrange(RIGHT, buff=0.12))
                     .arrange(DOWN, aligned_edge=LEFT, buff=0.15).move_to([2.6, -1.6, 0]), kk))
            kr = stage(tt, 9.9, 0.6)
            g.add(fo(VGroup(M(r"g = \omega^2 r", 40, GREEN),
                            L("radius 100 m", 18, WHITE), L("3 turns a minute", 18, WHITE), L("= 1 g", 26, GREEN, BOLD)).arrange(DOWN, buff=0.15)
                     .move_to([2.75, 0.85, 0]), kr))
            return g
        self.add(fast_redraw(scene))
