import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template2 import *

LC = np.array([-1.9, -0.35])                  # lungs centre
TOP = np.array([-1.9, 2.2]); FORK = np.array([-1.9, 0.85])
SEGS = []                                   # (p0, p1, depth)


def grow(p, ang, length, depth):
    q = p + length * np.array([np.cos(ang), np.sin(ang)])
    SEGS.append((p, q, depth))
    if depth < 5:
        spread = 0.5 if depth == 0 else 0.4
        for s in (-1, 1):
            a2 = ang + s * spread
            a2 = a2 + 0.4 * (-np.pi / 2 - a2)
            grow(q, a2, length * 0.76, depth + 1)


for s in (-1, 1):
    grow(FORK, -np.pi / 2 + s * 0.8, 0.8, 0)
TIPS = [q for p, q, d in SEGS if d == 5]
ZTIP = max(TIPS, key=lambda q: q[0] - 0.3 * abs(q[1] + 0.3))
ZC, ZR = np.array([1.75, -0.2]), 1.62
ALV = [ZC + np.array(o) for o in ((-0.6, 0.68), (0.42, 0.72), (-0.08, -0.05), (0.88, -0.08), (-0.98, -0.2))]
AR = [0.45, 0.42, 0.45, 0.36, 0.35]
CAP_Y = lambda x: ZC[1] - 0.95 + 0.2 * np.sin(1.6 * (x - ZC[0]))
rng = np.random.default_rng(6)
O2 = [(0.6 + 0.37 * k, rng.integers(0, 5), rng.uniform(0, 2 * np.pi)) for k in range(70)]
CO2 = [(5.0 + 0.55 * k, rng.integers(0, 5), rng.uniform(0, 2 * np.pi)) for k in range(40)]
T_ZOOM = 4.7


def breath(t):
    return np.sin(2 * np.pi * t / 4.0)


