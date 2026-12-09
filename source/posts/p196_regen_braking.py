import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template2 import *

# stop-start city driving: 3 identical cycles (speed in km/h)
KNOTS = [(0, 0), (0.5, 0), (3.5, 80), (5.0, 80), (8.4, 0), (9.4, 0), (12.0, 80), (13.2, 80), (16.4, 0), (17.4, 0),
         (20.0, 80), (21.0, 80), (24.2, 0), (26.0, 0)]
KT, KV = np.array(KNOTS).T
TT = np.linspace(0, 26, 2601)


def vel(t):
    return float(np.interp(t, KT, KV))


V = np.interp(TT, KT, KV) / 3.6               # m/s
A = np.gradient(V, TT)
DRAG = 0.021                                  # tuned so braking is about a third of the energy in stop-start driving
P_KIN = V * A                                  # per unit mass
P_RES = DRAG * V ** 3 + 0.2 * V
P_TOP = np.where(P_KIN > 0, P_KIN, 0) + P_RES                     # friction brakes: braking energy lost
P_BOT = P_KIN + P_RES; P_BOT = np.where(P_KIN < 0, P_RES + 0.65 * P_KIN, np.where(P_KIN > 0, P_KIN + P_RES, P_RES))
E_TOP = np.concatenate([[0], np.cumsum((P_TOP[1:] + P_TOP[:-1]) / 2 * np.diff(TT))])
E_BOT = np.concatenate([[0], np.cumsum((P_BOT[1:] + P_BOT[:-1]) / 2 * np.diff(TT))])
EMAX = E_TOP[-1]
DIST = np.concatenate([[0], np.cumsum((V[1:] + V[:-1]) / 2 * np.diff(TT))]) / 9.0     # screen units


def at(arr, t):
    return float(np.interp(t, TT, arr))


LANES = [(1.2, "ordinary\nbrakes", PINK, E_TOP, False), (-1.45, "regen\nbrakes", CYAN, E_BOT, True)]
CX = -1.0


def car(y, ang, op=1.0):
    g = VGroup()
    g.add(Polygon([CX - 1.2, y - 0.12, 0], [CX + 1.2, y - 0.12, 0], [CX + 1.22, y + 0.2, 0], [CX + 0.85, y + 0.24, 0],
                  [CX + 0.45, y + 0.58, 0], [CX - 0.55, y + 0.58, 0], [CX - 0.95, y + 0.24, 0], [CX - 1.2, y + 0.22, 0],
                  stroke_color=WHITE, stroke_width=3).set_fill(BLACK, 1))
    g.add(Polygon([CX - 0.45, y + 0.27, 0], [CX - 0.38, y + 0.5, 0], [CX - 0.05, y + 0.5, 0], [CX - 0.05, y + 0.27, 0],
                  stroke_width=0).set_fill(CYAN, 0.35))
    g.add(Polygon([CX + 0.05, y + 0.27, 0], [CX + 0.05, y + 0.5, 0], [CX + 0.38, y + 0.5, 0], [CX + 0.62, y + 0.27, 0],
                  stroke_width=0).set_fill(CYAN, 0.35))
    for wx in (CX - 0.75, CX + 0.75):
        g.add(Circle(0.27, stroke_color=WHITE, stroke_width=3).set_fill(BLACK, 1).move_to([wx, y - 0.15, 0]))
        for k in range(3):
            a = ang + k * 2 * np.pi / 3
            g.add(Line([wx, y - 0.15, 0], [wx + 0.22 * np.cos(a), y - 0.15 + 0.22 * np.sin(a), 0], stroke_color=WHITE, stroke_width=2))
    # battery under the floor + motor at the rear wheel
    g.add(Rectangle(width=0.8, height=0.14, stroke_width=0).set_fill(GREEN, 0.85).move_to([CX + 0.0, y - 0.02, 0]))
    g.add(Circle(0.1, stroke_color=AMBER, stroke_width=2.5).set_fill(AMBER, 0.5).move_to([CX - 0.75, y - 0.15, 0]))
    return g.set_opacity(op) if op < 1 else g


