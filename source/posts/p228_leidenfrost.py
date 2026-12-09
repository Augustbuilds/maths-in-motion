import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template2 import *

PY = -0.7; PX0, PX1 = -3.6, 0.7          # pan surface
GX0, GX1, GY0, GY1 = 1.3, 3.65, -2.45, 1.2
TA, TB = 100, 300


def life(T):
    """schematic droplet lifetime (s) vs pan temperature (°C) for water: fast boiling near 150, long life above ~200."""
    T = np.asarray(T, float)
    boil = 40 * np.exp(-(T - 100) / 14) + 1
    leid = 85 * smooth01((T - 175) / 30) * np.exp(-np.maximum(T - 205, 0) / 160)
    return boil + leid


def pan_temp(t):
    return 130 + 100 * smooth01((t - 5.2) / 1.6)


rng = np.random.default_rng(28)
BUB = rng.uniform(-0.4, 0.4, 14); BPH = rng.uniform(0, 1, 14)


class P228Leidenfrost(WonderLoop2):
    SUBJECT = "Physics"
    TOPIC = "Leidenfrost Effect"
    HOOK = ("Flick water onto a warm pan and it fizzles away in a second. Flick it onto a much hotter pan and the drops "
            "skate around for a minute or more. Above about 200°C, the bottom of the drop instantly turns to steam, and "
            "that cushion of vapour lifts the drop off the metal and insulates it.")
    CAPS = [("on a warm pan, a drop of water boils away fast", WHITE, 0.3, 5.0),
            ("much hotter, and the drop floats and skates around", AMBER, 5.1, 11.0),
            ("it rides on a cushion of its own steam", CYAN, 11.1, 99)]
    FACTS = [("it's how chefs test if a pan is hot enough", WHITE),
             ("the steam layer is thinner than a hair", CYAN),
             ("it's why a wet finger can briefly touch molten lead", AMBER)]

    def build(self):
        t = self.t
        def make_ax():
          ax = VGroup(Line([GX0, GY0, 0], [GX1, GY0, 0], stroke_color=WHITE, stroke_width=2), Line([GX0, GY0, 0], [GX0, GY1, 0], stroke_color=WHITE, stroke_width=2),
                    L("how long the drop lasts", 13, WHITE).move_to([GX0 + 0.95, GY1 + 0.2, 0]), L("pan temperature", 13, WHITE).move_to([(GX0 + GX1) / 2, GY0 - 0.42, 0]))
          for T in (100, 200, 300):
            x = GX0 + (T - TA) / (TB - TA) * (GX1 - GX0)
            ax.add(L(f"{T}°", 12, WHITE).move_to([x, GY0 - 0.18, 0]))
          return ax
        Ts = np.linspace(TA, TB, 120); lv = life(Ts)
        curve = [[GX0 + (T - TA) / (TB - TA) * (GX1 - GX0), GY0 + (GY1 - GY0 - 0.15) * v / lv.max(), 0] for T, v in zip(Ts, lv)]
        self.reveal(VGroup(Rectangle(width=PX1 - PX0, height=0.35, stroke_width=0).set_fill(WHITE, 0.25).move_to([(PX0 + PX1) / 2, PY - 0.175, 0]),
                           Line([PX0, PY, 0], [PX1, PY, 0], stroke_color=WHITE, stroke_width=3)), 0.1)

        def scene():
            tt = t.get_value(); g = VGroup()
            T = pan_temp(tt)
            hot = interpolate_color(ManimColor(AMBER), ManimColor(PINK), smooth01((T - 130) / 100))
            g.add(Rectangle(width=PX1 - PX0, height=0.12, stroke_width=0).set_fill(hot, 0.9).move_to([(PX0 + PX1) / 2, PY - 0.41, 0]))
            g.add(VGroup(L("pan", 15, WHITE), L(f"{T:.0f}°C", 24, hot, BOLD)).arrange(RIGHT, buff=0.15).move_to([-1.45, PY - 0.95, 0]))
            cx = (PX0 + PX1) / 2
            if tt < 5.6:
                # warm pan: drop spreads and boils off in ~2 s, repeating
                ph = (tt - 0.4) % 2.6
                if tt >= 0.4:
                    if ph < 0.35:
                        y = 2.0 - (2.0 - PY - 0.15) * (ph / 0.35)
                        g.add(Circle(0.2, stroke_width=0).set_fill(CYAN, 0.9).move_to([cx, y, 0]))
                    else:
                        f = 1 - (ph - 0.35) / 2.1
                        if f > 0:
                            w, h = 1.1 * f ** 0.5, 0.22 * f
                            g.add(Ellipse(width=w, height=max(h, 0.02), stroke_width=0).set_fill(CYAN, 0.85).move_to([cx, PY + h / 2, 0]))
                            for b, p in zip(BUB, BPH):
                                u = (tt * 1.6 + p) % 1
                                g.add(Circle(0.03 + 0.03 * u, stroke_color=WHITE, stroke_width=1.5).move_to([cx + b * w, PY + 0.1 + 0.8 * u, 0]).set_stroke(opacity=(1 - u) * f))
                g.add(fo(L("gone in about a second", 16, WHITE, BOLD).move_to([cx, 1.6, 0]), stage(tt, 1.4, 0.4) * (1 - stage(tt, 5.0, 0.4))))
            else:
                # very hot pan: a ball of water floats on steam and skates around
                f = smooth01((tt - 6.8) / 0.5)
                if tt >= 6.6:
                    r = 0.42 - 0.004 * (tt - 6.8)
                    x = cx + 1.1 * np.sin(0.7 * (tt - 6.8)) * f
                    gap = 0.12
                    y = (2.0 - (2.0 - (PY + gap + r)) * min(1, (tt - 6.6) / 0.35))
                    g.add(Circle(r, stroke_color=WHITE, stroke_width=2).set_fill(CYAN, 0.85).move_to([x, y, 0]))
                    g.add(Arc(radius=r * 0.6, start_angle=1.9, angle=0.9, stroke_color=WHITE, stroke_width=3).move_arc_center_to([x, y, 0]))
                    kv = stage(tt, 7.2, 0.5)
                    for k in range(7):
                        u = (tt * 1.4 + k / 7) % 1
                        sx = x - 0.5 * r + r * (k / 6)
                        g.add(Line([sx, PY + 0.02, 0], [sx + (k - 3) * 0.12 * u, PY + 0.02 + gap * 0.9 * (1 - u), 0], stroke_color=WHITE, stroke_width=2).set_stroke(opacity=0.7 * kv))
                    kc = stage(tt, 11.3, 0.5)
                    g.add(fo(L("steam cushion", 16, WHITE, BOLD).move_to([-2.6, 0.75, 0]), kc))
                    g.add(fo(Line([-2.6, 0.55, 0], [x - 0.15, PY + gap * 0.5, 0], stroke_color=WHITE, stroke_width=2), kc))
                g.add(fo(L("still floating after a minute", 16, CYAN, BOLD).move_to([cx, 1.6, 0]), stage(tt, 8.4, 0.5)))
            # lifetime curve
            kg = stage(tt, 11.3, 0.6)
            if kg > 1e-3:
                g.add(fo(make_ax(), kg))
                n = max(2, int(len(curve) * min(1, (tt - 11.3) / 2.0)))
                g.add(VMobject(stroke_color=GREEN, stroke_width=4, stroke_opacity=kg).set_points_smoothly(curve[:n]))
                for Tm, col, lab in ((130, AMBER, "warm"), (230, PINK, "very hot")):
                    km = stage(tt, 13.5 + (0 if Tm == 130 else 0.8), 0.4)
                    x = GX0 + (Tm - TA) / (TB - TA) * (GX1 - GX0); y = GY0 + (GY1 - GY0 - 0.15) * life(Tm) / lv.max()
                    g.add(Dot([x, y, 0], radius=0.09, color=col).set_opacity(km))
                    g.add(fo(L(lab, 14, col, BOLD).move_to([x + (0.35 if Tm == 130 else 0.1), y + 0.28, 0]), km))
            return g
        self.add(fast_redraw(scene))
