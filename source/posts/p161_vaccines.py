import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template2 import *

GX0, GX1, GY0, SY = -3.3, 3.4, -2.6, 1.15     # graph frame, y scale
XV, XI = -2.85, 0.9                           # vaccine day, infection day


def prim(x, x0):
    if x < x0 + 0.45:
        return 0.0
    if x < x0 + 1.2:
        return 0.65 * smooth01((x - x0 - 0.45) / 0.75)
    return 0.12 + 0.53 * np.exp(-(x - x0 - 1.2) / 0.55)


def second(x):
    if x < XI + 0.05:
        return 0.0
    v = 2.25 * smooth01((x - XI - 0.05) / 0.45)
    if x > XI + 0.5:
        v *= 0.45 + 0.55 * np.exp(-(x - XI - 0.5) / 1.1)
    return v


def level(x):
    return max(prim(x, XV), second(x))


def cursor(t):
    """time cursor along the x axis."""
    if t < 0.6:
        return XV
    if t < 9.4:
        return XV + (XI - XV) * (t - 0.6) / 8.8
    return min(XI + (t - 9.4) * 0.45, GX1 - 0.15)


def virus(c, r, op):
    g = VGroup(Circle(r, stroke_width=0).set_fill(PINK, op).move_to([*c, 0]))
    for k in range(10):
        a = k * 2 * np.pi / 10
        d = np.array([np.cos(a), np.sin(a)])
        g.add(Line([*(c + d * r), 0], [*(c + d * (r + 0.1)), 0], stroke_color=PINK, stroke_width=3, stroke_opacity=op))
        g.add(Dot([*(c + d * (r + 0.12)), 0], radius=0.035, color=PINK).set_opacity(op))
    return g


def antibody(c, ang, op, s=0.16):
    d = np.array([np.cos(ang), np.sin(ang)]); n = np.array([-d[1], d[0]])
    base = c - d * s; mid = c
    return VGroup(Line([*base, 0], [*mid, 0], stroke_color=CYAN, stroke_width=3, stroke_opacity=op),
                  Line([*mid, 0], [*(mid + (d + n) * s * 0.7), 0], stroke_color=CYAN, stroke_width=3, stroke_opacity=op),
                  Line([*mid, 0], [*(mid + (d - n) * s * 0.7), 0], stroke_color=CYAN, stroke_width=3, stroke_opacity=op))


