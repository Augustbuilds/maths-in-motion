import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template2 import *

# deterministic toy cascade: circular orbits, one forced crash at t = 5, then debris hits whatever it passes close to
NS, THR, NFRAG, SEED = 60, 0.035, 6, 7
EC = np.array([-0.75, -0.25]); SC = 1.22          # screen centre of Earth, screen units per Earth radius
ELEV = np.radians(18)                              # camera looks slightly down on the orbits


def _pos(r, inc, raan, u):
    return np.stack([r * (np.cos(raan) * np.cos(u) - np.sin(raan) * np.sin(u) * np.cos(inc)),
                     r * (np.sin(raan) * np.cos(u) + np.cos(raan) * np.sin(u) * np.cos(inc)),
                     r * np.sin(u) * np.sin(inc)], -1)


def _simulate():
    rng = np.random.default_rng(SEED)
    r = rng.uniform(1.75, 2.1, NS); inc = np.radians(rng.uniform(20, 80, NS)); raan = rng.uniform(0, 2 * np.pi, NS)
    w = 1.6 * (r / 1.9) ** -1.5 * 0.55
    u0 = rng.uniform(0, 2 * np.pi, NS)
    r[0] = r[1] = 1.9; inc[0] = inc[1] = np.radians(50); raan[0] = 0; raan[1] = np.pi; w[0] = w[1] = 1.6 * 0.55
    u0[0] = -w[0] * 5; u0[1] = np.pi - w[1] * 5
    alive = np.ones(NS, bool); death = np.full(NS, 99.0)
    deb = []; born = []; events = []
    for t in np.arange(0, 26, 1 / 60):
        P = _pos(r, inc, raan, u0 + w * t)
        if t >= 4.99 and alive[0] and alive[1] and np.linalg.norm(P[0] - P[1]) < 0.2:
            hit = [0, 1]
        else:
            hit = []
            if deb:
                D = np.array(deb); Pd = _pos(D[:, 0], D[:, 1], D[:, 2], D[:, 4] + D[:, 3] * t)
                for j in np.nonzero(alive)[0]:
                    if np.min(np.linalg.norm(Pd - P[j], axis=1)) < THR:
                        hit.append(j)
        for j in hit:
            if not alive[j]:
                continue
            alive[j] = False; death[j] = t; events.append((t, P[j].copy()))
            uc = u0[j] + w[j] * t
            for k in range(NFRAG):
                dr = rng.normal(0, 0.06); di = rng.normal(0, 0.06); dO = rng.normal(0, 0.06); dw = rng.normal(0, 0.08)
                ww = w[j] * (1 + dw); deb.append((r[j] + dr, inc[j] + di, raan[j] + dO, ww, uc - ww * t)); born.append(t)
    return (r, inc, raan, w, u0, death), np.array(deb), np.array(born), events


SAT, DEB, BORN, EVENTS = _simulate()


def proj(P):
    """3D (Earth radii) -> screen xy, depth (>0 = behind Earth's centre plane)."""
    x = P[..., 0]; y = P[..., 2] * np.cos(ELEV) + P[..., 1] * np.sin(ELEV)
    depth = P[..., 1] * np.cos(ELEV) - P[..., 2] * np.sin(ELEV)
    return np.stack([EC[0] + SC * x, EC[1] + SC * y], -1), depth, np.hypot(x, y)


def debris_count(t):
    return int(np.sum(BORN <= t))


