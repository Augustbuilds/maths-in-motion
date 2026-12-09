import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template import *

C_SND = 0.95
JY = 0.9; GROUND = -1.55
LIS = np.array([1.2, GROUND, 0])
RUNS = [(0.6, 1.4), (1.0, 6.1), (1.8, 10.8)]     # (Mach, start time)
RUN_LEN = 4.0
EMIT = 0.22
D = 18.5
TOP_CLIP = 2.72


def run_at(t):
    k = -1
    for i, (_, st) in enumerate(RUNS):
        if t >= st: k = i
    return k


def src_x(k, tt):
    M, st = RUNS[k]; v = M * C_SND
    return -v * RUN_LEN / 2 + v * (tt - st)


def boom_time(k):
    M, st = RUNS[k]
    if M <= 1: return None
    te = np.linspace(st, st + RUN_LEN, 4000)
    xs = np.array([src_x(k, x) for x in te])
    arr = te + np.hypot(LIS[0] - xs, LIS[1] - JY) / C_SND
    return arr.min()


BOOM = boom_time(2)


class P099SonicBoom(WonderLoop):
    SUBJECT = "Physics"
    TOPIC = "Sonic Boom"
    DURATION = D
    HOOK = ("A jet faster than sound outruns its own noise. All the sound waves it makes pile up into one cone-shaped "
            "shock wave trailing behind it, and when that cone sweeps over you on the ground: BOOM.")

    def build(self):
        t = self.t

        def waves():
            tt = t.get_value(); fk = self.kf(); g = VGroup(); k = run_at(tt)
            if k < 0: return g
            M, st = RUNS[k]
            end_fade = 1.0 if k == 2 else (1 - stage(tt, RUNS[k + 1][1] - 0.5, 0.45))
            fa = end_fade * fk
            if fa < 1e-3: return g
            n = int(min(tt - st, RUN_LEN) / EMIT) + 1
            for i in range(n):
                te = st + i * EMIT
                if te > tt or te > st + RUN_LEN: break
                r = C_SND * (tt - te)
                if r < 0.02: continue
                age = (tt - te)
                g.add(Circle(r, stroke_color=CYAN, stroke_width=2, stroke_opacity=max(0.85 - 0.09 * age, 0.12) * fa).move_to([src_x(k, te), JY, 0]))
            if M > 1 and tt - st > 0.5:
                mu = np.arcsin(1 / M); sx = src_x(k, min(tt, st + RUN_LEN)); L = 5.5
                kc = stage(tt, st + 0.6, 0.6) * fa
                for sg in (1, -1):
                    g.add(Line([sx, JY, 0], [sx - L * np.cos(mu), JY + sg * L * np.sin(mu), 0], stroke_color=GREEN, stroke_width=5, stroke_opacity=kc))
            return g
        self.add(always_redraw(waves))

        def jet():
            tt = t.get_value(); fk = self.kf(); k = run_at(tt); g = VGroup()
            if k < 0: return g
            end_fade = 1.0 if k == 2 else (1 - stage(tt, RUNS[k + 1][1] - 0.5, 0.45))
            x = src_x(k, min(tt, RUNS[k][1] + RUN_LEN))
            body = Polygon([0.32, 0, 0], [-0.25, 0.07, 0], [-0.3, 0, 0], [-0.25, -0.07, 0], stroke_width=0).set_fill(WHITE, 1)
            wing = Polygon([0.02, 0, 0], [-0.14, 0.2, 0], [-0.2, 0.2, 0], [-0.1, 0, 0], [-0.2, -0.2, 0], [-0.14, -0.2, 0], stroke_width=0).set_fill(WHITE, 1)
            g.add(VGroup(body, wing).move_to([x, JY, 0]).set_opacity(fk * end_fade * stage(tt, RUNS[k][1], 0.3)))
            return g
        self.add(always_redraw(jet))

        # masks keep the sky inside its band (clean header strip, clean labels)
        self.add(Rectangle(width=8.2, height=4 - TOP_CLIP, stroke_width=0).set_fill(BLACK, 1).move_to([0, (4 + TOP_CLIP) / 2, 0]))
        self.add(Rectangle(width=8.2, height=GROUND + 4, stroke_width=0).set_fill(BLACK, 1).move_to([0, (GROUND - 4) / 2, 0]))
        self.reveal(Line([-4, GROUND, 0], [4, GROUND, 0], stroke_color=WHITE, stroke_width=2, stroke_opacity=0.5), 0.3)

        def listener():
            tt = t.get_value(); fk = self.k(0.6); g = VGroup()
            g.add(Dot(LIS + UP * 0.33, radius=0.06, color=WHITE), Line(LIS, LIS + UP * 0.27, stroke_color=WHITE, stroke_width=3))
            if BOOM and tt >= BOOM:
                a = 1 - stage(tt, BOOM + 0.15, 1.2)
                g.add(T("BOOM!", size=26, color=PINK, weight=BOLD).move_to(LIS + UP * 0.85 + RIGHT * 0.3).scale(1 + 0.3 * (1 - a)).set_opacity(max(a, 0)))
                g.add(Circle(0.25 + 0.6 * (1 - a), stroke_color=PINK, stroke_width=3, stroke_opacity=max(a, 0)).move_to(LIS + UP * 0.2))
            return fade_group(g, fk)
        self.add(always_redraw(listener))
        self.reveal(T("listener", size=13, opacity=0.6).move_to(LIS + DOWN * 0.25), 0.8)

        def cap():
            tt = t.get_value(); g = VGroup()
            texts = [("slower than sound: waves bunch up ahead", CYAN), ("at the speed of sound: waves pile into a wall", AMBER),
                     ("faster than sound: a shock cone trails behind", GREEN)]
            for k, (s, c) in enumerate(texts):
                st = RUNS[k][1]; en = RUNS[k + 1][1] - 0.3 if k < 2 else 99
                o = self.k(st) * (1 - stage(tt, en, 0.4))
                g.add(T(s, size=16, color=c).move_to([0, 3.05, 0]).set_opacity(o))
            return g
        self.add(always_redraw(cap))

        def ro():
            tt = t.get_value(); fk = self.k(RUNS[0][1]); k = max(run_at(tt), 0); M = RUNS[k][0]
            return VGroup(T("speed", size=15, opacity=0.7), T(f"Mach {M:.1f}", size=24, color=[CYAN, AMBER, GREEN][k], weight=MEDIUM)
                          ).arrange(RIGHT, buff=0.18).move_to([0, -2.15, 0]).set_opacity(fk)
        self.add(always_redraw(ro))
        self.reveal(legend((CYAN, "sound waves"), (GREEN, "shock cone"), size=14).move_to([0, -2.7, 0]), RUNS[2][1] + 0.6)
        eq = MathTex(r"\sin\theta", "=", r"\frac{1}{M}", font_size=38, color=WHITE)
        eq[0].set_color(GREEN)
        eq.move_to([-1.1, -3.35, 0])
        self.reveal(eq, RUNS[2][1] + 1.6)
        self.reveal(T("Mach 1.8 → cone half-angle 34°", size=14, opacity=0.65).move_to([1.4, -3.35, 0]), RUNS[2][1] + 2.0)
        self.bring_to_front(self.mobjects[0])
