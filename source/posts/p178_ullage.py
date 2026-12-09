import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template2 import *
from manim.mobject.geometry.boolean_ops import Intersection

TC = np.array([-0.7, 0.35]); TW, TH = 3.0, 4.0
X0, X1 = TC[0] - TW / 2 + 0.2, TC[0] + TW / 2 - 0.2
Y0, Y1 = TC[1] - TH / 2 + 0.2, TC[1] + TH / 2 - 0.2
rng = np.random.default_rng(14)
N = 60
HOME = np.c_[rng.uniform(X0 + 0.35, X1 - 0.35, N), rng.uniform(Y0 + 0.5, Y1 - 0.35, N)]
PH = rng.uniform(0, 2 * np.pi, (N, 2)); FR = rng.uniform(0.25, 0.5, (N, 2)); RAD = rng.uniform(0.09, 0.2, N)
rows = []
for k in range(N):
    r, c = divmod(k, 10)
    rows.append([X0 + 0.15 + c * 0.26 + (0.13 if r % 2 else 0), Y0 + 0.14 + r * 0.23])
POOL = np.array(rows)
ORDER = np.argsort(HOME[:, 1])
T_ULL, T_SET, T_MAIN = 5.1, 5.4, 9.9
POOL_TOP0 = Y0 + 0.14 + 5 * 0.23 + 0.15


def floating(t):
    return HOME + 0.35 * np.sin(PH + FR * t)


