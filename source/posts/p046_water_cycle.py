import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template import *

D = 18.0
SEA_Y = -1.45
MOUNT = [np.array(p) for p in ([0.2, SEA_Y, 0], [1.1, -0.6, 0], [2.3, 0.85, 0], [3.1, 0.1, 0], [4.1, -0.5, 0])]
CLOUD = np.array([1.35, 2.35, 0])


def fade(s, a=0.12, b=0.16):
    return smooth01(s / a) * smooth01((1 - s) / b)


def mount_y(x):
    xs = [p[0] for p in MOUNT]; ys = [p[1] for p in MOUNT]
    return np.interp(x, xs, ys)


class P046WaterCycle(WonderLoop):
    SUBJECT = "Earth Science"
    TOPIC = "The Water Cycle"
    DURATION = D
    HOOK = ("The water in your glass has been rain, cloud, river and ocean countless times. The Sun lifts it up, "
            "the sky lets it fall, and rivers carry it home. The same water, going round and round.")

    def build(self):
        t = self.t
        sun = VGroup(Dot([-3.05, 2.6, 0], radius=0.55, color=AMBER).set_opacity(0.15), Dot([-3.05, 2.6, 0], radius=0.32, color=AMBER))
        self.reveal(sun, 0.3)
        sea = Rectangle(width=4.5, height=3.0, stroke_width=0, fill_color=CYAN, fill_opacity=0.12).move_to([-1.85, SEA_Y - 1.5, 0])
        self.reveal(sea, 0.8)
        def waves():
            tt = t.get_value(); f = self.k(0.8)
            xs = np.linspace(-4.1, 0.4, 120)
            return VMobject(stroke_color=CYAN, stroke_width=3, stroke_opacity=f).set_points_smoothly([[x, SEA_Y + 0.05 * np.sin(4 * x - 2 * tt), 0] for x in xs])
        self.add(always_redraw(waves))
        land = Polygon(*MOUNT, [4.1, -4.1, 0], [0.2, -4.1, 0], stroke_width=0, fill_color=WHITE, fill_opacity=0.06)
        self.reveal(land, 1.2)
        self.draw(VMobject(stroke_color=WHITE, stroke_width=3, stroke_opacity=0.8).set_points_as_corners(MOUNT), 1.2, 1.0)

        # cloud grows as water arrives
        def cloud():
            tt = t.get_value(); fk = self.kf(); a = stage(tt, 4.0, 2.0)
            g = VGroup()
            for dx, dy, r in ((-0.7, 0, 0.35), (-0.25, 0.18, 0.48), (0.3, 0.12, 0.44), (0.75, -0.02, 0.33), (0.0, -0.12, 0.4)):
                g.add(Circle(radius=r * (0.4 + 0.6 * a), stroke_width=0, fill_color=WHITE, fill_opacity=0.85 * a * fk).move_to(CLOUD + np.array([dx, dy, 0]) * (0.5 + 0.5 * a)))
            return g
        self.add(always_redraw(cloud))

        evap = [CubicBezier([x, SEA_Y, 0], [x + 0.2, 0.2, 0], [x + 1.2, 1.8, 0], CLOUD + LEFT * 0.4) for x in (-3.2, -2.3, -1.4)]
        river = CubicBezier([2.2, 0.75, 0], [1.6, 0.0, 0], [0.9, -1.0, 0], [-0.5, SEA_Y + 0.02, 0])

        def flows():
            tt = t.get_value(); fk = self.kf(); g = VGroup()
            ev = self.k(2.4)
            for k, pth in enumerate(evap):
                for i in range(5):
                    s = (i / 5 + (tt + k * 0.7) / 4.0) % 1
                    p = pth.point_from_proportion(s) + RIGHT * 0.08 * np.sin(12 * s + i)
                    g.add(Dot(p, radius=0.045, color=CYAN).set_opacity(fade(s) * ev * 0.9))
            rn = self.k(7.0)
            if rn > 1e-3:
                for i in range(22):
                    x = 0.8 + (i * 0.617) % 1.3 * 1.25
                    s = (i * 0.37 + tt / 1.1) % 1
                    y0 = CLOUD[1] - 0.45; y1 = mount_y(x)
                    y = y0 + (y1 - y0) * s
                    g.add(Line([x, y, 0], [x - 0.04, y - 0.2, 0], stroke_color=CYAN, stroke_width=2.5, stroke_opacity=rn * fade(s, 0.05, 0.1)))
            rv = self.k(9.0)
            if rv > 1e-3:
                for i in range(9):
                    s = (i / 9 + tt / 3.0) % 1
                    g.add(Dot(river.point_from_proportion(s), radius=0.05, color=CYAN).set_opacity(rv * fade(s)))
                g.add(river.copy().set_stroke(CYAN, 3, opacity=0.35 * rv))
            return g
        self.add(always_redraw(flows))

        labs = [("evaporation", AMBER, [-2.5, 0.55, 0], 2.6), ("condensation", WHITE, CLOUD + LEFT * 2.1 + UP * 0.3, 4.6),
                ("precipitation", CYAN, [3.2, 1.85, 0], 7.2), ("collection", GREEN, [-1.6, -2.05, 0], 9.4)]
        for s, c, p, st in labs:
            self.reveal(T(s, size=17, color=c, weight=MEDIUM).move_to(p), st)
        subs = [("heat lifts water as vapour", [-2.5, 0.25, 0], 3.0), ("vapour cools into droplets", CLOUD + LEFT * 2.1, 5.0),
                ("droplets fall as rain", [3.2, 1.55, 0], 7.6), ("rivers carry it back", [-1.6, -2.35, 0], 9.8)]
        for s, p, st in subs:
            self.reveal(T(s, size=13, opacity=0.6).move_to(p), st)
        self.reveal(T("the same water, going round for billions of years", size=16, opacity=0.65).move_to([0, -3.25, 0]), 11.0)
