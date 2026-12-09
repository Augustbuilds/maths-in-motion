import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template import *

C0 = np.array([0, 0.6, 0])
SHELLS = [1.15, 1.9]
D = 17.0
# nucleus packing (12 nucleons, alternating proton / neutron)
NUC = [np.array([0.0, 0.0]), *[0.25 * np.array([np.cos(a), np.sin(a)]) for a in np.linspace(0, TAU, 6, endpoint=False)],
       *[0.47 * np.array([np.cos(a), np.sin(a)]) for a in np.linspace(0.3, TAU + 0.3, 5, endpoint=False)]]
KIND = ["p", "n", "p", "n", "p", "n", "p", "n", "p", "n", "p", "n"]
E_START = [2.6, 2.9, 4.0, 4.3, 4.6, 4.9]        # electron appear times
E_SHELL = [0, 0, 1, 1, 1, 1]
E_PHASE = [0, PI, 0, PI / 2, PI, 3 * PI / 2]
E_SPEED = [1.1, 1.1, 0.55, 0.55, 0.55, 0.55]     # rad/s (inner faster)


class P016Atom(WonderLoop):
    SUBJECT = "Chemistry"
    TOPIC = "The Atom"
    DURATION = D
    HOOK = ("Everything you've ever touched is built from atoms like this one. Carbon: 6 protons, 6 neutrons "
            "and 6 electrons, and it's the atom that all life is built on.")

    def build(self):
        t = self.t
        # nucleus
        for i, (pos, k) in enumerate(zip(NUC, KIND)):
            st = 0.3 + 0.1 * (i // 2) if k == "p" else 1.1 + 0.08 * (i // 2)
            col = PINK if k == "p" else WHITE
            d = VGroup(Dot(radius=0.125, color=col), Dot(radius=0.125, color=col).set_opacity(0))
            d.move_to(C0 + np.array([pos[0], pos[1], 0]))
            self.reveal(d[0], st, 0.35)

        # shells
        for r, st in zip(SHELLS, (2.0, 3.4)):
            self.draw(Circle(radius=r, stroke_color=WHITE, stroke_width=1.8, stroke_opacity=0.35).move_to(C0), st, 0.8)

        def electrons():
            tt = t.get_value(); g = VGroup()
            for s, sh, ph, w in zip(E_START, E_SHELL, E_PHASE, E_SPEED):
                f = self.k(s, 0.4)
                if f < 1e-3: continue
                a = ph + w * max(tt - 2.6, 0)
                p = C0 + SHELLS[sh] * np.array([np.cos(a), np.sin(a), 0])
                g.add(Dot(p, radius=0.2, color=CYAN).set_opacity(0.18 * f), Dot(p, radius=0.1, color=CYAN).set_opacity(f))
            return g
        self.add(always_redraw(electrons))

        self.reveal(T("2", size=17, color=CYAN, weight=MEDIUM).move_to(C0 + RIGHT * SHELLS[0] * 0.72 + UP * SHELLS[0] * 0.72 + RIGHT * 0.15), 3.1)
        self.reveal(T("4", size=17, color=CYAN, weight=MEDIUM).move_to(C0 + RIGHT * SHELLS[1] * 0.72 + UP * SHELLS[1] * 0.72 + RIGHT * 0.15), 5.2)

        leg = VGroup(
            VGroup(Dot(radius=0.09, color=PINK), T("proton  +", size=17, color=PINK)).arrange(RIGHT, buff=0.12),
            VGroup(Dot(radius=0.09, color=WHITE), T("neutron", size=17)).arrange(RIGHT, buff=0.12),
            VGroup(Dot(radius=0.07, color=CYAN), T("electron  −", size=17, color=CYAN)).arrange(RIGHT, buff=0.12),
        ).arrange(RIGHT, buff=0.55).move_to([0, -1.95, 0])
        for i, st in enumerate((0.9, 1.6, 2.9)):
            self.reveal(leg[i], st)

        sym = MathTex(r"^{12}_{\;6}\mathrm{C}", font_size=64, color=GREEN).move_to([-2.2, -2.95, 0])
        self.reveal(sym, 6.2)
        info = VGroup(T("Carbon", size=24, weight=MEDIUM, color=GREEN),
                      T("6 protons · 6 neutrons · 6 electrons", size=16, opacity=0.75)).arrange(DOWN, aligned_edge=LEFT, buff=0.08)
        info.next_to(sym, RIGHT, buff=0.35)
        self.reveal(info, 6.6)
        self.reveal(T("not to scale: a real nucleus is ~100,000× smaller", size=14, opacity=0.5).move_to([0, 3.05, 0]), 7.4)