class P178Ullage(WonderLoop2):
    SUBJECT = "Physics"
    TOPIC = "Ullage: Fuel in Zero-g"
    HOOK = ("In space a rocket's fuel floats around its tank in blobs, with gas bubbles mixed in. Light the engine like "
            "that and it could gulp gas instead of fuel. So first, small thrusters give the ship a gentle push. The "
            "liquid settles to the bottom of the tank, over the engine's intake, and then the main engine lights.")
    CAPS = [("in zero-g, the fuel floats around the tank", WHITE, 0.3, 4.9),
            ("small thrusters push gently: the fuel settles", CYAN, 5.0, 9.7),
            ("now the engine drinks pure liquid: it can light", GREEN, 9.8, 99)]
    FACTS = [("the gas space above the fuel is called the ullage", WHITE),
             ("some tanks use sponges or vanes to hold fuel at the outlet", CYAN),
             ("a tiny push of a thousandth of a g is often enough", AMBER)]

    def build(self):
        t = self.t
        self.reveal(VGroup(RoundedRectangle(corner_radius=0.6, width=TW, height=TH, stroke_color=WHITE, stroke_width=4).move_to([*TC, 0]),
                           Polygon([TC[0] - 0.22, TC[1] - TH / 2, 0], [TC[0] + 0.22, TC[1] - TH / 2, 0], [TC[0] + 0.45, TC[1] - TH / 2 - 0.55, 0],
                                   [TC[0] - 0.45, TC[1] - TH / 2 - 0.55, 0], stroke_color=WHITE, stroke_width=3).set_fill(BLACK, 1),
                           ), 0.1)

        def scene():
            tt = t.get_value(); g = VGroup(); a = stage(tt, 0.1, 0.5)
            fl = floating(tt)
            # each drop heads to its place in the pool, lowest drops first
            pos = fl.copy(); merge = stage(tt, 8.2, 0.7)
            for rank, k in enumerate(ORDER):
                m = smooth01((tt - T_SET - 0.03 * rank) / 1.4)
                pos[k] = fl[k] + (POOL[rank] - fl[k]) * m
            drain = 0.6 * stage(tt, T_MAIN + 0.3, 14.0)
            top = POOL_TOP0 - drain * (POOL_TOP0 - Y0 - 0.1)
            if merge > 1e-3:
                inner = RoundedRectangle(corner_radius=0.52, width=TW - 0.16, height=TH - 0.16).move_to([*TC, 0])
                box = Rectangle(width=TW, height=top - (TC[1] - TH / 2)).move_to([TC[0], (top + TC[1] - TH / 2) / 2, 0])
                g.add(Intersection(inner, box, stroke_width=0).set_fill(AMBER, 0.9 * merge))
            for k in range(N):
                if merge < 0.999:
                    g.add(Circle(RAD[k] * (1 - 0.35 * stage(tt, T_SET, 2.0)) + 0.04, stroke_width=0).set_fill(AMBER, 0.9 * a * (1 - merge)).move_to([*pos[k], 0]))
            # gas bubbles near the intake while floating
            kb = 1 - stage(tt, T_SET + 0.5, 1.0)
            for j in range(5):
                ph = (tt * 0.5 + j / 5) % 1.0
                g.add(Circle(0.12 + 0.05 * j % 2, stroke_color=WHITE, stroke_width=2).move_to([TC[0] - 0.6 + 0.3 * j, Y0 + 0.2 + 0.6 * ph, 0]).set_stroke(opacity=0.6 * kb * a))
            kq = stage(tt, 1.5, 0.5) * kb
            g.add(fo(L("gas at the intake!", 18, PINK, BOLD).next_to([TC[0] + 0.55, TC[1] - TH / 2 - 0.25, 0], RIGHT, buff=0.1), kq))
            g.add(fo(L("intake", 16, WHITE).next_to([TC[0] + 0.55, TC[1] - TH / 2 - 0.25, 0], RIGHT, buff=0.1), a * (1 - kq)))
            # ullage thrusters (small, either side) and main engine
            ku = stage(tt, T_ULL, 0.2) * (1 - stage(tt, T_MAIN + 0.6, 0.4))
            for s in (-1, 1):
                x = TC[0] + s * (TW / 2 + 0.12)
                g.add(fo(Rectangle(width=0.18, height=0.3, stroke_width=0).set_fill(WHITE, 0.85).move_to([x, Y0 + 0.1, 0]), a))
                if ku > 1e-3:
                    ln = 0.55 * ku * (1 + 0.15 * np.sin(37 * tt + s))
                    g.add(Polygon([x - 0.08, Y0 - 0.05, 0], [x + 0.08, Y0 - 0.05, 0], [x, Y0 - 0.05 - ln, 0], stroke_width=0).set_fill(CYAN, 0.9))
            km = stage(tt, T_MAIN, 0.4)
            if km > 1e-3:
                yb = TC[1] - TH / 2 - 0.55
                ln = 1.0 * km * (1 + 0.1 * np.sin(29 * tt))
                g.add(Polygon([TC[0] - 0.4, yb, 0], [TC[0] + 0.4, yb, 0], [TC[0], yb - ln, 0], stroke_width=0).set_fill(AMBER, 0.9))
                g.add(Polygon([TC[0] - 0.18, yb, 0], [TC[0] + 0.18, yb, 0], [TC[0], yb - ln * 0.55, 0], stroke_width=0).set_fill(WHITE, 0.9))
            # readout: acceleration
            acc = "0 g" if tt < T_ULL else ("0.001 g" if tt < T_MAIN else "0.5 g")
            col = WHITE if tt < T_ULL else (CYAN if tt < T_MAIN else GREEN)
            g.add(fo(VGroup(L("push", 19, WHITE), L(acc, 26, col, BOLD)).arrange(DOWN, buff=0.1).move_to([2.55, 0.9, 0]), stage(tt, 0.6, 0.4)))
            g.add(fo(VGroup(L("thrusters", 17, CYAN, BOLD), Arrow([2.55, -0.55, 0], [2.55, 0.15, 0], buff=0, stroke_width=5, color=CYAN, max_tip_length_to_length_ratio=0.3))
                     .arrange(DOWN, buff=0.1).move_to([2.55, -0.5, 0]), ku))
            return g
        self.add(fast_redraw(scene))
