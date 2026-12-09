import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template2 import *

PIV = np.array([0.0, 1.0])          # pivot on screen
EL = np.radians(22)                   # camera looks down a little
LA, R = 2.0, 1.0                    # axle length to wheel centre, wheel radius
BASE_Y = -2.45
T_FALL, T_RESET, T_SPIN, T_GO = 1.5, 3.6, 4.9, 6.2


def proj(p):
    """3-D (x right, y back, z up) -> screen, plus depth (bigger = further back)."""
    x, y, z = p
    return np.array([PIV[0] + x, PIV[1] + z * np.cos(EL) + y * np.sin(EL)]), y * np.cos(EL) - z * np.sin(EL)


def state(t):
    """precession angle psi, droop theta, spin angle, spin on?"""
    if t < T_RESET:                       # not spinning: it just falls over
        u = np.clip((t - T_FALL) / 0.9, 0, 1)
        return np.radians(-25), np.radians(78) * u * u, 0.0, False, 1 - stage(t, T_RESET - 0.4, 0.4)
    if t < T_SPIN:
        return np.radians(-25), 0.0, 0.0, False, stage(t, T_RESET + 0.2, 0.5)
    spin = 0.5 * 12 * min(t - T_SPIN, 1.0) ** 2 + 12 * max(t - T_SPIN - 1.0, 0)
    w = 0.42 * smooth01((t - T_GO) / 0.8)
    psi = np.radians(-25) + (0.42 * max(t - T_GO - 0.4, 0) if t > T_GO else 0) + 0 * w
    th = np.radians(4) * stage(t, T_GO, 0.5)
    return psi, th, spin, True, 1.0


class P129Gyroscope(WonderLoop2):
    SUBJECT = "Physics"
    TOPIC = "Gyroscope"
    HOOK = ("A gyroscope: a still wheel held up at one end simply falls over. Spin it fast and it refuses to fall: "
            "gravity's pull turns into a slow sideways swing called precession. It's the same physics that keeps a "
            "rolling bike upright and lets spacecraft point without rockets.")
    CAPS = [("a still wheel held at one end: it falls", WHITE, 0.3, 4.7),
            ("now spin it fast and let go…", CYAN, 4.8, 9.8),
            ("it doesn't fall: it swings slowly round instead", GREEN, 9.9, 99)]
    FACTS = [("that slow swing is called precession", AMBER),
             ("phones use tiny vibrating gyros to sense turning", WHITE),
             ("the Hubble telescope aims itself using gyroscopes", CYAN)]

    def build(self):
        t = self.t

        def scene():
            tt = t.get_value(); g = VGroup(); a = stage(tt, 0.2, 0.6)
            psi, th, spin, spinning, op = state(tt)
            d = np.array([np.cos(psi) * np.cos(th), np.sin(psi) * np.cos(th), -np.sin(th)])     # axle direction
            u = np.cross(d, [0, 0, 1.0]); u = u / np.linalg.norm(u); v = np.cross(d, u)
            c3 = d * LA
            c2, cdep = proj(c3)
            # tower + base
            tower = VGroup(Line([PIV[0], PIV[1] - 0.05, 0], [PIV[0], BASE_Y, 0], stroke_color=WHITE, stroke_width=7),
                           Ellipse(width=1.9, height=1.9 * np.sin(EL), stroke_color=WHITE, stroke_width=3)
                           .set_fill(WHITE, 0.15).move_to([PIV[0], BASE_Y, 0]),
                           Dot([*PIV, 0], radius=0.09, color=AMBER))
            tower = fo(tower, a)
            # wheel
            wheel = VGroup()
            rim = [proj(c3 + R * (u * np.cos(s) + v * np.sin(s)))[0] for s in np.linspace(0, 2 * np.pi, 49)]
            wheel.add(Polygon(*[[*p, 0] for p in rim], stroke_color=CYAN, stroke_width=6).set_fill(CYAN, 0.18))
            for k in range(6):
                s = spin + k * np.pi / 3
                p = proj(c3 + R * 0.95 * (u * np.cos(s) + v * np.sin(s)))[0]
                wheel.add(Line([*c2, 0], [*p, 0], stroke_color=WHITE, stroke_width=3))
            mark = proj(c3 + R * (u * np.cos(spin) + v * np.sin(spin)))[0]
            wheel.add(Dot([*mark, 0], radius=0.09, color=PINK))
            tip = proj(d * (LA + 0.35))[0]
            wheel.add(Line([*PIV, 0], [*tip, 0], stroke_color=AMBER, stroke_width=6))
            wheel.add(Dot([*c2, 0], radius=0.07, color=WHITE))
            wheel = fo(wheel, a * op)
            g.add(*(wheel, tower) if cdep > 0 else (tower, wheel))
            # spin arrow and gravity arrow on the wheel
            if spinning:
                ks = stage(tt, T_SPIN + 0.3, 0.5)
                arc = [proj(c3 + (R + 0.3) * (u * np.cos(s) + v * np.sin(s)))[0] for s in np.linspace(0.2, 2.4, 24)]
                g.add(fo(VGroup(VMobject(stroke_color=GREEN, stroke_width=5).set_points_smoothly([[*p, 0] for p in arc]),
                                Arrow([*arc[-2], 0], [*arc[-1], 0], buff=0, stroke_width=5, color=GREEN,
                                      max_tip_length_to_length_ratio=1.0, max_stroke_width_to_length_ratio=40)), ks))
            kg = stage(tt, 0.8, 0.4) * (1 - stage(tt, T_RESET - 0.4, 0.4)) + stage(tt, 10.2, 0.5)
            if kg > 1e-3:
                g.add(fo(Arrow([*c2, 0], [c2[0], c2[1] - 1.05, 0], buff=0, stroke_width=6, color=PINK,
                               max_tip_length_to_length_ratio=0.25), kg))
            # precession path
            kp = stage(tt, 10.6, 0.6)
            if kp > 1e-3:
                ring = [proj(np.array([np.cos(s), np.sin(s), 0]) * LA * np.cos(th) + [0, 0, -LA * np.sin(th)])[0]
                        for s in np.linspace(0, 2 * np.pi, 80)]
                g.add(DashedVMobject(VMobject().set_points_as_corners([[*p, 0] for p in ring]), num_dashes=40)
                      .set_stroke(AMBER, 2.5, opacity=0.8 * kp))
            # legend, bottom left (clear of the swinging wheel)
            items = [(PINK, "gravity", stage(tt, 0.8, 0.4)), (GREEN, "spin", stage(tt, T_SPIN + 0.3, 0.5)),
                     (AMBER, "precession", kp)]
            for i, (col, name, f) in enumerate(items):
                if f > 1e-3:
                    y = -1.45 - 0.48 * i
                    g.add(fo(VGroup(Line([-3.5, y, 0], [-3.05, y, 0], stroke_color=col, stroke_width=6),
                                    L(name, 20, col, BOLD).next_to([-3.05, y, 0], RIGHT, buff=0.15)), f))
            return g
        self.add(fast_redraw(scene))
        self.add(fast_redraw(lambda: fo(L("pivot", 19, AMBER).move_to([PIV[0] - 0.45, PIV[1] - 0.5, 0]),
                                        stage(t.get_value(), 0.6, 0.5) * (1 - stage(t.get_value(), 4.4, 0.4)))))
