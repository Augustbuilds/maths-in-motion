import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template2 import *
from space import rocket

R, G0 = 10.0, 0.5
MU = G0 * R * R
A, TB, KICK, TK = 0.8, 4.25, np.radians(10), 0.5
EC = np.array([0.0, -0.45])


def simulate(vertical=False, dt=0.002, tmax=200.0):
    p = np.array([0.0, R]); v = np.zeros(2); t = 0.0; out = []; phase = 0; tcirc = None
    while t < tmax:
        r = np.linalg.norm(p); acc = -MU * p / r ** 3
        if t < TB:
            sp = np.linalg.norm(v)
            d = p / r if (t < TK or vertical or sp < 1e-6) else v / sp
            acc = acc + A * d
        elif not vertical and phase == 0 and np.dot(p, v) < 0:     # reached the top of the arc: circularise
            phase = 1; tcirc = t
            vc = np.sqrt(MU / r); tang = np.array([p[1], -p[0]]) / r
            v = tang * vc
        v = v + acc * dt; p = p + v * dt
        if not vertical and TK <= t < TK + dt:
            c, s = np.cos(-KICK), np.sin(-KICK); v = np.array([c * v[0] - s * v[1], s * v[0] + c * v[1]])
        t += dt; out.append((t, *p, *v))
        if np.linalg.norm(p) < R - 1e-3:
            break
    return np.array(out), tcirc


TRAJ, TCIRC = simulate()
UPS, _ = simulate(vertical=True)
RORB = np.linalg.norm(TRAJ[-1, 1:3])
S = 2.45 / RORB


def scr(p):
    return EC + np.array(p) * S


# video time -> sim time
def sim_time(tv):
    if tv < 4.8:
        return None
    if tv < 9.6:
        return (tv - 4.8) / 4.8 * (TCIRC + 0.3)
    return TCIRC + 0.3 + (tv - 9.6) * 6.0


def up_time(tv):
    return np.clip((tv - 0.5) / 4.0, 0, 1) * UPS[-1, 0]


def sample(arr, ts):
    i = int(np.clip(np.searchsorted(arr[:, 0], ts), 0, len(arr) - 1))
    return arr[i]


class P174GravityTurn(WonderLoop2):
    SUBJECT = "Physics"
    TOPIC = "Gravity Turn"
    HOOK = ("The gravity turn: a rocket going to orbit doesn't fly straight up, or it would just fall back down. Right "
            "after launch it tips over very slightly, and gravity does the rest, bending its path until it is flying "
            "sideways, fast enough to keep falling around the Earth: an orbit.")
    CAPS = [("straight up? the rocket just falls back down", PINK, 0.3, 4.7),
            ("a tiny tip at launch, and gravity bends the path", CYAN, 4.8, 9.6),
            ("now it's sideways, fast enough to fall around Earth", GREEN, 9.7, 99)]
    FACTS = [("orbit isn't about height: it's about sideways speed", WHITE),
             ("low Earth orbit needs about 28,000 km/h sideways", AMBER),
             ("tipping gently keeps the air from pushing it sideways", CYAN)]

    def build(self):
        t = self.t
        self.reveal(VGroup(Circle(R * S + 0.12, stroke_width=0).set_fill(CYAN, 0.08).move_to([*EC, 0]),
                           Circle(R * S, stroke_color=CYAN, stroke_width=4).set_fill(CYAN, 0.25).move_to([*EC, 0]),
                           L("Earth", 22, CYAN, BOLD).move_to([*EC, 0])), 0.1)

        def scene():
            tt = t.get_value(); g = VGroup()
            # straight-up attempt
            ku = 1 - stage(tt, 4.6, 0.5) * (1 - 0.35 * stage(tt, 9.7, 0.6))
            ut = up_time(tt)
            row = sample(UPS, ut)
            pts = UPS[UPS[:, 0] <= ut][::25, 1:3]
            if len(pts) > 1:
                g.add(DashedVMobject(VMobject().set_points_as_corners([[*scr(p), 0] for p in pts]), num_dashes=12)
                      .set_stroke(PINK, 3, opacity=0.85 * ku))
            if tt < 4.8:
                p = scr(row[1:3]); v = row[3:5]
                ang = -np.arctan2(v[0], v[1]) if np.linalg.norm(v) > 0.05 else 0.0
                g.add(rocket(p + 0.0, h=0.42, w=0.13, ang=ang, flame=1.0 if ut < TB else 0.0, t=tt, op=stage(tt, 0.2, 0.4), fuel_col=PINK))
            # gravity turn
            st = sim_time(tt)
            if st is not None:
                trail = TRAJ[TRAJ[:, 0] <= st]
                if st > TCIRC + 0.3:
                    trail = trail[trail[:, 0] >= st - 40]
                pts = trail[::20, 1:3]
                if len(pts) > 1:
                    g.add(VMobject(stroke_color=GREEN, stroke_width=4).set_points_as_corners([[*scr(p), 0] for p in pts]))
                row = sample(TRAJ, st)
                p = scr(row[1:3]); v = row[3:5]
                ang = -np.arctan2(v[0], v[1]) if np.linalg.norm(v) > 0.05 else 0.0
                burning = st < TB or abs(st - TCIRC) < 0.25
                g.add(rocket(p, h=0.42, w=0.13, ang=ang, flame=1.0 if burning else 0.0, t=tt, op=stage(tt, 4.8, 0.3), fuel_col=GREEN))
                kv = stage(tt, 10.0, 0.5)
                if kv > 1e-3:
                    vd = v / np.linalg.norm(v)
                    g.add(Arrow([*p, 0], [*(p + vd * 0.85), 0], buff=0.18, stroke_width=6, color=AMBER, max_tip_length_to_length_ratio=0.3).set_opacity(kv))
                    gd = (EC - p) / np.linalg.norm(EC - p)
                    g.add(Arrow([*p, 0], [*(p + gd * 0.7), 0], buff=0.18, stroke_width=6, color=PINK, max_tip_length_to_length_ratio=0.3).set_opacity(kv))
                kc = stage(tt, 9.0, 0.4) * (1 - stage(tt, 10.4, 0.4))
                if kc > 1e-3:
                    pc = scr(sample(TRAJ, TCIRC)[1:3])
                    g.add(fo(L("speed up sideways", 18, WHITE, BOLD).next_to([*pc, 0], DOWN, buff=0.3), kc))
            kl = stage(tt, 10.2, 0.5)
            g.add(fo(VGroup(VGroup(Line(ORIGIN, RIGHT * 0.4, stroke_color=AMBER, stroke_width=5), L("sideways speed", 17, AMBER, BOLD)).arrange(RIGHT, buff=0.12),
                            VGroup(Line(ORIGIN, RIGHT * 0.4, stroke_color=PINK, stroke_width=5), L("gravity", 17, PINK, BOLD)).arrange(RIGHT, buff=0.12))
                     .arrange(DOWN, aligned_edge=LEFT, buff=0.15).move_to([2.75, -2.55, 0]), kl))
            return g
        self.add(fast_redraw(scene))
