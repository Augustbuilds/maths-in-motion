import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template import *

BOX_C = np.array([-1.95, 0.9, 0]); BOX = 2.9
T_HEAT, HEAT = 3.8, 10.5
D = 19.0
N = 36
rng = np.random.default_rng(5)
G0 = np.array([[(i % 6), (i // 6)] for i in range(N)], float)
RND = rng.random((N, 4)); KX = rng.integers(2, 6, N); KY = rng.integers(2, 6, N)

# heating curve breakpoints (heat fraction -> phase)
H_MELT0, H_MELT1, H_BOIL0, H_BOIL1 = 0.18, 0.36, 0.56, 0.82


def heat(t):
    return np.clip((t - T_HEAT) / HEAT, 0, 1)


def temp(h):   # 0..1 temperature on the graph
    if h < H_MELT0: return 0.08 + 0.22 * h / H_MELT0
    if h < H_MELT1: return 0.30
    if h < H_BOIL0: return 0.30 + 0.35 * (h - H_MELT1) / (H_BOIL0 - H_MELT1)
    if h < H_BOIL1: return 0.65
    return 0.65 + 0.28 * (h - H_BOIL1) / (1 - H_BOIL1)


def phase_mix(h):
    melt = smooth01((h - H_MELT0) / (H_MELT1 - H_MELT0))
    boil = smooth01((h - H_BOIL0) / (H_BOIL1 - H_BOIL0))
    return melt, boil


def particle(i, t, h):
    melt, boil = phase_mix(h)
    tp = temp(h)
    s = BOX / 6.6
    # solid: tidy lattice at the bottom, vibrating
    lat = BOX_C + np.array([(G0[i, 0] - 2.5) * s, (G0[i, 1] - 2.5) * s - 0.25, 0])
    vib = 0.03 + 0.12 * tp
    lat = lat + vib * np.array([np.sin(9 * t + 7 * RND[i, 0]), np.cos(11 * t + 7 * RND[i, 1]), 0])
    # liquid: loose, sliding, sits in the lower part
    lx = (np.sin(0.9 * t * KX[i] / 3 + TAU * RND[i, 0]) * 0.5 + 0.5)
    ly = (np.sin(0.7 * t * KY[i] / 3 + TAU * RND[i, 1]) * 0.5 + 0.5)
    liq = BOX_C + np.array([(lx - 0.5) * (BOX - 0.3), -BOX / 2 + 0.15 + ly * BOX * 0.55, 0])
    # gas: flying everywhere, bouncing off the walls
    gx = np.abs(((RND[i, 2] + KX[i] * t / 3.5) % 2) - 1)
    gy = np.abs(((RND[i, 3] + KY[i] * t / 3.1) % 2) - 1)
    gas = BOX_C + np.array([(gx - 0.5) * (BOX - 0.2), (gy - 0.5) * (BOX - 0.2), 0])
    p = lat * (1 - melt) + liq * melt
    return p * (1 - boil) + gas * boil


def pcol(h):
    tp = temp(h)
    if tp < 0.5:
        return interpolate_color(ManimColor(CYAN), ManimColor(AMBER), tp / 0.5)
    return interpolate_color(ManimColor(AMBER), ManimColor(PINK), (tp - 0.5) / 0.5)


class P019StatesOfMatter(WonderLoop):
    SUBJECT = "Chemistry"
    TOPIC = "States of Matter"
    DURATION = D
    HOOK = ("Ice, water and steam are the exact same molecules. Only their energy changes. And while ice melts "
            "or water boils, the temperature stops rising; all the heat goes into breaking bonds.")

    def build(self):
        t = self.t
        box = Square(BOX, stroke_color=WHITE, stroke_width=2.5, stroke_opacity=0.7).move_to(BOX_C)
        self.draw(box, 0.3, 0.9)

        def parts():
            tt = t.get_value(); f = self.kf(); h = heat(tt)
            col = pcol(h); g = VGroup()
            for i in range(N):
                a = stage(tt, 0.9 + 0.025 * i, 0.4) * f
                if a < 1e-3: continue
                g.add(Dot(particle(i, tt, h), radius=0.095, color=col).set_opacity(a))
            return g
        self.add(always_redraw(parts))

        def state_label():
            tt = t.get_value(); f = self.k(1.6); h = heat(tt)
            melt, boil = phase_mix(h)
            w = [(1 - melt), melt * (1 - boil), boil]
            names = ["SOLID", "LIQUID", "GAS"]
            cols = [CYAN, AMBER, PINK]
            g = VGroup()
            for n, c, o in zip(names, cols, w):
                g.add(T(n, size=24, weight=BOLD, color=c).move_to(BOX_C + UP * (BOX / 2 + 0.38)).set_opacity(o * f))
            return g
        self.add(always_redraw(state_label))

        # heating curve
        GX0, GY0, GW, GH = 0.55, -0.55, 3.0, 2.9
        ax = VGroup(Arrow([GX0, GY0, 0], [GX0 + GW + 0.15, GY0, 0], buff=0, stroke_width=2.5, max_tip_length_to_length_ratio=0.05),
                    Arrow([GX0, GY0, 0], [GX0, GY0 + GH + 0.15, 0], buff=0, stroke_width=2.5, max_tip_length_to_length_ratio=0.05)
                    ).set_color(WHITE).set_opacity(0.7)
        self.draw(ax, 1.6, 0.8)
        self.reveal(T("heat added →", size=15, opacity=0.6).move_to([GX0 + GW / 2, GY0 - 0.3, 0]), 2.2)
        self.reveal(T("temperature ↑", size=15, opacity=0.6).move_to([GX0 + 0.75, GY0 + GH + 0.3, 0]), 2.2)
        gp = lambda h: np.array([GX0 + h * GW, GY0 + temp(h) * GH, 0])

        def curve():
            tt = t.get_value(); f = self.kf(); h = heat(tt)
            g = VGroup()
            if h < 1e-3: return g
            hs = np.linspace(0, h, max(int(h * 200), 2))
            c = VMobject(stroke_color=GREEN, stroke_width=4.5).set_points_as_corners([gp(x) for x in hs]).set_stroke(opacity=f)
            g.add(c.copy().set_stroke(GREEN, 12, opacity=0.15 * f), c, Dot(gp(h), radius=0.08, color=WHITE).set_opacity(f))
            return g
        self.add(always_redraw(curve))
        tm = T_HEAT + HEAT * (H_MELT0 + H_MELT1) / 2
        tb = T_HEAT + HEAT * (H_BOIL0 + H_BOIL1) / 2
        self.reveal(T("melting", size=15, color=AMBER).move_to(gp((H_MELT0 + H_MELT1) / 2) + UP * 0.28), tm)
        self.reveal(T("boiling", size=15, color=PINK).move_to(gp((H_BOIL0 + H_BOIL1) / 2) + UP * 0.28), tb)
        self.reveal(MathTex(r"0^\circ\mathrm{C}", font_size=22, color=WHITE).set_opacity(0.6).move_to([GX0 - 0.35, GY0 + 0.3 * GH, 0]), tm)
        self.reveal(MathTex(r"100^\circ\mathrm{C}", font_size=22, color=WHITE).set_opacity(0.6).move_to([GX0 - 0.45, GY0 + 0.65 * GH, 0]), tb)

        self.reveal(T("same molecules, only their energy changes", size=17, opacity=0.7).move_to([0, -1.55, 0]), 2.8)
        leg = legend((GREEN, "temperature as heat is added"), size=16).move_to([0, -2.25, 0])
        self.reveal(leg, T_HEAT)
        note = T("flat parts: heat breaks bonds, temperature waits", size=17, color=GREEN).move_to([0, -3.05, 0])
        self.reveal(note, T_HEAT + HEAT + 0.3)
