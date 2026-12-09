import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template import *

RAD = {"C": 0.2, "O": 0.19, "H": 0.12}
COL = {"C": WHITE, "O": PINK, "H": CYAN}
T_BREAK, T_FLY, FLY, T_BOND = 3.4, 4.2, 2.2, 6.6
D = 17.0


def v(x, y): return np.array([x, y, 0])


CH4 = v(-2.3, 1.7); O2A = v(-3.05, 0.25); O2B = v(-1.55, 0.25)
CO2 = v(2.3, 1.7); W1 = v(1.55, 0.3); W2 = v(3.05, 0.3)
h = 0.5 / np.sqrt(2)
ATOMS = [  # (kind, start, end)
    ("C", CH4, CO2),
    ("H", CH4 + v(-h, h), W1 + v(-0.42, -0.32)), ("H", CH4 + v(h, h), W1 + v(0.42, -0.32)),
    ("H", CH4 + v(-h, -h), W2 + v(-0.42, -0.32)), ("H", CH4 + v(h, -h), W2 + v(0.42, -0.32)),
    ("O", O2A + v(-0.27, 0), CO2 + v(-0.6, 0)), ("O", O2A + v(0.27, 0), CO2 + v(0.6, 0)),
    ("O", O2B + v(-0.27, 0), W1), ("O", O2B + v(0.27, 0), W2),
]
BONDS_IN = [(0, 1), (0, 2), (0, 3), (0, 4), (5, 6), (7, 8)]
BONDS_OUT = [(0, 5), (0, 6), (7, 1), (7, 2), (8, 3), (8, 4)]


def apos(i, t):
    k, s, e = ATOMS[i]
    a = smooth01((t - T_FLY - 0.08 * i) / FLY)
    shake = 0.04 * np.sin(40 * t + i) * stage(t, T_BREAK, 0.3) * (1 - a) * (1 if a < 1 else 0)
    lift = UP * 0.55 * np.sin(PI * a) * (1 if i % 2 else -1)
    return s * (1 - a) + e * a + lift + np.array([shake, shake * 0.7, 0])


class P020Combustion(WonderLoop):
    SUBJECT = "Chemistry"
    TOPIC = "Combustion"
    DURATION = D
    HOOK = ("When gas burns on your stove, nothing disappears. Every atom survives; the atoms just swap "
            "partners. 1 carbon, 4 hydrogen and 4 oxygen go in, and the same 9 atoms come out.")

    def build(self):
        t = self.t

        def molecules():
            tt = t.get_value(); f = self.kf(); g = VGroup()
            broken = 1 - stage(tt, T_BREAK, 0.5)
            formed = stage(tt, T_BOND, 0.6)
            for (i, j) in BONDS_IN:
                a = (stage(tt, 0.3, 0.5) if i == 0 else stage(tt, 1.0, 0.5)) * broken * f
                if a > 1e-3:
                    g.add(Line(apos(i, tt), apos(j, tt), stroke_color=WHITE, stroke_width=6, stroke_opacity=0.5 * a))
            for (i, j) in BONDS_OUT:
                if formed > 1e-3:
                    g.add(Line(apos(i, tt), apos(j, tt), stroke_color=WHITE, stroke_width=6, stroke_opacity=0.5 * formed * f))
            for i, (k, s, e) in enumerate(ATOMS):
                a = (stage(tt, 0.3, 0.5) if i < 5 else stage(tt, 1.0, 0.5)) * f
                if a < 1e-3: continue
                p = apos(i, tt)
                g.add(Dot(p, radius=RAD[k], color=COL[k]).set_opacity(a))
            return g

        def flash():
            tt = t.get_value(); f = self.kf()
            a = stage(tt, T_BOND, 0.3) * (1 - stage(tt, T_BOND + 0.5, 1.4))
            if a < 1e-3: return VGroup()
            g = VGroup()
            for c in (CO2, W1, W2):
                g.add(Dot(c, radius=0.9, color=AMBER).set_opacity(0.22 * a * f), Dot(c, radius=0.5, color=AMBER).set_opacity(0.25 * a * f))
            return g
        self.add(always_redraw(flash), always_redraw(molecules))

        arrow = Arrow(v(-0.55, 0.95), v(0.55, 0.95), buff=0, stroke_width=4, color=WHITE, max_tip_length_to_length_ratio=0.25)
        self.draw(arrow, 1.6, 0.5)
        self.reveal(T("burn", size=15, color=AMBER).move_to(v(0, 1.25)), 1.8)

        def lab(s, pos, st, col=WHITE):
            self.reveal(MathTex(s, font_size=32, color=col).move_to(pos), st)
        lab(r"\mathrm{CH_4}", CH4 + v(0, -0.75), 0.8)
        lab(r"\mathrm{O_2}", O2A + v(0, -0.5), 1.4); lab(r"\mathrm{O_2}", O2B + v(0, -0.5), 1.4)
        lab(r"\mathrm{CO_2}", CO2 + v(0, -0.55), T_BOND + 0.4)
        lab(r"\mathrm{H_2O}", W1 + v(0, -0.8), T_BOND + 0.4); lab(r"\mathrm{H_2O}", W2 + v(0, -0.8), T_BOND + 0.4)
        self.reveal(T("methane + oxygen", size=16, opacity=0.6).move_to(v(-2.3, -1.15)), 1.8)
        self.reveal(T("carbon dioxide + water", size=16, opacity=0.6).move_to(v(2.3, -1.15)), T_BOND + 0.6)

        def cap():
            tt = t.get_value(); f = self.kf()
            msgs = [(T_BREAK, T_FLY + 0.8, "bonds break"), (T_FLY + 0.8, T_BOND, "atoms swap partners"),
                    (T_BOND, D, "new bonds form, releasing heat and light")]
            g = VGroup()
            for a, b, m in msgs:
                o = stage(tt, a, 0.4) * (1 - stage(tt, b, 0.3))
                g.add(T(m, size=18, opacity=0.8, color=AMBER if "heat" in m else WHITE).move_to(v(0, 3.05)).set_opacity(0.85 * o * f))
            return g
        self.add(always_redraw(cap))

        # atom count
        rows = VGroup()
        for k, n, c in (("C", 1, WHITE), ("H", 4, CYAN), ("O", 4, PINK)):
            rows.add(VGroup(Dot(radius=RAD[k] * 0.7, color=c), MathTex(rf"{n} \rightarrow {n}", font_size=30, color=c)).arrange(RIGHT, buff=0.15))
        rows.arrange(RIGHT, buff=0.7).move_to(v(0, -1.85))
        self.reveal(rows, T_BOND + 1.2)
        self.reveal(T("atoms in = atoms out", size=17, color=GREEN, weight=MEDIUM).move_to(v(0, -2.3)), T_BOND + 1.6)
        eq = MathTex(r"\mathrm{CH_4}", "+", r"2\,\mathrm{O_2}", r"\longrightarrow", r"\mathrm{CO_2}", "+", r"2\,\mathrm{H_2O}",
                     font_size=40, color=WHITE)
        eq[2].set_color(PINK); eq[6].set_color(CYAN)
        eq.move_to(v(0, -3.1))
        self.reveal(eq, T_BOND + 2.2)
