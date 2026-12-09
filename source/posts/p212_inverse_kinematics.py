import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template2 import *

BASE = np.array([-1.9, -2.05]); L1, L2 = 2.1, 1.75


def fk(a1, a2):
    e = BASE + L1 * np.array([np.cos(a1), np.sin(a1)])
    h = e + L2 * np.array([np.cos(a1 + a2), np.sin(a1 + a2)])
    return e, h


def ik(p):
    d = p - BASE; r = np.clip(np.linalg.norm(d), 0.3, L1 + L2 - 1e-3)
    c2 = (r ** 2 - L1 ** 2 - L2 ** 2) / (2 * L1 * L2)
    a2 = -np.arccos(np.clip(c2, -1, 1))                       # elbow up
    a1 = np.arctan2(d[1], d[0]) - np.arctan2(L2 * np.sin(a2), L1 + L2 * np.cos(a2))
    return a1, a2


def fk_angles(t):
    return np.radians(70 + 25 * np.sin(0.9 * t)), np.radians(-60 + 35 * np.sin(1.3 * t + 0.6))


TARGETS = [np.array([0.6, -0.9]), np.array([-0.6, 0.9]), np.array([1.0, 0.0]), np.array([0.9, -1.5])]


def target(t):
    if t < 11.0:
        k = (t - 5.4) / 1.4
        i = int(np.clip(k, 0, len(TARGETS) - 1)); f = smooth01(np.clip(k - i, 0, 1) * 1.6)
        j = min(i + 1, len(TARGETS) - 1)
        return TARGETS[i] + (TARGETS[j] - TARGETS[i]) * f if k >= 0 else TARGETS[0]
    u = 2 * np.pi * (t - 11.0) / 7.5
    return np.array([0.0 + 0.85 * np.sin(u), -0.5 + 0.55 * np.sin(2 * u)])


def angles(t):
    if t < 5.0:
        return fk_angles(t)
    a_fk = np.array(fk_angles(5.0)); a_ik = np.array(ik(target(t)))
    k = smooth01((t - 5.0) / 0.6)
    return tuple(a_fk * (1 - k) + a_ik * k)


