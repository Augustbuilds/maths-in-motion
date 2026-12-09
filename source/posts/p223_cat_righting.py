import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template2 import *

CY = 0.0                                  # body axis height
S1, S2 = (5.6, 9.8), (11.6, 15.8)
LAND = 17.0


def angles(t):
    """roll angle of front and back halves (degrees, 0 = feet down). Total angular momentum stays zero:
    step 1 front tucked (I=1) back extended (I=4): front -240, back +60; step 2 the reverse."""
    a = smooth01((t - S1[0]) / (S1[1] - S1[0])); c = smooth01((t - S2[0]) / (S2[1] - S2[0]))
    return 180 - 240 * a + 60 * c, 180 + 60 * a - 240 * c


def tucked(t):
    f = 1.0 if S1[0] - 0.4 <= t <= S1[1] + 0.3 else 0.0
    b = 1.0 if S2[0] - 0.4 <= t <= S2[1] + 0.3 else 0.0
    return f, b


def half(x0, x1, th, legs, tail, head, col):
    g = VGroup()
    r = np.radians(th)
    down = np.array([0, -np.cos(r)]); depth = np.sin(r)
    g.add(RoundedRectangle(corner_radius=0.32, width=x1 - x0, height=0.64, stroke_color=WHITE, stroke_width=3).set_fill(col, 0.35).move_to([(x0 + x1) / 2, CY, 0]))
    # belly stripe shows the roll
    g.add(Line([x0 + 0.2, CY - 0.26 * np.cos(r), 0], [x1 - 0.2, CY - 0.26 * np.cos(r), 0], stroke_color=WHITE, stroke_width=4,
               stroke_opacity=0.25 + 0.6 * max(np.cos(r), 0) if False else 0.6).set_stroke(opacity=0.35 + 0.5 * abs(np.cos(r))))
    for lx in (x0 + 0.3, x1 - 0.3):
        base = np.array([lx, CY]) + down * 0.28
        L_ = 0.35 if legs else 0.75
        end = base + down * L_ + np.array([0.1 * depth, 0])
        g.add(Line([*base, 0], [*end, 0], stroke_color=WHITE, stroke_width=6 + 2 * abs(np.cos(r))))
        g.add(Dot([*end, 0], radius=0.07, color=WHITE))
    if head:
        hc = np.array([x1 + 0.25, CY + 0.1 * (-down[1])])
        g.add(Circle(0.36, stroke_color=WHITE, stroke_width=3).set_fill(col, 0.5).move_to([*hc, 0]))
        up = -down
        for dx in (-0.14, 0.14):
            b0 = hc + np.array([dx, 0]) + up * 0.26
            g.add(Polygon([*(b0 + np.array([-0.08, 0])), 0], [*(b0 + np.array([0.08, 0])), 0], [*(b0 + up * 0.22), 0], stroke_color=WHITE, stroke_width=2.5).set_fill(col, 0.6))
        g.add(Dot([*(hc + np.array([0.13, 0]) + up * 0.05), 0], radius=0.045, color=WHITE))
    if tail:
        up = -down
        pts = [[x0 - 0.05 - 0.6 * u, CY + up[1] * (0.15 + 0.5 * u * u), 0] for u in np.linspace(0, 1, 12)]
        g.add(VMobject(stroke_color=WHITE, stroke_width=6).set_points_smoothly(pts))
    return g


def dial(c, th, col, label):
    r = np.radians(th)
    g = VGroup(Circle(0.42, stroke_color=WHITE, stroke_width=2.5).move_to([*c, 0]),
               Line([*c, 0], [*(c + 0.38 * np.array([np.sin(r), -np.cos(r)])), 0], stroke_color=col, stroke_width=5),
               Dot([*c, 0], radius=0.05, color=col),
               L(label, 14, col, BOLD).move_to([c[0], c[1] - 0.62, 0]),
               L("feet", 11, WHITE).move_to([c[0], c[1] - 0.25, 0]).set_opacity(0.5))
    return g


class P223CatRighting(WonderLoop2):
    SUBJECT = "Physics"
    TOPIC = "Cat Righting Reflex"
    HOOK = ("A falling cat has nothing to push against, and it can't create spin from nothing. So how does it flip "
            "upright? It bends in the middle and twists its two halves in turns. Tuck the front legs and the front "
            "half spins fast while the back barely moves; then swap. Feet down, and its total spin never changed "
            "from zero.")
    CAPS = [("a cat falls upside down, with nothing to push on", WHITE, 0.3, 5.3),
            ("legs tucked in front: the front half twists round", AMBER, 5.4, 11.3),
            ("then the back catches up: feet down, spin still zero", GREEN, 11.4, 99)]
    FACTS = [("tucked legs spin faster, like a skater pulling arms in", WHITE),
             ("the twist takes about a third of a second for a real cat", AMBER),
             ("astronauts use the same trick to turn in orbit", CYAN)]

    def build(self):
        t = self.t
        rng = np.random.default_rng(23)
        SL = np.c_[rng.uniform(-3.8, 3.8, 18), rng.uniform(0, 5.5, 18)]

        def scene():
            tt = t.get_value(); g = VGroup(); a = stage(tt, 0.1, 0.5)
            # falling: streaks move up until landing
            fall = 1 - stage(tt, LAND, 0.4)
            if fall > 1e-3:
                for x, y0 in SL:
                    y = -2.6 + ((y0 + 2.4 * tt) % 5.5)
                    g.add(Line([x, y, 0], [x, y + 0.45, 0], stroke_color=WHITE, stroke_width=2, stroke_opacity=0.25 * fall))
            # ground rises to meet the feet
            kg = stage(tt, LAND - 1.2, 1.2)
            if kg > 1e-3:
                gy = -2.9 + (CY - 1.55 + 2.9) * kg
                g.add(Line([-3.9, gy, 0], [3.9, gy, 0], stroke_color=GREEN, stroke_width=4))
                g.add(fo(L("lands on its feet", 17, GREEN, BOLD).move_to([0.6, gy - 0.35, 0]), stage(tt, LAND, 0.4)))
            thf, thb = angles(tt); tf, tb = tucked(tt)
            cat = VGroup(half(-1.75, -0.05, thb, tb, True, False, AMBER), half(-0.15, 1.45, thf, tf, False, True, CYAN)).scale(1.35, about_point=[-0.15, CY, 0])
            g.add(fo(cat, a))
            g.add(fo(L("back half", 16, AMBER, BOLD).move_to([-1.3, CY + 1.75, 0]), stage(tt, 5.4, 0.4)))
            g.add(fo(L("front half", 16, CYAN, BOLD).move_to([0.75, CY + 1.75, 0]), stage(tt, 5.4, 0.4)))
            # dials + spin bookkeeping
            kd = stage(tt, 5.4, 0.5)
            g.add(fo(dial(np.array([-3.1, -2.15]), thb, AMBER, "back"), kd))
            g.add(fo(dial(np.array([-2.0, -2.15]), thf, CYAN, "front"), kd))
            g.add(fo(VGroup(L("total spin", 15, WHITE), L("0", 30, GREEN, BOLD)).arrange(DOWN, buff=0.05).move_to([3.0, -2.15, 0]), kd))
            st = "front legs tucked" if tf else ("back legs tucked" if tb else "")
            if st:
                g.add(fo(L(st, 17, AMBER, BOLD).move_to([2.6, 2.2, 0]), kd))
            return g
        self.add(fast_redraw(scene))
