import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template2 import *

S = np.array([-3.1, -0.2]); E = np.array([1.7, -0.2]); A = np.array([-0.7, 1.55]); B = np.array([-0.7, -1.95])
NCARS = 4000


def frac(t):
    """share of drivers using the new shortcut."""
    return smooth01((t - 6.2) / 4.8)


def times(f):
    sa = 20 * (1 + f)                 # S->A and B->E: cars/100 minutes
    return sa + 45, 45 + sa, 2 * sa   # top route, bottom route, shortcut route


ROUTES = [[S, A, E], [S, B, E], [S, A, B, E]]


def along(P, u):
    seg = [np.linalg.norm(b - a) for a, b in zip(P, P[1:])]
    d = u * sum(seg)
    for (a, b), l in zip(zip(P, P[1:]), seg):
        if d <= l:
            return a + (b - a) * d / l
        d -= l
    return P[-1]


rng = np.random.default_rng(3)
PH = rng.uniform(0, 1, 90)


class P221Braess(WonderLoop2):
    SUBJECT = "Maths"
    TOPIC = "Braess's Paradox"
    HOOK = ("Add a road and traffic should get better, right? Not always. 4,000 drivers split between two routes and "
            "each trip takes 65 minutes. Open a free shortcut between them, and every driver, choosing what's fastest "
            "for themselves, piles onto it. Now everyone's trip takes 80 minutes. Removing roads has sped up real "
            "cities.")
    CAPS = [("4,000 drivers, two routes: each trip takes 65 min", WHITE, 0.3, 5.3),
            ("open a free shortcut, and drivers switch to it…", AMBER, 5.4, 11.2),
            ("…until everyone's trip takes 80 min", PINK, 11.3, 99)]
    FACTS = [("each driver picks their own fastest route", WHITE),
             ("Seoul tore down a highway and traffic flowed better", AMBER),
             ("the same maths shows up in power grids and networks", CYAN)]

    def build(self):
        t = self.t
        nodes = VGroup()
        for p, name in ((S, "start"), (E, "end"), (A, "A"), (B, "B")):
            nodes.add(Dot([*p, 0], radius=0.14, color=WHITE))
            off = {"start": [-0.05, -0.38], "end": [0.05, -0.38], "A": [0, 0.35], "B": [0, -0.35]}[name]
            nodes.add(L(name, 17, WHITE, BOLD).move_to([*(p + np.array(off)), 0]))
        self.reveal(nodes, 0.1)

        def edge_label(p, q, txt, col, side):
            m = (p + q) / 2; d = q - p; n = np.array([-d[1], d[0]]) / np.linalg.norm(d)
            return L(txt, 15, col, BOLD).move_to([*(m + n * 0.38 * side), 0])

        def scene():
            tt = t.get_value(); g = VGroup(); a = stage(tt, 0.1, 0.5)
            f = frac(tt); ks = stage(tt, 5.4, 0.6)
            n_top = 2000 * (1 - f); n_bot = 2000 * (1 - f); n_sc = 4000 * f
            flows = {("S", "A"): n_top + n_sc, ("A", "E"): n_top, ("S", "B"): n_bot, ("B", "E"): n_bot + n_sc, ("A", "B"): n_sc}
            pts = {"S": S, "E": E, "A": A, "B": B}
            for (u, v), fl in flows.items():
                if (u, v) == ("A", "B") and ks < 1e-3:
                    continue
                w = 2 + 10 * fl / 4000
                col = PINK if (u, v) in (("S", "A"), ("B", "E")) else (GREEN if (u, v) == ("A", "B") else CYAN)
                g.add(Line([*pts[u], 0], [*pts[v], 0], stroke_color=col, stroke_width=w).set_stroke(opacity=(ks if (u, v) == ("A", "B") else a) * 0.75))
            sa = 20 * (1 + f)
            g.add(fo(L(f"cars/100 = {sa:.0f} min", 15, PINK, BOLD).move_to([-2.75, 1.2, 0]), a))
            g.add(fo(L(f"cars/100 = {sa:.0f} min", 15, PINK, BOLD).move_to([1.2, -1.55, 0]), a))
            g.add(fo(edge_label(A, E, "45 min", CYAN, 1), a))
            g.add(fo(edge_label(S, B, "45 min", CYAN, -1), a))
            g.add(fo(L("shortcut: 0 min", 15, GREEN, BOLD).move_to([*(A + B) / 2 + np.array([0.95, 0]), 0]).move_to([A[0] + 0.95, (A[1] + B[1]) / 2, 0]), ks))
            # cars
            counts = [n_top, n_bot, n_sc]
            cols = [CYAN, CYAN, GREEN]
            for r, P in enumerate(ROUTES):
                nd = int(round(30 * counts[r] / 2000))
                for j in range(nd):
                    u = (PH[(j * 3 + r) % 90] + 0.09 * tt) % 1.0
                    p = along(P, u)
                    g.add(Dot([*p, 0], radius=0.055, color=WHITE).set_opacity(0.85 * a))
            # readouts
            top, bot, sc = times(f)
            avg = (1 - f) * top + f * sc
            g.add(fo(VGroup(L("every driver's trip", 15, WHITE), L(f"{avg:.0f} min", 32, GREEN if avg < 70 else (AMBER if avg < 78 else PINK), BOLD))
                     .arrange(DOWN, buff=0.06).move_to([2.95, 1.55, 0]), a))
            g.add(fo(VGroup(L("before the shortcut", 13, WHITE), L("65 min", 18, GREEN, BOLD)).arrange(DOWN, buff=0.04).move_to([2.95, 0.6, 0]), ks))
            g.add(fo(VGroup(L("on the shortcut", 15, GREEN), L(f"{n_sc:,.0f}", 22, GREEN, BOLD), L("drivers", 13, WHITE)).arrange(DOWN, buff=0.04).move_to([2.95, -1.4, 0]), ks))
            return g
        self.add(fast_redraw(scene))
