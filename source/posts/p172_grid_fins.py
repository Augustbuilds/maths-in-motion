import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template2 import *
from space import rot2, streaks

FC = np.array([1.75, 0.0])           # close-up fin centre
FL = 1.0                              # plate length
NPL = 7; SPC = 0.3
XS = np.linspace(-0.55, 3.95, 160)
DEG = np.pi / 180


def alpha(t):
    return 0.0 if t < 5.2 else 16 * DEG * np.sin(0.85 * (t - 5.2))


def phi_profile(x):
    a = np.clip((x - (FC[0] - FL / 2 - 0.25)) / 0.3, 0, 1)
    b = 1 - 0.45 * np.clip((x - (FC[0] + FL / 2)) / 0.8, 0, 1)
    return a * b


PROF = np.array([phi_profile(x) for x in XS])


def streamline(y0, al):
    ang = al * PROF
    ys = y0 + np.concatenate([[0], np.cumsum(np.tan(ang[1:]) * np.diff(XS))])
    return np.c_[XS, ys]


def lattice(c, s, op, open_k=1.0, ang=0.0):
    """a small grid fin seen face-on: a square lattice."""
    g = VGroup(Square(s, stroke_color=WHITE, stroke_width=2.5).move_to([*c, 0]))
    for k in range(1, 4):
        f = -s / 2 + s * k / 4
        g.add(Line([c[0] - s / 2, c[1] + f, 0], [c[0] + s / 2, c[1] + f, 0], stroke_color=WHITE, stroke_width=1.5))
        g.add(Line([c[0] + f, c[1] - s / 2, 0], [c[0] + f, c[1] + s / 2, 0], stroke_color=WHITE, stroke_width=1.5))
    g.rotate(ang, about_point=[*c, 0])
    return fo(g, op)


_ts = np.linspace(0, 30, 3001)
_ang = np.array([alpha(x) for x in _ts])
_tilt = -0.6 * np.interp(_ts - 0.4, _ts, _ang)


class P172GridFins(WonderLoop2):
    SUBJECT = "Engineering"
    TOPIC = "Grid Fins"
    HOOK = ("Grid fins are the waffle-shaped paddles a returning rocket booster unfolds near its top. Air rushes through "
            "their lattice of little channels. Tilt them and they bend that airflow, so the air pushes back and steers "
            "the falling booster towards its landing spot, even at supersonic speed.")
    CAPS = [("a falling booster unfolds its grid fins", WHITE, 0.3, 4.7),
            ("tilt them: they bend the airflow, the air pushes back", AMBER, 4.8, 9.6),
            ("that push steers the booster towards its landing", GREEN, 9.7, 99)]
    FACTS = [("they work even at supersonic speed, where flat fins struggle", WHITE),
             ("the lattice is strong and short, so it needs little force to turn", CYAN),
             ("grid fins were first used on Soviet missiles in the 1950s", AMBER)]

    def build(self):
        t = self.t

        def scene():
            tt = t.get_value(); g = VGroup(); a = stage(tt, 0.1, 0.5)
            al = alpha(tt)
            # --- booster (left), falling: air streaks move up past it
            tilt = float(np.interp(tt, _ts, _tilt)) * stage(tt, 9.7, 1.0) + 0.0
            bc = np.array([-2.35, -0.1])
            g.add(streaks(-tt * 2.5, 2.0, n=14, box=(-3.95, -0.75, -2.9, 2.7), op=0.3 * a))
            body = Rectangle(width=0.62, height=3.6, stroke_color=WHITE, stroke_width=3).set_fill(BLACK, 1).move_to([*bc, 0])
            body.rotate(tilt, about_point=[*bc, 0])
            g.add(fo(body, a))
            ko = stage(tt, 1.0, 1.2)
            for sx in (-1, 1):
                p = bc + rot2(np.array([sx * (0.31 + 0.27 * ko), 1.45]), tilt)
                g.add(lattice(p, 0.42, a * (0.4 + 0.6 * ko), ang=tilt))
            g.add(fo(L("grid fins", 18, WHITE, BOLD).move_to([bc[0], 2.45, 0]), stage(tt, 1.6, 0.5)))
            g.add(fo(L("falling", 17, WHITE).move_to([bc[0] + 1.0, -1.4, 0]), stage(tt, 0.8, 0.5)))
            g.add(fo(Arrow([bc[0] + 1.0, -1.65, 0], [bc[0] + 1.0, -2.35, 0], buff=0, stroke_width=5, color=WHITE, max_tip_length_to_length_ratio=0.3), stage(tt, 0.8, 0.5)))
            # zoom lines
            kz = stage(tt, 2.2, 0.6)
            p = bc + rot2(np.array([0.31 + 0.27, 1.45]), tilt)
            for dy in (1.2, -1.3):
                g.add(Line([*p, 0], [-0.55, FC[1] + dy, 0], stroke_color=WHITE, stroke_width=1.2, stroke_opacity=0.35 * kz))
            # --- close-up (right): plates seen edge-on, airflow through them
            d = np.array([np.cos(al), np.sin(al)])
            for k in range(NPL):
                yk = FC[1] + (k - (NPL - 1) / 2) * SPC
                c = np.array([FC[0], yk])
                g.add(Line([*(c - d * FL / 2), 0], [*(c + d * FL / 2), 0], stroke_color=WHITE, stroke_width=5).set_stroke(opacity=kz))
            for j in range(NPL - 1):
                y0 = FC[1] + (j - (NPL - 2) / 2) * SPC
                sl = streamline(y0, al)
                g.add(VMobject(stroke_color=CYAN, stroke_width=2).set_points_smoothly(np.c_[sl, np.zeros(len(sl))]).set_stroke(opacity=0.35 * kz))
                for m in range(5):
                    s_ = ((tt * 0.55 + m / 5 + j * 0.13) % 1.0)
                    idx = int(s_ * (len(XS) - 1))
                    g.add(Dot([*sl[idx], 0], radius=0.05, color=CYAN).set_opacity(kz))
            g.add(fo(L("air", 18, CYAN, BOLD).move_to([-0.25, FC[1] + 1.35, 0]), kz))
            # reaction force on the fin
            kf = stage(tt, 5.4, 0.5)
            fmag = np.sin(al) * 4.0
            if abs(fmag) > 0.05:
                g.add(Arrow([FC[0], FC[1] - np.sign(fmag) * 1.15, 0], [FC[0], FC[1] - np.sign(fmag) * 1.15 - fmag, 0], buff=0, stroke_width=8, color=AMBER,
                            max_tip_length_to_length_ratio=0.3).set_opacity(kf))
            g.add(fo(VGroup(L("fin angle", 18, WHITE), L(f"{al / DEG:+.0f}°", 22, AMBER, BOLD)).arrange(RIGHT, buff=0.15).move_to([FC[0], -2.7, 0]), kf))
            return g
        self.add(fast_redraw(scene))
