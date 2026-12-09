import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template import *

NA0 = np.array([-2.0, 0.75, 0]); CL0 = np.array([1.9, 0.75, 0])
NA_SH = [0.38, 0.72, 1.22]; CL_SH = [0.34, 0.64, 0.98]
NA_E = [2, 8, 1]; CL_E = [2, 8, 7]
T_JUMP, JUMP = 4.4, 1.3
T_PULL, PULL = 6.8, 1.4
T_LAT = 9.2
D = 18.0


def e_pos(center, r, i, n, t, w):
    a = TAU * i / n + w * t
    return center + r * np.array([np.cos(a), np.sin(a), 0])


def pull(t):
    return smooth01((t - T_PULL) / PULL)


def na_c(t): return NA0 + RIGHT * 1.05 * pull(t)
def cl_c(t): return CL0 + LEFT * 1.05 * pull(t)


class P017IonicBond(WonderLoop):
    SUBJECT = "Chemistry"
    TOPIC = "Ionic Bond"
    DURATION = D
    HOOK = ("Sodium is a metal that explodes in water. Chlorine is a poison gas. Let sodium hand chlorine one "
            "electron and they lock together into something you eat every day: table salt.")

    def build(self):
        t = self.t

        def atoms():
            tt = t.get_value(); f = self.kf()
            lat = 1 - stage(tt, T_LAT, 0.9)          # atoms fade as the crystal takes over
            g = VGroup()
            if lat < 1e-3: return g
            na, cl = na_c(tt), cl_c(tt)
            a_na = stage(tt, 0.3); a_cl = stage(tt, 1.0)
            gone = stage(tt, T_JUMP + JUMP, 0.6)     # Na loses its (now empty) outer shell
            for k, r in enumerate(NA_SH):
                op = 0.35 * a_na * (1 - gone if k == 2 else 1)
                g.add(Circle(radius=r, stroke_color=WHITE, stroke_width=1.6, stroke_opacity=op * f * lat).move_to(na))
            for r in CL_SH:
                g.add(Circle(radius=r, stroke_color=WHITE, stroke_width=1.6, stroke_opacity=0.35 * a_cl * f * lat).move_to(cl))
            g.add(Dot(na, radius=0.2, color=AMBER).set_opacity(a_na * f * lat),
                  Dot(cl, radius=0.2, color=GREEN).set_opacity(a_cl * f * lat))
            for k in range(2):
                for i in range(NA_E[k]):
                    g.add(Dot(e_pos(na, NA_SH[k], i, NA_E[k], tt, 0.5 - 0.15 * k), radius=0.06, color=CYAN).set_opacity(a_na * f * lat))
                for i in range(CL_E[k]):
                    g.add(Dot(e_pos(cl, CL_SH[k], i, CL_E[k], tt, 0.5 - 0.15 * k), radius=0.06, color=CYAN).set_opacity(a_cl * f * lat))
            for i in range(7):
                g.add(Dot(e_pos(cl, CL_SH[2], i, 8, tt, 0.22), radius=0.07, color=CYAN).set_opacity(a_cl * f * lat))
            # the travelling electron (amber = the one that moves)
            j = smooth01((tt - T_JUMP) / JUMP)
            p1 = e_pos(cl, CL_SH[2], 7, 8, tt, 0.22)
            p0 = e_pos(na, NA_SH[2], 0, 1, min(tt, T_JUMP), 0.22)
            p = p0 * (1 - j) + p1 * j + UP * 1.1 * np.sin(PI * j)
            g.add(Dot(p, radius=0.2, color=AMBER).set_opacity(0.2 * a_na * f * lat),
                  Dot(p, radius=0.085, color=AMBER).set_opacity(a_na * f * lat))
            # charges
            q = stage(tt, T_JUMP + JUMP + 0.2, 0.6) * f * lat
            g.add(MathTex("+", font_size=40, color=AMBER).move_to(na + UP * 0.95 + RIGHT * 0.55).set_opacity(q),
                  MathTex("-", font_size=46, color=GREEN).move_to(cl + UP * 1.15 + RIGHT * 0.6).set_opacity(q))
            return g
        self.add(always_redraw(atoms))

        # names -> ion names
        def names():
            tt = t.get_value(); f = self.kf() * (1 - stage(tt, T_LAT, 0.6))
            q = stage(tt, T_JUMP + JUMP + 0.2, 0.6)
            na, cl = na_c(tt), cl_c(tt)
            g = VGroup(
                T("sodium · 1 outer electron", size=16, color=AMBER).move_to(na + DOWN * 1.55).set_opacity(stage(tt, 0.6) * (1 - q) * f),
                T("chlorine · 7 outer, wants 8", size=16, color=GREEN).move_to(cl + DOWN * 1.55).set_opacity(stage(tt, 1.4) * (1 - q) * f),
                MathTex(r"\mathrm{Na^+}", font_size=36, color=AMBER).move_to(na + DOWN * 1.55).set_opacity(q * f),
                MathTex(r"\mathrm{Cl^-}", font_size=36, color=GREEN).move_to(cl + DOWN * 1.55).set_opacity(q * f),
            )
            return g
        self.add(always_redraw(names))

        def step_caption():
            tt = t.get_value(); f = self.kf()
            msgs = [(2.2, T_JUMP, "sodium has one electron to spare"),
                    (T_JUMP, T_PULL, "it gives it to chlorine"),
                    (T_PULL, T_LAT, "opposite charges attract: + pulls −"),
                    (T_LAT, D, "billions of pairs stack into a salt crystal")]
            g = VGroup()
            for a, b, m in msgs:
                o = stage(tt, a + 0.2, 0.5) * (1 - stage(tt, b, 0.4))
                g.add(T(m, size=18, opacity=0.8).move_to([0, 3.05, 0]).set_opacity(0.8 * o * f))
            return g
        self.add(always_redraw(step_caption))

        # crystal lattice
        def lattice():
            tt = t.get_value(); f = self.kf(); g = VGroup()
            if tt < T_LAT: return g
            sp = 0.52
            for i in range(-5, 6):
                for j in range(-3, 4):
                    p = np.array([i * sp, 0.75 + j * sp, 0])
                    d = np.hypot(i, j)
                    a = stage(tt, T_LAT + 0.12 * d, 0.5) * f
                    if a < 1e-3: continue
                    na = (i + j) % 2 == 0
                    g.add(Dot(p, radius=0.13 if na else 0.21, color=AMBER if na else GREEN).set_opacity(0.95 * a))
            return g
        self.add(always_redraw(lattice))

        leg = VGroup(VGroup(Dot(radius=0.07, color=CYAN), T("electron", size=16, color=CYAN)).arrange(RIGHT, buff=0.1),
                     VGroup(Dot(radius=0.08, color=AMBER), T("the electron that moves", size=16, color=AMBER)).arrange(RIGHT, buff=0.1)
                     ).arrange(RIGHT, buff=0.5).move_to([0, -2.25, 0])
        self.reveal(leg, 2.0)
        eq = MathTex(r"\mathrm{Na}", "+", r"\mathrm{Cl}", r"\longrightarrow", r"\mathrm{Na^+Cl^-}", font_size=44, color=WHITE)
        eq[0].set_color(AMBER); eq[2].set_color(GREEN); eq[4].set_color(WHITE)
        eq.move_to([0, -3.05, 0])
        self.reveal(eq, T_PULL + PULL + 0.2)
