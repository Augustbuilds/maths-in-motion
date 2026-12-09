import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template import *

A, E = 2.6, 0.62
B = A * np.sqrt(1 - E ** 2)
CE = np.array([0.35, 0.75, 0])
F = CE + LEFT * A * E           # Sun at the left focus
PER = 8.0
T_ORB = 2.6
DT_SWEEP = PER / 8
COLS = [CYAN, PINK, AMBER, GREEN]
D = 19.0


def kepler(Mean):
    Ea = Mean
    for _ in range(12): Ea = Ea - (Ea - E * np.sin(Ea) - Mean) / (1 - E * np.cos(Ea))
    return Ea


def pos(t):
    M = TAU * (t - T_ORB) / PER + PI      # start at aphelion (slow side, right)
    Ea = kepler(M)
    return CE + np.array([A * np.cos(Ea), B * np.sin(Ea), 0])


class P053Kepler(WonderLoop):
    SUBJECT = "Space"
    TOPIC = "Kepler's Second Law"
    DURATION = D
    HOOK = ("Planets don't move at a steady speed. They race when close to the Sun and crawl when far away, "
            "yet the line to the Sun sweeps out exactly equal areas in equal times.")

    def build(self):
        t = self.t
        orbit = Ellipse(width=2 * A, height=2 * B, stroke_color=WHITE, stroke_width=2, stroke_opacity=0.45).move_to(CE)
        self.draw(orbit, 0.3, 1.0)
        self.reveal(VGroup(Dot(F, radius=0.42, color=AMBER).set_opacity(0.18), Dot(F, radius=0.22, color=AMBER)), 0.8)
        self.reveal(T("Sun", size=15, color=AMBER).move_to(F + DOWN * 0.45), 1.0)

        def sweeps():
            tt = t.get_value(); fk = self.kf(); g = VGroup()
            if tt < T_ORB: return g
            k_done = int((tt - T_ORB) / DT_SWEEP)
            for k in range(min(k_done + 1, 8)):
                t0 = T_ORB + k * DT_SWEEP; t1 = min(tt, t0 + DT_SWEEP)
                if k % 2 == 1: continue                    # every other slice, so they read clearly
                ts = np.linspace(t0, t1, 40)
                pts = [F] + [pos(x) for x in ts]
                col = COLS[(k // 2) % 4]
                g.add(Polygon(*pts, stroke_width=0, fill_color=col, fill_opacity=0.55 * fk))
            return g
        self.add(always_redraw(sweeps))

        def planet():
            tt = t.get_value(); fk = self.k(1.8); p = pos(max(tt, T_ORB))
            return VGroup(Line(F, p, stroke_color=WHITE, stroke_width=2, stroke_opacity=0.6 * fk),
                          Dot(p, radius=0.12, color=CYAN).set_opacity(fk))
        self.add(always_redraw(planet))
        self.reveal(T("slow", size=16, color=PINK).move_to(CE + RIGHT * (A + 0.45)), T_ORB + 0.5)
        self.reveal(T("fast", size=16, color=GREEN).move_to(F + LEFT * (A * (1 - E) + 0.45)), T_ORB + 3.5)
        self.reveal(T("each coloured slice = the same amount of time", size=16, opacity=0.8).move_to([0, 3.05, 0]), T_ORB + 1.5)
        self.reveal(T("… and every slice has the same area", size=17, color=GREEN, weight=MEDIUM).move_to([0, -1.75, 0]), T_ORB + PER + 0.3)
        eq = MathTex(r"\frac{dA}{dt}", "=", r"\text{constant}", font_size=42, color=WHITE)
        eq[0].set_color(GREEN)
        eq.move_to([0, -2.75, 0])
        self.reveal(eq, T_ORB + PER + 0.8)
