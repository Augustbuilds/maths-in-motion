import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template2 import *

C = np.array([0.0, 0.8]); RC = 1.05          # coil (seen end-on) centre and radius
MX = 2.75                                    # magnets' inner faces
CM = np.array([0.0, -1.6]); RM = 0.48       # split-ring commutator
T_ON, T_GO = 2.2, 4.2
# angle of the coil: integrate a speed that ramps up
_dt = 1 / 240
_ts = np.arange(0, 30, _dt)
_w = 2.4 * np.clip((_ts - T_GO) / 3.0, 0, 1) ** 2
_th = np.cumsum(_w) * _dt


def theta(t):
    return float(np.interp(t, _ts, _th))


class P137ElectricMotor(WonderLoop2):
    SUBJECT = "Physics"
    TOPIC = "Electric Motor"
    HOOK = ("How an electric motor spins: a wire carrying current inside a magnet's field gets pushed sideways. Loop the "
            "wire into a coil and one side is pushed up while the other is pushed down, so it turns. A split ring flips "
            "the current every half turn, so it keeps turning the same way.")
    CAPS = [("a current in a magnetic field gets a push", WHITE, 0.3, 4.1),
            ("one side pushed up, the other down: it turns", CYAN, 4.2, 9.4),
            ("a split ring flips the current every half turn", GREEN, 9.5, 99)]
    FACTS = [("electric motors use about half the world's electricity", WHITE),
             ("Michael Faraday made the first one in 1821", AMBER),
             ("spin a motor by hand and it becomes a generator", CYAN)]

    def build(self):
        t = self.t
        # magnets
        for sx, name, col in ((-1, "N", PINK), (1, "S", CYAN)):
            blk = Rectangle(width=1.0, height=2.9, stroke_width=0).set_fill(col, 0.85).move_to([sx * (MX + 0.5), C[1], 0])
            self.reveal(VGroup(blk, L(name, 40, BLACK, BOLD).move_to(blk)), 0.2)
        # field lines N -> S
        fl = VGroup()
        for y in np.linspace(C[1] - 1.15, C[1] + 1.15, 5):
            fl.add(Line([-MX + 0.05, y, 0], [MX - 0.05, y, 0], stroke_color=WHITE, stroke_width=1.5, stroke_opacity=0.35))
            fl.add(Arrow([0.9, y, 0], [1.25, y, 0], buff=0, stroke_width=2, color=WHITE, max_tip_length_to_length_ratio=0.5).set_opacity(0.45))
        self.reveal(fl, 0.6)
        self.reveal(L("magnetic field", 18, WHITE).move_to([1.85, C[1] + 1.62, 0]), 0.9)

        def scene():
            tt = t.get_value(); g = VGroup()
            th = theta(tt); a = stage(tt, 1.0, 0.6); kc = stage(tt, T_ON, 0.5)
            A = C + RC * np.array([np.cos(th), np.sin(th)]); B = C - RC * np.array([np.cos(th), np.sin(th)])
            g.add(fo(Line([*A, 0], [*B, 0], stroke_color=AMBER, stroke_width=5), a))
            g.add(fo(Line([*CM, 0], [*C, 0], stroke_color=WHITE, stroke_width=3, stroke_opacity=0.35), a))
            # which wire is on the right gets current out of the page (dot), left gets into the page (cross)
            for P, colw in ((A, GREEN), (B, AMBER)):
                out = P[0] >= C[0]
                g.add(fo(Circle(0.24, stroke_color=WHITE, stroke_width=3).set_fill(colw, 1).move_to([*P, 0]), a))
                if kc > 1e-3:
                    if out:
                        g.add(Dot([*P, 0], radius=0.07, color=BLACK).set_opacity(kc))
                    else:
                        d = 0.12
                        g.add(fo(VGroup(Line([P[0] - d, P[1] - d, 0], [P[0] + d, P[1] + d, 0], stroke_color=BLACK, stroke_width=5),
                                        Line([P[0] - d, P[1] + d, 0], [P[0] + d, P[1] - d, 0], stroke_color=BLACK, stroke_width=5)), kc))
                    # force: up on the right-hand wire, down on the left-hand one
                    kf = stage(tt, 3.0, 0.5)
                    if kf > 1e-3:
                        s = 1 if out else -1
                        g.add(Arrow([P[0], P[1] + s * 0.26, 0], [P[0], P[1] + s * 0.8, 0], buff=0, stroke_width=7, color=WHITE,
                                    max_tip_length_to_length_ratio=0.35).set_opacity(kf))
            # commutator: two half-rings that turn with the coil, brushes fixed left (+) and right (-)
            for k, col in ((0, GREEN), (1, AMBER)):
                st = th + np.pi / 2 + 0.12 + k * np.pi
                g.add(fo(AnnularSector(inner_radius=RM - 0.17, outer_radius=RM, angle=np.pi - 0.24, start_angle=st,
                                       arc_center=[*CM, 0], stroke_width=0).set_fill(col, 1), a))
            for sx, sign, col in ((-1, "+", PINK), (1, "−", CYAN)):
                bx = CM[0] + sx * (RM + 0.17)
                g.add(fo(Rectangle(width=0.3, height=0.24, stroke_width=0).set_fill(WHITE, 0.9).move_to([bx, CM[1], 0]), a))
                g.add(fo(L(sign, 30, col, BOLD).move_to([bx + sx * 0.42, CM[1], 0]), a))
            g.add(fo(L("split ring", 18, WHITE).move_to([CM[0] - 2.05, CM[1], 0]), a))
            # flash when the current flips (coil passes vertical)
            if tt > T_GO:
                ph = (th - np.pi / 2) % np.pi
                fl = max(0.0, 1 - min(ph, np.pi - ph) / 0.35)
                if fl > 1e-3:
                    g.add(fo(L("flip!", 22, GREEN, BOLD).move_to([CM[0] + 1.75, CM[1] - 0.05, 0]), fl * stage(tt, 9.5, 0.4) + 0 * fl))
            # current key
            if kc > 1e-3:
                i_out = VGroup(Circle(0.16, stroke_color=WHITE, stroke_width=2.5), Dot(radius=0.05, color=WHITE))
                d = 0.08
                i_in = VGroup(Circle(0.16, stroke_color=WHITE, stroke_width=2.5),
                              Line([-d, -d, 0], [d, d, 0], stroke_color=WHITE, stroke_width=3), Line([-d, d, 0], [d, -d, 0], stroke_color=WHITE, stroke_width=3))
                key = VGroup(i_out, L("current out of screen", 17, WHITE), i_in, L("into screen", 17, WHITE)).arrange(RIGHT, buff=0.15)
                key[2].shift(RIGHT * 0.3); key[3].shift(RIGHT * 0.3)
                g.add(fo(key.move_to([0, -2.55, 0]), kc))
            return g
        self.add(fast_redraw(scene))