class P161Vaccines(WonderLoop2):
    SUBJECT = "Biology"
    TOPIC = "How Vaccines Train Immunity"
    HOOK = ("How a vaccine trains your immune system: it shows your body a harmless piece of a germ. Your body responds "
            "slowly the first time, and keeps memory cells. If the real germ ever shows up, those memory cells react "
            "fast and huge, often before you even feel ill.")
    CAPS = [("a vaccine shows your body a harmless germ piece", WHITE, 0.3, 4.6),
            ("a slow, small response… and memory cells stay", CYAN, 4.7, 9.4),
            ("the real germ arrives: a fast, huge response", GREEN, 9.5, 99)]
    FACTS = [("Edward Jenner made the first vaccine, for smallpox, in 1796", WHITE),
             ("smallpox was declared wiped out in 1980", AMBER),
             ("some memory cells last for decades", CYAN)]

    def build(self):
        t = self.t
        self.reveal(VGroup(Arrow([GX0, GY0, 0], [GX1, GY0, 0], buff=0, stroke_width=3, color=WHITE, max_tip_length_to_length_ratio=0.03),
                           Arrow([GX0, GY0, 0], [GX0, GY0 + 3.0, 0], buff=0, stroke_width=3, color=WHITE, max_tip_length_to_length_ratio=0.06),
                           L("time", 17, WHITE).move_to([GX1 - 0.3, GY0 - 0.25, 0]),
                           L("antibodies", 17, CYAN).rotate(PI / 2).move_to([GX0 - 0.28, GY0 + 1.5, 0])), 0.2)

        def scene():
            tt = t.get_value(); g = VGroup(); xc = cursor(tt)
            xs = np.linspace(GX0 + 0.05, xc, max(int((xc - GX0) * 40), 2))
            ys = GY0 + 0.04 + SY * np.array([level(x) for x in xs])
            g.add(VMobject(stroke_color=GREEN, stroke_width=5).set_points_as_corners(np.c_[xs, ys, 0 * xs]).set_stroke(opacity=stage(tt, 0.4, 0.4)))
            g.add(Dot([xs[-1], ys[-1], 0], radius=0.08, color=GREEN).set_opacity(stage(tt, 0.4, 0.4)))
            # event markers on the time axis
            for x, col, name, st in ((XV, WHITE, "vaccine", 0.5), (XI, PINK, "real germ", 9.5)):
                k = stage(tt, st, 0.5)
                if k > 1e-3:
                    g.add(DashedLine([x, GY0, 0], [x, GY0 + 3.05, 0], dash_length=0.07, stroke_color=col, stroke_width=2, stroke_opacity=0.6 * k))
                    g.add(fo(L(name, 18, col, BOLD).move_to([x + 0.05, GY0 - 0.25, 0]), k))
            # what happens without the vaccine (dashed ghost)
            kg = stage(tt, 12.5, 0.8)
            if kg > 1e-3:
                gx = np.linspace(XI, min(GX1 - 0.2, XI + (GX1 - XI) * kg), 80)
                gy = GY0 + 0.04 + SY * np.array([prim(x, XI) for x in gx])
                g.add(DashedVMobject(VMobject().set_points_as_corners(np.c_[gx, gy, 0 * gx]), num_dashes=30).set_stroke(WHITE, 3, opacity=0.6))
                g.add(fo(L("without the vaccine", 16, WHITE).move_to([2.7, GY0 + 1.08, 0]), kg))
            # top band: what the body is doing
            # 1. vaccine: a harmless piece (spike) meets the immune system
            kv = stage(tt, 0.6, 0.5) * (1 - stage(tt, 4.8, 0.5))
            if kv > 1e-3:
                spk = np.array([-2.65, 1.55])
                g.add(fo(VGroup(*[Line([*(spk + [0.12 * i, 0]), 0], [*(spk + [0.12 * i, 0.32]), 0], stroke_color=PINK, stroke_width=4) for i in range(-1, 2)],
                                *[Dot([*(spk + [0.12 * i, 0.36]), 0], radius=0.05, color=PINK) for i in range(-1, 2)]), kv))
                g.add(fo(L("harmless germ piece", 18, PINK, BOLD).move_to([-2.45, 1.1, 0]), kv))
                for k in range(4):
                    ph = tt * 0.8 + k * np.pi / 2
                    c = np.array([-0.9, 1.7]) + [0.55 * np.cos(ph), 0.4 * np.sin(ph)]
                    g.add(fo(VGroup(Circle(0.2, stroke_width=0).set_fill(CYAN, 0.8).move_to([*c, 0])), kv * stage(tt, 1.6, 0.6)))
                g.add(fo(L("immune cells learn its shape", 18, CYAN).move_to([1.75, 1.7, 0]), kv * stage(tt, 2.0, 0.5)))
            # 2. memory cells stay
            km = stage(tt, 5.4, 0.6)
            n_mem = int(np.clip((tt - 5.4) / 0.9, 0, 4)) + (1 if tt > 5.4 else 0)
            for k in range(min(n_mem, 5)):
                c = np.array([-2.75 + 0.5 * k, 1.75])
                kk = stage(tt, 5.4 + 0.9 * k, 0.4)
                g.add(fo(VGroup(Circle(0.2, stroke_width=0).set_fill(GREEN, 0.9).move_to([*c, 0]), L("M", 16, BLACK, BOLD).move_to([*c, 0])), kk))
            g.add(fo(L("memory cells remember it", 18, GREEN, BOLD).move_to([-1.75, 1.25, 0]), km))
            # 3. the real germ: memory cells make floods of antibodies
            ki = stage(tt, 9.5, 0.5)
            if ki > 1e-3:
                for j in range(3):
                    vc = np.array([1.25 + 0.95 * j, 1.75 + 0.12 * np.sin(j * 1.7 + 0.8 * tt)])
                    alive = 1 - stage(tt, 11.0 + 0.8 * j, 0.6)
                    g.add(virus(vc, 0.17, ki * (0.25 + 0.75 * alive)))
                    na = int(np.clip((tt - 10.2 - 0.4 * j) / 0.25, 0, 6))
                    for m in range(na):
                        a = m * np.pi / 3 + 0.4 * j
                        d = np.array([np.cos(a), np.sin(a)])
                        g.add(antibody(vc + d * 0.42, a + np.pi, ki))
                g.add(fo(L("antibodies stick to the germ", 18, CYAN, BOLD).move_to([2.2, 0.92, 0]), stage(tt, 10.6, 0.5)))
            return g
        self.add(fast_redraw(scene))