class P158Lungs(WonderLoop2):
    SUBJECT = "Biology"
    TOPIC = "Lungs & Alveoli"
    HOOK = ("How your lungs work: air flows down a tree of tubes that branch again and again, ending in hundreds of "
            "millions of tiny air sacs called alveoli. Each is wrapped in blood vessels with walls thinner than a hair, so "
            "oxygen slips into your blood and carbon dioxide slips out, with every breath.")
    CAPS = [("breathe in: air flows down branching tubes", WHITE, 0.3, 4.6),
            ("they end in millions of tiny air sacs: alveoli", CYAN, 4.7, 9.4),
            ("oxygen slips into the blood, CO₂ slips out", GREEN, 9.5, 99)]
    FACTS = [("an adult has about 480 million alveoli", WHITE),
             ("spread flat, they'd cover around 70 square metres", AMBER),
             ("each sac's wall is about 100 times thinner than a hair", CYAN)]

    def build(self):
        t = self.t

        def lungs():
            tt = t.get_value(); g = VGroup(); a = stage(tt, 0.2, 0.6)
            sc = 1 + 0.045 * breath(tt)
            for sx in (-1, 1):
                g.add(Ellipse(width=1.8, height=3.3, stroke_color=PINK, stroke_width=3).set_fill(PINK, 0.14)
                      .scale(sc).move_to([LC[0] + sx * 0.95, LC[1] - 0.3, 0]).set_stroke(opacity=a).set_fill(opacity=0.14 * a))
            g.add(Line([*TOP, 0], [*FORK, 0], stroke_color=WHITE, stroke_width=10).set_stroke(opacity=a))
            for p, q, d in SEGS:
                k = stage(tt, 0.6 + 0.45 * d, 0.5)
                if k < 1e-3:
                    continue
                pp = LC + (p - LC) * sc; qq = LC + (q - LC) * sc
                end = pp + (qq - pp) * k
                g.add(Line([*pp, 0], [*end, 0], stroke_color=WHITE, stroke_width=8 - 1.3 * d))
                if d == 5:
                    g.add(Dot([*end, 0], radius=0.05, color=CYAN).set_opacity(k))
            # air in/out arrow beside the windpipe
            b = breath(tt); ka = stage(tt, 0.6, 0.5)
            d = -1 if b > 0 else 1
            y0 = TOP[1] - 0.25
            g.add(fo(Arrow([TOP[0] + 0.45, y0 + (0 if d < 0 else -0.8), 0], [TOP[0] + 0.45, y0 + (-0.8 if d < 0 else 0), 0], buff=0,
                           stroke_width=6, color=CYAN, max_tip_length_to_length_ratio=0.3), ka * abs(b) ** 0.5))
            g.add(fo(L("breathe in" if b > 0 else "breathe out", 18, CYAN, BOLD).move_to([TOP[0] + 1.35, y0 - 0.4, 0]), ka))
            return g
        self.add(fast_redraw(lungs))

        def zoom():
            tt = t.get_value(); g = VGroup(); kz = stage(tt, T_ZOOM, 0.7)
            if kz < 1e-3:
                return g
            sc = 1 + 0.045 * breath(tt)
            tip = LC + (ZTIP - LC) * sc
            for s in (1, -1):
                ang = np.arctan2(*(tip - ZC)[::-1]) + s * 1.2
                g.add(Line([*tip, 0], [*(ZC + ZR * np.array([np.cos(ang), np.sin(ang)])), 0], stroke_color=WHITE, stroke_width=1.5, stroke_opacity=0.4 * kz))
            g.add(Circle(0.1, stroke_color=WHITE, stroke_width=2).move_to([*tip, 0]).set_stroke(opacity=kz))
            g.add(Circle(ZR, stroke_color=WHITE, stroke_width=3).set_fill(BLACK, 1).move_to([*ZC, 0]).set_stroke(opacity=kz).set_fill(opacity=kz))
            # capillary
            xs = np.linspace(ZC[0] - ZR, ZC[0] + ZR, 60)
            inside = np.hypot(xs - ZC[0], CAP_Y(xs) - ZC[1]) < ZR - 0.05
            xs = xs[inside]
            for off in (0.2, -0.2):
                g.add(VMobject(stroke_color=PINK, stroke_width=3).set_points_smoothly(np.c_[xs, CAP_Y(xs) + off, 0 * xs]).set_stroke(opacity=kz))
            for k in range(9):
                x = xs[0] + ((tt * 0.45 + k / 9) % 1.0) * (xs[-1] - xs[0])
                g.add(Ellipse(width=0.22, height=0.13, stroke_width=0).set_fill(PINK, 0.85 * kz).move_to([x, CAP_Y(x), 0]))
            # alveoli
            for c, r in zip(ALV, AR):
                g.add(Circle(r * (1 + 0.06 * breath(tt)), stroke_color=CYAN, stroke_width=4).set_fill(CYAN, 0.12).move_to([*c, 0])
                      .set_stroke(opacity=kz).set_fill(opacity=0.12 * kz))
            # oxygen: from inside an air sac, across the wall, into the blood
            ko = stage(tt, 9.6, 0.5) + 0.35 * stage(tt, T_ZOOM + 0.8, 0.5) * (1 - stage(tt, 9.6, 0.5))
            for t0, i, an in O2:
                u = tt - t0
                if u < 0 or u > 2.4:
                    continue
                st = ALV[i] + 0.4 * AR[i] * np.array([np.cos(an), np.sin(an)])
                x_end = np.clip(st[0] + 0.25, ZC[0] - 1.0, ZC[0] + 1.0)
                en = np.array([x_end, CAP_Y(x_end)])
                m = smooth01(u / 1.8)
                p = st + (en - st) * m
                f = min(1, u * 4) * (1 - smooth01((u - 1.9) / 0.5))
                g.add(Dot([*p, 0], radius=0.065, color=CYAN).set_opacity(f * ko))
            kc = stage(tt, 9.6, 0.5)
            for t0, i, an in CO2:
                u = tt - t0
                if u < 0 or u > 2.4 or kc < 1e-3:
                    continue
                x0 = ZC[0] - 0.9 + (i / 4) * 1.8
                st = np.array([x0, CAP_Y(x0)])
                en = ALV[i] + 0.3 * AR[i] * np.array([np.cos(an), np.sin(an)])
                m = smooth01(u / 1.8); p = st + (en - st) * m
                f = min(1, u * 4) * (1 - smooth01((u - 1.9) / 0.5))
                g.add(Dot([*p, 0], radius=0.065, color=AMBER).set_opacity(f * kc))
            g.add(fo(L("alveoli", 20, CYAN, BOLD).move_to([ZC[0], ZC[1] + ZR + 0.28, 0]), kz))
            g.add(fo(L("blood", 18, PINK, BOLD).move_to([ZC[0] + 1.05, ZC[1] - ZR - 0.25, 0]), kz))
            kl = stage(tt, 9.8, 0.5)
            g.add(fo(VGroup(Dot(radius=0.08, color=CYAN), L("oxygen in", 19, CYAN, BOLD), Dot(radius=0.08, color=AMBER), L("CO₂ out", 19, AMBER, BOLD))
                     .arrange(RIGHT, buff=0.15).move_to([ZC[0] - 0.2, -2.65, 0]), kl))
            return g
        self.add(fast_redraw(zoom))