class P196RegenBraking(WonderLoop2):
    SUBJECT = "Physics"
    TOPIC = "Regenerative Braking"
    HOOK = ("Every time a normal car brakes, its brakes turn all that motion into heat, and it's gone. An electric car "
            "can do better: it runs its motor backwards as a generator. The wheels spin the motor, the motor makes "
            "electricity, and that drag slows the car while topping up the battery.")
    CAPS = [("accelerating: the battery spins the motor", WHITE, 0.3, 4.9),
            ("ordinary brakes turn that speed into wasted heat", PINK, 5.0, 9.3),
            ("regen: the motor turns speed back into charge", CYAN, 9.4, 99)]
    FACTS = [("the motor and the generator are the same machine", WHITE),
             ("regen helps most in stop-start city traffic", CYAN),
             ("many EVs can slow to a stop on one pedal", AMBER)]

    def build(self):
        t = self.t
        rd = VGroup()
        for y, *_ in LANES:
            rd.add(Line([-3.9, y - 0.45, 0], [0.75, y - 0.45, 0], stroke_color=WHITE, stroke_width=3, stroke_opacity=0.6))
        self.reveal(rd, 0.1)
        for y, name, col, *_ in LANES:
            self.reveal(VGroup(L(name, 17, col, BOLD).move_to([-3.4, y + 0.85, 0])), 0.2)

        def scene():
            tt = t.get_value(); g = VGroup(); a = stage(tt, 0.1, 0.5)
            v = vel(tt); s = at(DIST, tt)
            acc = at(A, tt); braking = acc < -0.05 and v > 1
            for y, name, col, E, regen in LANES:
                # road dashes moving past
                for k in range(-1, 6):
                    x = 0.75 - ((k * 0.95 + s) % 4.75)
                    if -3.9 < x - 0.25 and x < 0.75:
                        g.add(Line([max(x - 0.5, -3.9), y - 0.62, 0], [min(x, 0.75), y - 0.62, 0], stroke_color=WHITE, stroke_width=2.5, stroke_opacity=0.35 * a))
                # speed streaks behind the car
                if v > 5:
                    for k in range(3):
                        yy = y + 0.05 + 0.18 * k
                        g.add(Line([CX - 1.35 - 0.6 * v / 80, yy, 0], [CX - 1.35, yy, 0], stroke_color=WHITE, stroke_width=2, stroke_opacity=0.35 * v / 80))
                g.add(fo(car(y, -s / 0.27), a))
                # energy flow between battery and motor
                kin = acc > 0.05
                flow = 1 if kin else (-1 if (braking and regen) else 0)
                if flow:
                    for j in range(4):
                        f = (j / 4 + 1.6 * tt * flow) % 1.0
                        p = np.array([CX - 0.1, y - 0.02]) + (np.array([CX - 0.65, y - 0.15]) - np.array([CX - 0.1, y - 0.02])) * f
                        g.add(Dot([*p, 0], radius=0.06, color=GREEN if flow > 0 else CYAN))
                # friction brakes: glowing discs + heat
                if braking and not regen:
                    h = min(1, v / 50)
                    for wx in (CX - 0.75, CX + 0.75):
                        g.add(Circle(0.36, stroke_width=0).set_fill(PINK, 0.35 * h).move_to([wx, y - 0.15, 0]))
                        for k in range(2):
                            ph = (tt * 1.4 + k * 0.5) % 1.0
                            pts = [[wx - 0.12 + 0.24 * k + 0.06 * np.sin(8 * u + 6 * tt), y + 0.1 + 0.55 * ph + 0.35 * u, 0] for u in np.linspace(0, 1, 8)]
                            g.add(VMobject(stroke_color=AMBER, stroke_width=3, stroke_opacity=h * (1 - ph)).set_points_smoothly(pts))
                    g.add(L("heat", 18, AMBER, BOLD).move_to([CX, y + 0.95, 0]).set_opacity(h))
                if braking and regen:
                    g.add(L("charging", 18, CYAN, BOLD).move_to([CX, y + 0.95, 0]).set_opacity(min(1, v / 50)))
                # energy-used bar
                e = at(E, tt) / EMAX
                bx = 1.15
                g.add(fo(L("energy used", 16, WHITE).move_to([bx, y + 0.5, 0], aligned_edge=LEFT), a))
                g.add(fo(Rectangle(width=2.6, height=0.36, stroke_color=WHITE, stroke_width=2).move_to([bx + 1.3, y, 0]), a))
                if e > 1e-3:
                    g.add(Rectangle(width=2.6 * e, height=0.28, stroke_width=0).set_fill(col, 0.85).move_to([bx + 1.3 * e, y, 0]))
            g.add(fo(VGroup(L("speed", 16, WHITE), L(f"{v:.0f} km/h", 22, WHITE, BOLD)).arrange(RIGHT, buff=0.15).move_to([2.45, 2.15, 0]), a))
            ks = stage(tt, 24.4, 0.6)
            sav = 1 - E_BOT[-1] / E_TOP[-1]
            g.add(fo(VGroup(L("same trip:", 18, WHITE), L(f"{sav * 100:.0f}% less energy", 22, GREEN, BOLD)).arrange(RIGHT, buff=0.15).move_to([0, -2.75, 0]), ks))
            return g
        self.add(fast_redraw(scene))
