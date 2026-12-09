"""shared drawings for the space / tech series (posts 164+): a generic rocket, exhaust flame, star streaks."""
from template2 import *


def rot2(v, a):
    c, s = np.cos(a), np.sin(a)
    return np.array([c * v[0] - s * v[1], s * v[0] + c * v[1]])


def rocket(c, h=2.6, w=0.5, ang=0.0, fuel=1.0, flame=0.0, t=0.0, op=1.0, fuel_col=CYAN, body_col=WHITE, gimbal=0.0):
    """generic rocket centred at c, pointing up (ang = tilt from vertical, radians, +ve = leans left).
    fuel 0..1 shows the tank level, flame 0..1 the exhaust plume (gimbal tilts the engine/plume)."""
    c = np.array(c, float)
    P = lambda x, y: [*(c + rot2(np.array([x, y]), ang)), 0]
    g = VGroup()
    body_top, body_bot = h / 2 - 0.45 * w * 2, -h / 2
    g.add(Polygon(P(-w / 2, body_bot), P(w / 2, body_bot), P(w / 2, body_top), P(0, h / 2), P(-w / 2, body_top),
                  stroke_color=body_col, stroke_width=3).set_fill(BLACK, 1))
    # tank window with fuel level
    t0, t1 = body_bot + 0.25 * h / 2.6, body_top - 0.12
    lvl = t0 + (t1 - t0) * np.clip(fuel, 0, 1)
    g.add(Polygon(P(-w / 2 + 0.07, t0), P(w / 2 - 0.07, t0), P(w / 2 - 0.07, t1), P(-w / 2 + 0.07, t1),
                  stroke_color=body_col, stroke_width=1.5, stroke_opacity=0.5).set_fill(BLACK, 0))
    if fuel > 0.005:
        g.add(Polygon(P(-w / 2 + 0.07, t0), P(w / 2 - 0.07, t0), P(w / 2 - 0.07, lvl), P(-w / 2 + 0.07, lvl),
                      stroke_width=0).set_fill(fuel_col, 0.85))
    # fins
    for s in (-1, 1):
        g.add(Polygon(P(s * w / 2, body_bot + 0.55 * w), P(s * (w / 2 + 0.28 * w * 2), body_bot - 0.05), P(s * w / 2, body_bot),
                      stroke_width=0).set_fill(body_col, 0.9))
    # engine bell (gimbals)
    ea = ang + gimbal
    E = c + rot2(np.array([0, body_bot]), ang)
    Q = lambda x, y: [*(E + rot2(np.array([x, y]), ea)), 0]
    g.add(Polygon(Q(-0.1, 0), Q(0.1, 0), Q(0.18, -0.22), Q(-0.18, -0.22), stroke_width=0).set_fill(body_col, 0.8))
    if flame > 1e-3:
        for k, (col, wd, ln) in enumerate(((AMBER, 0.34, 1.15), (WHITE, 0.16, 0.6))):
            fl = ln * flame * (1 + 0.12 * np.sin(31 * t + k * 2) + 0.06 * np.sin(53 * t))
            g.add(Polygon(Q(-wd / 2, -0.22), Q(wd / 2, -0.22), Q(0, -0.22 - fl), stroke_width=0).set_fill(col, 0.9 if k else 0.85))
    return fo(g, op)


def streaks(dist, speed, n=26, box=(-4.0, 4.0, -3.0, 2.7), seed=1, op=0.6, length_k=0.08):
    """background star streaks; dist = distance travelled so far (scene units), speed sets streak length."""
    rng = np.random.default_rng(seed)
    xs = rng.uniform(box[0], box[1], n); ys0 = rng.uniform(0, 1, n)
    g = VGroup()
    H = box[3] - box[2]
    for x, y0 in zip(xs, ys0):
        y = box[3] - ((y0 * H + dist) % H)
        L_ = min(0.05 + length_k * speed, 0.9)
        g.add(Line([x, y, 0], [x, y + L_, 0], stroke_color=WHITE, stroke_width=2, stroke_opacity=op))
    return g
