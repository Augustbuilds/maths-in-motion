import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template2 import *

FX0, FX1 = -3.9, 1.25                  # flow window
XC = -1.7                              # shape position
LANES = [1.55, 0.0, -1.55]
rng = np.random.default_rng(3)
NP = 75
GX = np.linspace(FX0, FX1, 400)


def profile(kind, x):
    if kind == 0:                                   # flat plate
        return np.where(np.abs(x - XC) <= 0.06, 0.45, 0.0)
    if kind == 1:                                   # ball
        return np.sqrt(np.clip(0.42 ** 2 - (x - XC) ** 2, 0, None))
    xf = XC - 0.35; r = 0.36                        # teardrop
    front = np.sqrt(np.clip(r ** 2 - (x - xf) ** 2, 0, None)) * (x < xf)
    u = np.clip((x - xf) / 1.55, 0, 1)
    tail = r * (1 - u ** 1.6) * ((x >= xf) & (x <= xf + 1.55))
    return np.maximum(front, tail)


SPEC = [  # name, Cd, wake length, wake width, colour
    ("flat plate", 1.2, 2.6, 0.5, PINK),
    ("ball", 0.47, 1.4, 0.32, AMBER),
    ("teardrop", 0.04, 0.25, 0.06, GREEN)]
HP = [profile(k, GX) for k in range(3)]
HEFF = []
for k in range(3):
    lb = SPEC[k][2] * 0.35
    he = np.zeros_like(GX)
    for i, x in enumerate(GX):
        d = x - GX
        w = np.where(d >= 0, np.exp(-d / max(lb, 0.05)), np.exp(d / 0.3))
        he[i] = np.max(HP[k] * w)
    HEFF.append(he)
XEND = [GX[np.nonzero(HP[k] > 0)[0][-1]] for k in range(3)]
Y0 = rng.uniform(-0.62, 0.62, (3, NP)); PH = rng.uniform(0, FX1 - FX0, (3, NP)); WPH = rng.uniform(0, 6.28, (3, NP))
LANE_ON = [0.3, 5.2, 6.0]


def spd(t):
    return 1 + smooth01((t - 12.0) / 1.5)


def dist(t):
    # integral of the speed factor (1.1 units/s at speed 1)
    if t < 12.0:
        return 1.1 * t
    ts = np.linspace(12.0, t, 40)
    return 1.1 * (12.0 + np.trapezoid([spd(x) for x in ts], ts))


def flow_y(k, x, y0, wph, tt):
    he = np.interp(x, GX, HEFF[k])
    y = np.sign(y0) * np.sqrt(y0 ** 2 + he ** 2)
    _, _, L_, W_, _ = SPEC[k]
    if x > XEND[k] and abs(y0) < W_ + 0.12:
        dx = x - XEND[k]
        y = y0 * 0.7 + W_ * 0.6 * np.exp(-dx / L_) * np.sin(3.2 * dx + wph + 3 * tt)
        return y, np.exp(-dx / L_)
    return y, 0.0