class P212InverseKinematics(WonderLoop2):
    SUBJECT = "Maths"
    TOPIC = "Inverse Kinematics"
    HOOK = ("Telling a robot arm 'bend the shoulder 40°, the elbow 60°' and seeing where the hand ends up is easy. The "
            "useful question is the reverse: the hand must reach that cup, so what angles? That's inverse kinematics. For "
            "a two-joint arm, the triangle of upper arm, forearm and reach gives the answer through the law of cosines.")
    CAPS = [("forward: set the joint angles, see where the hand lands", WHITE, 0.3, 5.0),
            ("inverse: pick the target, solve for the angles", AMBER, 5.1, 11.0),
            ("a triangle and the law of cosines solve it instantly", GREEN, 11.1, 99)]
    FACTS = [("humanoid robots solve this for every limb, many times a second", WHITE),
             ("animators use it so a character's foot stays planted", AMBER),
             ("more joints give more than one answer to choose from", CYAN)]

    def build(self):
        t = self.t
        self.reveal(VGroup(Rectangle(width=1.0, height=0.25, stroke_width=0).set_fill(WHITE, 0.5).move_to([*(BASE + np.array([0, -0.2])), 0]),
                           Line([-3.9, BASE[1] - 0.33, 0], [3.9, BASE[1] - 0.33, 0], stroke_color=WHITE, stroke_width=2, stroke_opacity=0.4)), 0.1)

        def scene():
            tt = t.get_value(); g = VGroup(); a = stage(tt, 0.1, 0.5)
            a1, a2 = angles(tt); e, h = fk(a1, a2)
            # trail of the hand
            n0 = 0.3 if tt < 5.0 else (11.0 if tt >= 11.0 else 5.0)
            ts = np.arange(max(n0, tt - (2.4 if tt < 11 else 7.5)), tt, 0.04)
            if len(ts) > 1:
                pts = [fk(*angles(x))[1] for x in ts]
                g.add(VMobject(stroke_color=GREEN if tt >= 11 else (WHITE if tt < 5 else AMBER), stroke_width=3, stroke_opacity=0.6).set_points_smoothly(np.c_[np.array(pts), np.zeros(len(pts))]))
            # triangle (shoulder - elbow - hand) and reach line
            kt = stage(tt, 11.1, 0.5)
            if kt > 1e-3:
                g.add(DashedLine([*BASE, 0], [*h, 0], dash_length=0.1, stroke_color=GREEN, stroke_width=3).set_stroke(opacity=kt))
                d = np.linalg.norm(h - BASE)
                mid = (BASE + h) / 2; nrm = np.array([(h - BASE)[1], -(h - BASE)[0]]) / max(d, 1e-6)
                g.add(fo(L("d", 20, GREEN, BOLD).move_to([*(mid + nrm * 0.25), 0]), kt))
            # the arm
            g.add(fo(VGroup(Line([*BASE, 0], [*e, 0], stroke_color=WHITE, stroke_width=14), Line([*e, 0], [*h, 0], stroke_color=CYAN, stroke_width=11),
                            Dot([*BASE, 0], radius=0.16, color=AMBER), Dot([*e, 0], radius=0.13, color=AMBER),
                            VGroup(Line([*h, 0], [*(h + 0.22 * np.array([np.cos(a1 + a2 + 0.5), np.sin(a1 + a2 + 0.5)])), 0], stroke_color=CYAN, stroke_width=5),
                                   Line([*h, 0], [*(h + 0.22 * np.array([np.cos(a1 + a2 - 0.5), np.sin(a1 + a2 - 0.5)])), 0], stroke_color=CYAN, stroke_width=5))), a))
            g.add(fo(L("L₁", 18, WHITE, BOLD).move_to([*((BASE + e) / 2 + 0.3 * np.array([-np.sin(a1), np.cos(a1)])), 0]), kt))
            g.add(fo(L("L₂", 18, CYAN, BOLD).move_to([*((e + h) / 2 + 0.3 * np.array([-np.sin(a1 + a2), np.cos(a1 + a2)])), 0]), kt))
            # target
            kg = stage(tt, 5.1, 0.4)
            if kg > 1e-3:
                p = target(tt)
                g.add(Circle(0.22, stroke_color=PINK, stroke_width=3).move_to([*p, 0]).set_stroke(opacity=kg))
                g.add(Line([p[0] - 0.34, p[1], 0], [p[0] + 0.34, p[1], 0], stroke_color=PINK, stroke_width=2).set_stroke(opacity=kg))
                g.add(Line([p[0], p[1] - 0.34, 0], [p[0], p[1] + 0.34, 0], stroke_color=PINK, stroke_width=2).set_stroke(opacity=kg))
                g.add(fo(L("target", 15, PINK, BOLD).move_to([p[0] + 0.62, p[1] + 0.3, 0]), kg * (1 - stage(tt, 11.0, 0.5))))
            # angle readouts
            g.add(fo(VGroup(VGroup(L("shoulder", 15, WHITE), L(f"{np.degrees(a1):.0f}°", 24, AMBER, BOLD)).arrange(DOWN, buff=0.05),
                            VGroup(L("elbow", 15, WHITE), L(f"{-np.degrees(a2):.0f}°", 24, AMBER, BOLD)).arrange(DOWN, buff=0.05)).arrange(RIGHT, buff=0.5)
                     .move_to([-2.6, 1.95, 0]), a))
            g.add(fo(VGroup(L("hand", 15, WHITE), L(f"({h[0] - BASE[0]:.1f}, {h[1] - BASE[1]:.1f})", 20, CYAN, BOLD)).arrange(DOWN, buff=0.05).move_to([0.2, 1.95, 0]), a))
            g.add(fo(VGroup(L("law of cosines", 15, WHITE), M(r"d^2 = L_1^2 + L_2^2 - 2L_1L_2\cos\theta", 28, GREEN)).arrange(DOWN, buff=0.1)
                     .move_to([1.95, -2.55, 0]), stage(tt, 11.6, 0.6)))
            return g
        self.add(fast_redraw(scene))
