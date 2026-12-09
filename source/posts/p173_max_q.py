import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template2 import *
from space import rocket

ACC, HS, RHO0 = 6.0, 8500.0, 1.225
TF = 150.0                                  # seconds of flight shown
V0, V1 = 0.6, 13.0                          # video time span for the flight
AX, AY0, AY1, HMAX = -2.35, -2.5, 1.85, 90000.0
GX0, GX1, GY0, GY1 = -1.35, 3.4, -2.45, 1.4
TQ = np.sqrt(2 * HS / ACC)                  # time of max-Q


def flight(tv):
    return np.clip((tv - V0) / (V1 - V0), 0, 1) * TF


def state(ts):
    v = ACC * ts; h = 0.5 * ACC * ts ** 2; rho = RHO0 * np.exp(-h / HS)
    return v, h, rho, 0.5 * rho * v ** 2


QMAX = state(TQ)[3]
VMAX = state(TF)[0]


def gpt(ts, val):
    return np.array([GX0 + ts / TF * (GX1 - GX0 - 0.2), GY0 + 0.05 + val * (GY1 - GY0 - 0.2)])


def ay(h):
    return AY0 + min(h / HMAX, 1) * (AY1 - AY0)


class P173MaxQ(WonderLoop2):
    SUBJECT = "Physics"
    TOPIC = "Max-Q"
    HOOK = ("Max-Q is the moment a rocket is hit hardest by the air. Aerodynamic pressure grows with the square of speed "
            "but falls as the air thins with height. So about a minute after launch, around 10 km up, the two combine into "
            "a peak, and many rockets throttle down to get through it.")
    CAPS = [("climbing: the rocket gets faster, the air gets thinner", WHITE, 0.3, 5.0),
            ("air pressure on it = ½ × air density × speed²", AMBER, 5.1, 10.0),
            ("the peak: Max-Q, about a minute after launch", GREEN, 10.1, 99)]
    FACTS = [("many rockets throttle down through Max-Q", WHITE),
             ("air at 10 km is only about a third as dense as at sea level", CYAN),
             ("after Max-Q the air thins so fast the load drops away", AMBER)]

    def build(self):
        t = self.t
        # atmosphere column
        bands = VGroup()
        for i in range(40):
            h0 = HMAX * i / 40
            bands.add(Rectangle(width=0.9, height=(AY1 - AY0) / 40 + 0.005, stroke_width=0)
                      .set_fill(CYAN, 0.55 * np.exp(-h0 / HS)).move_to([AX, ay(h0) + (AY1 - AY0) / 80, 0]))
        self.reveal(bands, 0.1)
        self.reveal(VGroup(*[VGroup(Line([AX - 0.5, ay(km * 1000), 0], [AX - 0.62, ay(km * 1000), 0], stroke_color=WHITE, stroke_width=2),
                                    L(f"{km} km", 15, WHITE).next_to([AX - 0.64, ay(km * 1000), 0], LEFT, buff=0.05)) for km in (0, 30, 60)]), 0.3)
        self.reveal(VGroup(Arrow([GX0, GY0, 0], [GX1, GY0, 0], buff=0, stroke_width=3, color=WHITE, max_tip_length_to_length_ratio=0.03),
                           Arrow([GX0, GY0, 0], [GX0, GY1 + 0.1, 0], buff=0, stroke_width=3, color=WHITE, max_tip_length_to_length_ratio=0.06),
                           L("time after launch", 16, WHITE).move_to([GX1 - 1.0, GY0 - 0.25, 0])), 0.3)

        def scene():
            tt = t.get_value(); g = VGroup()
            ts = flight(tt); v, h, rho, q = state(ts)
            # rocket climbing the column
            shake = 0.03 * (q / QMAX) * np.sin(43 * tt)
            g.add(rocket((AX + shake, ay(h) + 0.35), h=0.75, w=0.2, fuel=1 - ts / TF * 0.8, flame=stage(tt, 0.4, 0.3), t=tt, op=stage(tt, 0.1, 0.4), fuel_col=AMBER))
            # curves up to now
            tsx = np.linspace(0, max(ts, 0.5), 140)
            vv, hh, rr, qq = state(tsx)
            for arr, col, st in ((vv / VMAX, GREEN, 0.6), (rr / RHO0, CYAN, 0.6), (qq / QMAX, AMBER, 5.3)):
                k = stage(tt, st, 0.5)
                if k > 1e-3:
                    pts = np.array([gpt(a_, b_) for a_, b_ in zip(tsx, arr)])
                    g.add(VMobject(stroke_color=col, stroke_width=5 if col == AMBER else 3.5).set_points_as_corners(np.c_[pts, np.zeros(len(pts))]).set_stroke(opacity=k))
                    g.add(Dot([*pts[-1], 0], radius=0.07, color=col).set_opacity(k))
            kl = stage(tt, 1.2, 0.5)
            g.add(fo(VGroup(L("speed", 18, GREEN, BOLD), L("air density", 18, CYAN, BOLD), L("air pressure on rocket", 18, AMBER, BOLD))
                     .arrange(RIGHT, buff=0.35).move_to([1.0, 2.35, 0]), kl))
            # max-Q marker
            km = stage(tt, V0 + TQ / TF * (V1 - V0) + 0.3, 0.6) * stage(tt, 10.1, 0.5)
            if km > 1e-3:
                p = gpt(TQ, 1.0)
                g.add(DashedLine([p[0], GY0, 0], [*p, 0], dash_length=0.07, stroke_color=AMBER, stroke_width=2.5, stroke_opacity=km))
                lab = L("Max-Q", 22, AMBER, BOLD).next_to([*p, 0], UP, buff=0.12)
                g.add(fo(lab, km))
                g.add(fo(L("~1 min, ~10 km up", 16, WHITE).next_to(lab, RIGHT, buff=0.2), km))
            # live readouts
            kr = stage(tt, 0.8, 0.5)
            g.add(fo(VGroup(L(f"{h / 1000:.0f} km", 19, WHITE, BOLD), L(f"{v * 3.6:,.0f} km/h", 19, GREEN, BOLD))
                     .arrange(DOWN, buff=0.06).move_to([AX, 2.2, 0]), kr))
            return g
        self.add(fast_redraw(scene))
