import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template2 import *
from space import rocket, streaks

VE = 3.5                                   # exhaust speed, km/s
R_MAX = 20.0                               # final mass ratio (95% propellant)
T_B0, T_B1 = 4.8, 12.0                     # burn
RX = -2.85                                 # rocket x
GX0, GX1, GY0, GY1 = -1.35, 3.45, -2.45, 1.2
XS = (GX1 - GX0 - 0.25) / (R_MAX - 1)      # graph units per unit of mass ratio
YS = (GY1 - GY0 - 0.25) / (VE * np.log(R_MAX))


def ratio(t):
    """m0 / m during the burn: propellant drains at a steady rate."""
    f = np.clip((t - T_B0) / (T_B1 - T_B0), 0, 1)
    m = 1 - f * (1 - 1 / R_MAX)
    return 1 / m


def gpt(R):
    return np.array([GX0 + (R - 1) * XS, GY0 + VE * np.log(R) * YS])


_ts = np.linspace(0, 30, 3001)
_v = VE * np.log(np.array([ratio(x) for x in _ts]))
_d = np.cumsum(0.25 + 0.55 * _v) * (_ts[1] - _ts[0])


class P164RocketEquation(WonderLoop2):
    SUBJECT = "Physics"
    TOPIC = "Tsiolkovsky Rocket Equation"
    HOOK = ("The Tsiolkovsky rocket equation: a rocket's speed gain depends on how fast its exhaust leaves and on the log "
            "of how much heavier it is full than empty. That log is brutal: each extra unit of speed multiplies the fuel "
            "you need, which is why orbital rockets are mostly propellant.")
    CAPS = [("a rocket is mostly fuel: up to 95% of its mass", WHITE, 0.3, 4.7),
            ("burning it away gains speed: Δv = vₑ · ln(m₀/m)", CYAN, 4.8, 12.2),
            ("each extra vₑ of speed needs ~2.7× the mass", GREEN, 12.3, 99)]
    FACTS = [("Konstantin Tsiolkovsky wrote it down in 1903", WHITE),
             ("reaching orbit needs about 9.4 km/s of Δv, losses included", AMBER),
             ("that's why rockets drop empty tanks: staging", CYAN)]

    def build(self):
        t = self.t
        self.reveal(VGroup(Arrow([GX0, GY0, 0], [GX1, GY0, 0], buff=0, stroke_width=3, color=WHITE, max_tip_length_to_length_ratio=0.03),
                           Arrow([GX0, GY0, 0], [GX0, GY1 + 0.1, 0], buff=0, stroke_width=3, color=WHITE, max_tip_length_to_length_ratio=0.06),
                           L("mass ratio  full ÷ empty", 17, WHITE).move_to([GX0 + 2.6, GY0 - 0.28, 0]),
                           L("speed gained", 17, GREEN).rotate(PI / 2).move_to([GX0 - 0.28, GY0 + 1.9, 0])), 0.3)
        self.reveal(M(r"\Delta v = v_e \ln\frac{m_0}{m_f}", 38, WHITE).move_to([1.05, 2.25, 0]), 0.8)

        def scene():
            tt = t.get_value(); g = VGroup(); a = stage(tt, 0.1, 0.5)
            R = ratio(tt); v = VE * np.log(R)
            fuel = (1 / R - 1 / R_MAX) / (1 - 1 / R_MAX)
            burning = T_B0 <= tt <= T_B1 + 0.05
            g.add(streaks(float(np.interp(tt, _ts, _d)), 0.4 + 0.5 * v, n=14, box=(-3.95, -1.75, -2.9, 2.7), op=0.35 * a))
            g.add(rocket((RX, 0.2), h=3.0, w=0.62, fuel=fuel, flame=stage(tt, T_B0 - 0.3, 0.4) * (1 - stage(tt, T_B1, 0.3)), t=tt, op=a,
                         fuel_col=AMBER))
            # mass bar labels
            kb = stage(tt, 0.8, 0.5)
            g.add(fo(L(f"fuel {fuel * 95:.0f}%", 19, AMBER, BOLD).move_to([RX, 2.05, 0]), kb))
            # curve drawn as the burn proceeds
            Rs = np.linspace(1, max(R, 1.0001), 120)
            pts = np.array([gpt(r) for r in Rs])
            if len(pts) > 1 and tt > T_B0:
                g.add(VMobject(stroke_color=GREEN, stroke_width=5).set_points_as_corners(np.c_[pts, 0 * pts[:, 0]]))
            g.add(Dot([*gpt(R), 0], radius=0.09, color=GREEN).set_opacity(stage(tt, T_B0, 0.3)))
            # readout
            kr = stage(tt, T_B0, 0.4)
            g.add(fo(VGroup(L("Δv", 22, GREEN, BOLD), L(f"{v:.1f} km/s", 22, GREEN, BOLD), L("· mass ratio", 19, WHITE), L(f"{R:.1f}", 22, WHITE, BOLD))
                     .arrange(RIGHT, buff=0.15).move_to([1.05, 1.6, 0]), kr))
            # the brutal log: marks at e, e², e³
            for k in (1, 2, 3):
                Rk = np.e ** k
                if Rk > R_MAX + 0.2:
                    Rk = R_MAX
                f = stage(tt, 12.6 + 0.8 * (k - 1), 0.5)
                if f > 1e-3:
                    p = gpt(Rk)
                    g.add(DashedLine([p[0], GY0, 0], [*p, 0], dash_length=0.06, stroke_color=AMBER, stroke_width=2, stroke_opacity=0.8 * f))
                    g.add(DashedLine([GX0, p[1], 0], [*p, 0], dash_length=0.06, stroke_color=AMBER, stroke_width=2, stroke_opacity=0.8 * f))
                    g.add(Dot([*p, 0], radius=0.08, color=AMBER).set_opacity(f))
                    g.add(fo(L(f"{k}× vₑ", 18, AMBER, BOLD).move_to([GX0 + 0.42, p[1] + 0.18, 0]), f))
                    g.add(fo(L(f"×{Rk:.1f}" if k < 3 else "×20", 17, AMBER).move_to([p[0], GY0 + 0.2, 0]).shift(RIGHT * 0.32), f))
            return g
        self.add(fast_redraw(scene))