class P193Kessler(WonderLoop2):
    SUBJECT = "Space"
    TOPIC = "Kessler Syndrome"
    HOOK = ("Kessler syndrome is the nightmare of a crowded orbit. Two satellites collide at around 10 km/s and shatter "
            "into a cloud of fragments. Every fragment is a bullet that can smash another satellite, making more "
            "fragments: a chain reaction that could make an orbit unusable for decades.")
    CAPS = [("thousands of satellites share low orbit", WHITE, 0.3, 4.9),
            ("one crash makes a cloud of debris", PINK, 5.0, 10.9),
            ("debris hits more satellites: a chain reaction", AMBER, 11.0, 99)]
    FACTS = [("2009: two satellites collided, making 2,000+ tracked pieces", WHITE),
             ("even a paint fleck at 7.8 km/s can chip a window", AMBER),
             ("in low orbit, thin air slowly drags debris back down", CYAN)]

    def build(self):
        t = self.t
        earth = VGroup(Circle(SC, stroke_color=CYAN, stroke_width=4).set_fill(CYAN, 0.2).move_to([*EC, 0]))
        for lat in (-50, -25, 0, 25, 50):
            yy = np.sin(np.radians(lat)) * np.cos(ELEV); rr = np.cos(np.radians(lat))
            earth.add(Ellipse(width=2 * SC * rr, height=2 * SC * rr * np.sin(ELEV), stroke_color=CYAN, stroke_width=1.2, stroke_opacity=0.35)
                      .move_to([EC[0], EC[1] + SC * yy, 0]))
        self.reveal(earth, 0.1)
        r, inc, raan, w, u0, death = SAT
        H = [float(debris_count(x)) for x in np.linspace(0, 26, 105)]

        def scene():
            tt = t.get_value(); g = VGroup(); a = stage(tt, 0.2, 0.6)
            back, front = VGroup(), VGroup()
            # satellites
            P = _pos(r, inc, raan, u0 + w * tt)
            S, dep, rad = proj(P)
            for j in range(NS):
                if tt >= death[j]:
                    continue
                hidden = dep[j] > 0 and rad[j] < 1.0
                if hidden:
                    continue
                dot = VGroup(Rectangle(width=0.09, height=0.07, stroke_width=0).set_fill(WHITE, a),
                             Rectangle(width=0.22, height=0.03, stroke_width=0).set_fill(CYAN, a)).move_to([*S[j], 0])
                (back if dep[j] > 0 else front).add(dot)
            # the doomed pair is marked before the crash
            kw = stage(tt, 2.8, 0.5) * (1 - stage(tt, 5.0, 0.15))
            if kw > 1e-3:
                for j in (0, 1):
                    front.add(Circle(0.2, stroke_color=AMBER, stroke_width=3).move_to([*S[j], 0]).set_stroke(opacity=kw))
            # debris
            if len(DEB):
                live = BORN <= tt
                D = DEB[live]
                if len(D):
                    Pd = _pos(D[:, 0], D[:, 1], D[:, 2], D[:, 4] + D[:, 3] * tt)
                    Sd, dd, rd = proj(Pd)
                    for k in range(len(D)):
                        if dd[k] > 0 and rd[k] < 1.0:
                            continue
                        (back if dd[k] > 0 else front).add(Dot([*Sd[k], 0], radius=0.042, color=PINK))
            # flashes at each collision
            for te, pe in EVENTS:
                f = (tt - te) / 0.7
                if 0 <= f <= 1:
                    s, de, rr = proj(pe)
                    front.add(Circle(0.08 + 0.45 * f, stroke_color=AMBER, stroke_width=4).move_to([*s, 0]).set_stroke(opacity=1 - f))
                    front.add(Dot([*s, 0], radius=0.12 * (1 - f) + 0.02, color=WHITE).set_opacity(1 - f))
            g.add(back)
            g.add(Circle(SC, stroke_width=0).set_fill(BLACK, 0.0).move_to([*EC, 0]))
            g.add(front)
            # readouts
            alive = int(np.sum(death > tt)); nd = debris_count(tt); nc = sum(1 for te, _ in EVENTS if te <= tt) - (1 if tt >= 5 else 0)
            x0 = 3.0
            g.add(fo(VGroup(L("satellites", 17, WHITE), L(f"{alive}", 28, WHITE, BOLD)).arrange(DOWN, buff=0.05).move_to([x0, 1.9, 0]), a))
            g.add(fo(VGroup(L("debris", 17, PINK), L(f"{nd}", 28, PINK, BOLD)).arrange(DOWN, buff=0.05).move_to([x0, 0.95, 0]), a))
            g.add(fo(VGroup(L("crashes", 17, AMBER), L(f"{max(nc, 0)}", 28, AMBER, BOLD)).arrange(DOWN, buff=0.05).move_to([x0, 0.0, 0]), a))
            # debris growth curve
            kg = stage(tt, 11.0, 0.6)
            if kg > 1e-3:
                gx0, gy0, gw, gh = 2.2, -2.6, 1.7, 1.6
                g.add(fo(VGroup(Line([gx0, gy0, 0], [gx0 + gw, gy0, 0], stroke_color=WHITE, stroke_width=2.5),
                                Line([gx0, gy0, 0], [gx0, gy0 + gh, 0], stroke_color=WHITE, stroke_width=2.5),
                                L("time", 14, WHITE).move_to([gx0 + gw - 0.25, gy0 - 0.2, 0]),
                                L("debris", 14, PINK).move_to([gx0 + 0.35, gy0 + gh + 0.15, 0])), kg))
                n = max(2, int(len(H) * min(tt, 26) / 26))
                pts = [[gx0 + i / (len(H) - 1) * gw, gy0 + H[i] / max(H) * (gh - 0.1), 0] for i in range(n)]
                g.add(VMobject(stroke_color=PINK, stroke_width=4, stroke_opacity=kg).set_points_as_corners(pts))
            return g
        self.add(fast_redraw(scene))
