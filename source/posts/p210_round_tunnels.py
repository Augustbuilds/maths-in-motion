import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template2 import *

SQ = np.array([-1.95, -0.1]); HS = 0.8           # square tunnel centre, half side
CI = np.array([1.95, -0.1]); RC = 0.9             # round tunnel centre, radius
X0, X1, Y0, Y1 = -3.9, 3.9, -2.25, 2.35
PX = 60
GX, GY = np.meshgrid(np.linspace(X0, X1, int((X1 - X0) * PX)), np.linspace(Y1, Y0, int((Y1 - Y0) * PX)))


def stress_field():
    # round hole under even pressure (Kirsch): hoop stress 2p at the wall, falling as a^2/r^2
    r = np.hypot(GX - CI[0], GY - CI[1])
    s_c = 1 + (RC / np.maximum(r, RC)) ** 2
    inside_c = r < RC
    # square hole: like the round one along the sides, with sharp peaks at the corners
    dx, dy = np.abs(GX - SQ[0]), np.abs(GY - SQ[1])
    d_box = np.hypot(np.maximum(dx - HS, 0), np.maximum(dy - HS, 0)) + np.maximum(np.minimum(dx - HS, 0), np.minimum(dy - HS, 0)) * 0
    s_s = 1 + 0.9 * np.exp(-np.maximum(np.maximum(dx, dy) - HS, 0) / 0.45)
    for sx in (-1, 1):
        for sy in (-1, 1):
            dc = np.hypot(GX - (SQ[0] + sx * HS), GY - (SQ[1] + sy * HS))
            s_s += 3.2 * np.exp(-dc / 0.22)
    inside_s = (dx < HS) & (dy < HS)
    near_s = np.maximum(dx, dy) < 1.9
    s = 1 + (s_s - 1) + (s_c - 1)
    s[inside_c | inside_s] = 0
    return s


S = stress_field()


def stress_img(k):
    v = np.clip((S - 1) / 3.2, 0, 1)
    amber = np.array([0xFF, 0xB0, 0x20]); pink = np.array([0xFF, 0x4D, 0x8D]); cyan = np.array([0x22, 0xD3, 0xEE])
    col = np.where(v[..., None] < 0.4, cyan * (1 - v[..., None] / 0.4) + amber * (v[..., None] / 0.4),
                   amber * (1 - (v[..., None] - 0.4) / 0.6) + pink * ((v[..., None] - 0.4) / 0.6))
    a = np.clip((v - 0.06) * 1.6, 0, 1) ** 0.85 * k * (S > 0)
    img = np.zeros(GX.shape + (4,), np.uint8)
    img[..., :3] = col.astype(np.uint8); img[..., 3] = (255 * a * 0.9).astype(np.uint8)
    im = ImageMobject(img); im.set_resampling_algorithm(RESAMPLING_ALGORITHMS["linear"])
    return im.stretch_to_fit_width(X1 - X0).stretch_to_fit_height(Y1 - Y0).move_to([(X0 + X1) / 2, (Y0 + Y1) / 2, 0])


rng = np.random.default_rng(12)
SOIL = np.c_[rng.uniform(X0, X1, 520), rng.uniform(Y0, Y1, 520)]
SOIL = SOIL[~((np.abs(SOIL[:, 0] - SQ[0]) < HS + 0.05) & (np.abs(SOIL[:, 1] - SQ[1]) < HS + 0.05)) & (np.hypot(SOIL[:, 0] - CI[0], SOIL[:, 1] - CI[1]) > RC + 0.05)]
CRACKS = []
for sx in (-1, 1):
    for sy in (-1, 1):
        p = SQ + np.array([sx, sy]) * HS; pts = [p.copy()]
        d = np.array([sx, sy]) / np.sqrt(2)
        for k in range(6):
            p = p + 0.11 * d + rng.normal(0, 0.05, 2); pts.append(p.copy())
        CRACKS.append(np.array(pts))


