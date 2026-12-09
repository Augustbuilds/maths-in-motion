import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template2 import *
from space import rocket, streaks, rot2

VE = 3.3
M0, M1E = 100.0, 28.0            # stage 1: full stack, after stage-1 burn
M2, M2E = 22.0, 5.0              # stage 2: after drop, after stage-2 burn
SSTO = VE * np.log(100 / 12.0)   # one stage, same total propellant and structure
T1A, T1B, T_SEP, T2A, T2B = 1.0, 6.6, 7.0, 7.5, 12.8
RX, RY = -2.3, -0.25
BH, BW = 2.0, 0.62               # booster


def masses(t):
    f1 = np.clip((t - T1A) / (T1B - T1A), 0, 1)
    f2 = np.clip((t - T2A) / (T2B - T2A), 0, 1)
    return f1, f2


def dv(t):
    f1, f2 = masses(t)
    v = VE * np.log(M0 / (M0 - f1 * (M0 - M1E)))
    if t >= T_SEP:
        v += VE * np.log(M2 / (M2 - f2 * (M2 - M2E)))
    return v


_ts = np.linspace(0, 30, 3001)
_d = np.cumsum(0.3 + 0.45 * np.array([dv(x) for x in _ts])) * (_ts[1] - _ts[0])


def booster(c, ang, fuel, flame, tt, op):
    c = np.array(c, float)
    P = lambda x, y: [*(c + rot2(np.array([x, y]), ang)), 0]
    g = VGroup(Polygon(P(-BW / 2, -BH / 2), P(BW / 2, -BH / 2), P(BW / 2, BH / 2), P(-BW / 2, BH / 2), stroke_color=WHITE, stroke_width=3).set_fill(BLACK, 1))
    t0, t1 = -BH / 2 + 0.2, BH / 2 - 0.15
    g.add(Polygon(P(-BW / 2 + 0.07, t0), P(BW / 2 - 0.07, t0), P(BW / 2 - 0.07, t1), P(-BW / 2 + 0.07, t1), stroke_color=WHITE, stroke_width=1.5, stroke_opacity=0.5))
    if fuel > 0.005:
        lv = t0 + (t1 - t0) * fuel
        g.add(Polygon(P(-BW / 2 + 0.07, t0), P(BW / 2 - 0.07, t0), P(BW / 2 - 0.07, lv), P(-BW / 2 + 0.07, lv), stroke_width=0).set_fill(AMBER, 0.85))
    for s in (-1, 1):
        g.add(Polygon(P(s * BW / 2, -BH / 2 + 0.35), P(s * (BW / 2 + 0.3), -BH / 2 - 0.05), P(s * BW / 2, -BH / 2), stroke_width=0).set_fill(WHITE, 0.9))
    g.add(Polygon(P(-0.12, -BH / 2), P(0.12, -BH / 2), P(0.2, -BH / 2 - 0.22), P(-0.2, -BH / 2 - 0.22), stroke_width=0).set_fill(WHITE, 0.8))
    if flame > 1e-3:
        for k, (col, wd, ln) in enumerate(((AMBER, 0.4, 1.2), (WHITE, 0.18, 0.62))):
            fl = ln * flame * (1 + 0.12 * np.sin(31 * tt + k * 2))
            g.add(Polygon(P(-wd / 2, -BH / 2 - 0.22), P(wd / 2, -BH / 2 - 0.22), P(0, -BH / 2 - 0.22 - fl), stroke_width=0).set_fill(col, 0.9))
    return fo(g, op)


class P165Staging(WonderLoop2):
    SUBJECT = "Engineering"
    TOPIC = "Rocket Staging"
    HOOK = ("Rocket staging: once a rocket's lower stage has burned its fuel, its big empty tanks are dead weight. So the "
            "rocket drops them and lights a smaller stage on top. With the same fuel, two stages reach far higher speeds "
            "than one, which is why almost every orbital rocket has at least two.")
    CAPS = [("stage 1 burns its fuel: the tanks go empty", WHITE, 0.3, 6.9),
            ("drop the empty stage, light the next one", AMBER, 7.0, 10.4),
            ("same fuel, far more speed than one stage", GREEN, 10.5, 99)]
    FACTS = [("why carry empty tanks? every kilogram costs speed", WHITE),
             ("some boosters now fly back and land to be reused", CYAN),
             ("the idea goes back to 16th-century multi-stage rockets", AMBER)]

    def build(self):
        t = self.t

        def scene():
            tt = t.get_value(); g = VGroup(); a = stage(tt, 0.1, 0.5)
            f1, f2 = masses(tt); v = dv(tt)
            g.add(streaks(float(np.interp(tt, _ts, _d)), 0.4 + 0.4 * v, n=16, box=(-3.95, -0.6, -2.9, 2.7), op=0.35 * a))
            up_c = np.array([RX, RY + BH / 2 + 0.75])
            up_c = up_c + (np.array([RX, 0.1]) - up_c) * smooth01((tt - T_SEP - 1.0) / 2.0)
            # booster: attached, then falls away
            if tt < T_SEP:
                g.add(booster((RX, RY), 0.0, 1 - f1, stage(tt, T1A - 0.2, 0.3) * (1 - stage(tt, T1B, 0.25)), tt, a))
            else:
                u = tt - T_SEP
                c = np.array([RX - 0.25 * u, RY - 0.25 * u - 0.35 * u * u])
                op = 1 - smooth01((u - 1.4) / 1.2)
                if op > 1e-3:
                    g.add(booster(c, 0.35 * u, 0.0, 0.0, tt, op))
            g.add(rocket(up_c, h=1.5, w=0.5, fuel=1 - f2, flame=stage(tt, T2A - 0.2, 0.3) * (1 - stage(tt, T2B, 0.3)), t=tt, op=a, fuel_col=AMBER))
            kl = stage(tt, 0.6, 0.5) * (1 - stage(tt, 6.6, 0.4))
            g.add(fo(VGroup(L("stage 2", 19, WHITE, BOLD).move_to([RX + 1.0, up_c[1], 0]),
                            L("stage 1", 19, WHITE, BOLD).move_to([RX + 1.0, RY, 0])), kl))
            # speed readout
            g.add(fo(VGroup(L("speed gained", 20, WHITE), L(f"{v:.1f} km/s", 24, GREEN, BOLD)).arrange(RIGHT, buff=0.2).move_to([1.6, 2.1, 0]), stage(tt, 1.0, 0.4)))
            # comparison bars
            kb = stage(tt, 10.6, 0.6)
            if kb > 1e-3:
                X0, sc = -0.4, 0.3
                for i, (name, val, col) in enumerate((("one stage", SSTO, PINK), ("two stages", dv(30), GREEN))):
                    y = 0.75 - 1.15 * i
                    w = val * sc * stage(tt, 10.8 + 0.5 * i, 0.8)
                    g.add(fo(L(name, 20, col, BOLD).next_to([X0, y + 0.42, 0], RIGHT, buff=0), kb))
                    if w > 1e-3:
                        g.add(Rectangle(width=w, height=0.42, stroke_width=0).set_fill(col, 0.85).move_to([X0 + w / 2, y, 0]))
                    g.add(fo(L(f"{val:.1f} km/s", 20, WHITE, BOLD).next_to([X0 + val * sc, y, 0], RIGHT, buff=0.12), stage(tt, 11.4 + 0.5 * i, 0.4)))
                g.add(fo(L("same total fuel and structure", 17, WHITE).move_to([1.45, -1.55, 0]), stage(tt, 12.0, 0.5)))
            return g
        self.add(fast_redraw(scene))