class P201Drag(WonderLoop2):
    SUBJECT = "Physics"
    TOPIC = "Aerodynamic Drag"
    HOOK = ("Moving through air means shoving it out of the way, and that's drag. Blunt shapes leave a big churning "
            "wake behind them that drags them back; a smooth tapering tail lets the air close up gently. And drag grows "
            "with the square of speed: go twice as fast and you fight four times the drag.")
    CAPS = [("moving through air means shoving it aside: drag", WHITE, 0.3, 5.0),
            ("a smooth tail leaves a small wake: far less drag", GREEN, 5.1, 11.4),
            ("double the speed and drag goes up 4 times", AMBER, 11.5, 99)]
    FACTS = [("Cd: the drag coefficient, a shape's 'slipperiness'", WHITE),
             ("a typical modern EV has a Cd of about 0.2 to 0.25", CYAN),
             ("at motorway speed, most of a car's energy goes on drag", AMBER)]

    def build(self):
        t = self.t

        def scene():
            tt = t.get_value(); g = VGroup(); d = dist(tt); sp = spd(tt)
            for k, yl in enumerate(LANES):
                a = stage(tt, LANE_ON[k], 0.6)
                if a < 1e-3:
                    continue
                col = SPEC[k][4]
                for i in range(NP):
                    x = FX0 + (PH[k, i] + d) % (FX1 - FX0)
                    y, wk = flow_y(k, x, Y0[k, i], WPH[k, i], tt)
                    xb = max(FX0, x - 0.09 * sp)
                    yb, _ = flow_y(k, xb, Y0[k, i], WPH[k, i], tt)
                    c = interpolate_color(ManimColor(WHITE), ManimColor(PINK), min(1, wk * 1.3))
                    fade = min(1, (x - FX0) / 0.4, (FX1 - x) / 0.4)
                    g.add(Line([xb, yl + yb, 0], [x, yl + y, 0], stroke_color=c, stroke_width=2.5, stroke_opacity=0.75 * a * fade))
                # smooth streamlines (faint) and eddies in the wake
                for y0 in (-0.55, -0.38, -0.22, 0.22, 0.38, 0.55):
                    xs = GX[::4]; ys = np.sign(y0) * np.sqrt(y0 ** 2 + np.interp(xs, GX, HEFF[k]) ** 2)
                    g.add(VMobject(stroke_color=WHITE, stroke_width=1.5, stroke_opacity=0.22 * a).set_points_smoothly(np.c_[xs, yl + ys, np.zeros(len(xs))]))
                _, _, L_, W_, _ = SPEC[k]
                if W_ > 0.1:
                    for e in range(6):
                        f = ((d * 0.45 / (L_ * 1.6)) + e / 6) % 1.0
                        ex = XEND[k] + 0.25 + f * L_ * 1.6
                        if ex > FX1 - 0.2:
                            continue
                        ey = yl + (W_ * 0.55) * (1 if e % 2 else -1)
                        r = W_ * 0.5 * (0.6 + 0.6 * f)
                        rot = (5 * tt) * (1 if e % 2 else -1)
                        sp_pts = [[ex + r * u * np.cos(rot + 9 * u), ey + r * u * np.sin(rot + 9 * u), 0] for u in np.linspace(0.15, 1, 24)]
                        g.add(VMobject(stroke_color=PINK, stroke_width=3, stroke_opacity=0.8 * a * (1 - f)).set_points_smoothly(sp_pts))
                # the shape
                pts = [[x, yl + h, 0] for x, h in zip(GX, HP[k]) if h > 0] + [[x, yl - h, 0] for x, h in zip(GX[::-1], HP[k][::-1]) if h > 0]
                if k == 0:
                    shape = Rectangle(width=0.12, height=0.9, stroke_width=0).set_fill(WHITE, 1).move_to([XC, yl, 0])
                elif k == 1:
                    shape = Circle(0.42, stroke_width=0).set_fill(WHITE, 1).move_to([XC, yl, 0])
                else:
                    shape = Polygon(*pts, stroke_width=0).set_fill(WHITE, 1)
                g.add(fo(shape, a))
                # right panel: name, Cd, drag bar
                name, cd, *_ = SPEC[k]
                drag = cd * sp ** 2
                w = 2.25 * drag / (1.2 * 4)
                bx = 1.6
                g.add(fo(VGroup(L(name, 18, col, BOLD), L(f"Cd {cd:g}", 16, WHITE)).arrange(RIGHT, buff=0.2).move_to([bx, yl + 0.32, 0], aligned_edge=LEFT), a))
                g.add(fo(Rectangle(width=2.25, height=0.26, stroke_color=WHITE, stroke_width=1.5, stroke_opacity=0.5).move_to([bx + 1.125, yl - 0.12, 0]), a))
                g.add(Rectangle(width=max(w, 0.03), height=0.2, stroke_width=0).set_fill(col, 0.9 * a).move_to([bx + max(w, 0.03) / 2, yl - 0.12, 0]))
            ka = stage(tt, 0.4, 0.5)
            g.add(fo(L("drag", 16, WHITE).move_to([2.72, 2.42, 0]), ka))
            g.add(fo(VGroup(L("air speed", 16, WHITE), L(f"{60 * sp:.0f} km/h", 22, AMBER if sp > 1.01 else WHITE, BOLD)).arrange(RIGHT, buff=0.15)
                     .move_to([-1.35, -2.65, 0]), ka))
            kx = stage(tt, 13.6, 0.5)
            g.add(fo(VGroup(L("speed ×2", 19, AMBER, BOLD), L("→", 19, WHITE), L("drag ×4", 19, PINK, BOLD)).arrange(RIGHT, buff=0.15).move_to([2.35, -2.65, 0]), kx))
            return g
        self.add(fast_redraw(scene))