class P210RoundTunnels(WonderLoop2):
    SUBJECT = "Engineering"
    TOPIC = "Why Tunnels Are Round"
    HOOK = ("Why are tunnels round? Underground, the rock and soil press in from every side. A square opening funnels "
            "that load into its corners, where stress piles up until it cracks. A circle has no corners: the load "
            "flows evenly around it, squeezing the lining into a ring that only gets tighter. And a spinning boring "
            "machine cuts round holes anyway.")
    CAPS = [("underground, the ground presses in from every side", WHITE, 0.3, 5.0),
            ("a square funnels the load into its corners: cracks", PINK, 5.1, 11.0),
            ("a circle shares the load evenly, and drills cut round", GREEN, 11.1, 99)]
    FACTS = [("a ring squeezed evenly only gets stronger", WHITE),
             ("arches and domes use the same trick", AMBER),
             ("boring machines line the tunnel with concrete rings as they go", CYAN)]

    def build(self):
        t = self.t
        soil = VGroup(*[Dot([*p, 0], radius=0.022, color=AMBER).set_opacity(0.35) for p in SOIL])
        soil.add(Square(2 * HS, stroke_color=WHITE, stroke_width=4).move_to([*SQ, 0]))
        soil.add(Circle(RC, stroke_color=WHITE, stroke_width=4).move_to([*CI, 0]))
        self.reveal(soil, 0.1)
        self.add(fast_redraw(lambda: Group(stress_img(stage(t.get_value(), 5.1, 1.0)))))

        def scene():
            tt = t.get_value(); g = VGroup()
            # load arrows
            ka = stage(tt, 0.5, 0.6) * (1 - 0.6 * stage(tt, 5.3, 0.6))
            pulse = 0.06 * np.sin(4 * tt)
            for s in (-1, 1):
                for k in (-0.5, 0, 0.5):
                    for ax in (0, 1):
                        e = SQ + (np.array([s * (HS + 0.1), k * HS * 1.6]) if ax == 0 else np.array([k * HS * 1.6, s * (HS + 0.1)]))
                        o = e + (np.array([s * (0.55 + pulse), 0]) if ax == 0 else np.array([0, s * (0.55 + pulse)]))
                        g.add(Arrow([*o, 0], [*e, 0], buff=0, stroke_width=4, color=AMBER, max_tip_length_to_length_ratio=0.3).set_opacity(ka))
            for a in np.linspace(0, 2 * np.pi, 12, endpoint=False):
                d = np.array([np.cos(a), np.sin(a)])
                g.add(Arrow([*(CI + d * (RC + 0.65 + pulse)), 0], [*(CI + d * (RC + 0.1)), 0], buff=0, stroke_width=4, color=AMBER, max_tip_length_to_length_ratio=0.3).set_opacity(ka))
            # cracks at the square's corners
            kc = stage(tt, 7.0, 2.0)
            if kc > 1e-3:
                for c in CRACKS:
                    n = max(2, int(len(c) * kc))
                    g.add(VMobject(stroke_color=PINK, stroke_width=4).set_points_as_corners(np.c_[c[:n], np.zeros(n)]))
            ks = stage(tt, 5.6, 0.5)
            g.add(fo(VGroup(L("square", 18, WHITE, BOLD), L("stress piles up at the corners", 15, PINK)).arrange(DOWN, buff=0.08).move_to([SQ[0], -1.85, 0]), ks))
            g.add(fo(VGroup(L("round", 18, WHITE, BOLD), L("load shared evenly", 15, CYAN)).arrange(DOWN, buff=0.08).move_to([CI[0], -1.85, 0]), ks))
            # boring machine + lining rings in the round tunnel
            kb = stage(tt, 11.3, 0.6)
            if kb > 1e-3:
                rot = 1.2 * (tt - 11.3)
                head = VGroup(Circle(RC - 0.12, stroke_color=AMBER, stroke_width=3).set_fill(AMBER, 0.18).move_to([*CI, 0]))
                for k in range(6):
                    a = rot + k * np.pi / 3
                    head.add(Line([*CI, 0], [*(CI + (RC - 0.14) * np.array([np.cos(a), np.sin(a)])), 0], stroke_color=AMBER, stroke_width=4))
                    for rr in (0.3, 0.55):
                        head.add(Dot([*(CI + rr * np.array([np.cos(a + 0.25), np.sin(a + 0.25)])), 0], radius=0.045, color=WHITE))
                head.add(Dot([*CI, 0], radius=0.09, color=AMBER))
                g.add(fo(head, kb))
                for k in range(6):
                    kk = stage(tt, 13.0 + 0.6 * k, 0.4)
                    if kk > 1e-3:
                        a0 = np.pi / 2 + k * np.pi / 3
                        g.add(Arc(radius=RC - 0.04, start_angle=a0 + 0.04, angle=np.pi / 3 - 0.08, stroke_color=GREEN, stroke_width=9)
                              .move_arc_center_to([*CI, 0]).set_stroke(opacity=kk))
                g.add(fo(L("boring machine", 15, AMBER, BOLD).move_to([CI[0], CI[1] + RC + 0.32, 0]), kb))
                g.add(fo(L("concrete rings", 15, GREEN, BOLD).move_to([CI[0], CI[1] + RC + 0.62, 0]), stage(tt, 13.0, 0.5)))
            g.add(fo(VGroup(L("stress", 14, WHITE), Rectangle(width=0.3, height=0.14, stroke_width=0).set_fill(CYAN, 0.8),
                            Rectangle(width=0.3, height=0.14, stroke_width=0).set_fill(AMBER, 0.9), Rectangle(width=0.3, height=0.14, stroke_width=0).set_fill(PINK, 1),
                            L("high", 14, PINK)).arrange(RIGHT, buff=0.08).move_to([0, 2.15, 0]), stage(tt, 5.3, 0.5)))
            return g
        self.add(fast_redraw(scene))
