import os, sys, itertools
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template2 import *

PHI = (1 + 5 ** 0.5) / 2


def solid(verts):
    V = np.array(verts, float); V /= np.linalg.norm(V[0])
    d = np.linalg.norm(V[:, None] - V[None], axis=2); m = d[d > 1e-6].min()
    E = [(i, j) for i, j in itertools.combinations(range(len(V)), 2) if abs(d[i, j] - m) < 1e-4]
    return V, E


pm = (1, -1)
SOLIDS = [
    ("tetrahedron", solid([(1, 1, 1), (1, -1, -1), (-1, 1, -1), (-1, -1, 1)]), 4, CYAN),
    ("cube", solid([(a, b, c) for a in pm for b in pm for c in pm]), 6, AMBER),
    ("octahedron", solid([(a, 0, 0) for a in pm] + [(0, a, 0) for a in pm] + [(0, 0, a) for a in pm]), 8, PINK),
    ("dodecahedron", solid([(a, b, c) for a in pm for b in pm for c in pm] + [(0, a / PHI, b * PHI) for a in pm for b in pm]
                           + [(a / PHI, b * PHI, 0) for a in pm for b in pm] + [(a * PHI, 0, b / PHI) for a in pm for b in pm]), 12, GREEN),
    ("icosahedron", solid([(0, a, b * PHI) for a in pm for b in pm] + [(a, b * PHI, 0) for a in pm for b in pm]
                          + [(a * PHI, 0, b) for a in pm for b in pm]), 20, WHITE)]
POS = [(-2.5, 1.45), (0, 1.45), (2.5, 1.45), (-1.3, -0.8), (1.3, -0.8)]
R = 0.72
SHOW = [0.5, 2.0, 3.5, 5.0, 6.5]


def rotm(a, b):
    ca, sa, cb, sb = np.cos(a), np.sin(a), np.cos(b), np.sin(b)
    Ry = np.array([[ca, 0, sa], [0, 1, 0], [-sa, 0, ca]]); Rx = np.array([[1, 0, 0], [0, cb, -sb], [0, sb, cb]])
    return Rx @ Ry


class P122PlatonicSolids(WonderLoop2):
    SUBJECT = "Maths"
    TOPIC = "Platonic Solids"
    HOOK = ("There are only five Platonic solids: shapes where every face is the same regular polygon and every corner looks "
            "the same. No sixth one can exist. And for every one of them, corners − edges + faces = 2.")
    CAPS = [("only 5 shapes have identical faces and corners", WHITE, 0.3, 7.9),
            ("count faces, edges and corners…", AMBER, 8.0, 10.9),
            ("corners − edges + faces = 2, every time", GREEN, 11.0, 99)]
    FACTS = [("there can never be a sixth: the angles won't fit", WHITE),
             ("game dice use all five: d4, d6, d8, d12, d20", AMBER),
             ("many viruses are shaped like an icosahedron", CYAN)]

    def build(self):
        t = self.t

        def scene():
            tt = t.get_value(); g = VGroup()
            for k, ((name, (V, E), F, col), (cx, cy), st) in enumerate(zip(SOLIDS, POS, SHOW)):
                a = stage(tt, st, 0.8)
                if a < 1e-3:
                    continue
                P = V @ rotm(0.55 * tt + k, 0.5 + 0.25 * np.sin(0.4 * tt + k)).T
                for i, j in E:
                    z = (P[i, 2] + P[j, 2]) / 2
                    op = 0.3 + 0.7 * (z + 1) / 2
                    g.add(Line([cx + R * P[i, 0], cy + R * P[i, 1], 0], [cx + R * P[j, 0], cy + R * P[j, 1], 0],
                               stroke_color=col, stroke_width=2 + 2.5 * op, stroke_opacity=a * op))
                g.add(fo(L(name, 18, col, BOLD).move_to([cx, cy - 0.98, 0]), a))
                kc = stage(tt, 8.2 + 0.3 * k, 0.5)
                if kc > 1e-3:
                    Vn, En = len(V), len(E)
                    g.add(fo(L(f"{Vn} − {En} + {F} = 2", 17, WHITE).move_to([cx, cy - 1.28, 0]), kc))
            return g
        self.add(fast_redraw(scene))
        self.reveal(L("corners − edges + faces", 17, WHITE).move_to([0, -2.55, 0]), 8.2)
        self.reveal(VGroup(L("V − E + F = 2", 26, GREEN, BOLD), L("(Euler, 1758)", 18, WHITE)).arrange(RIGHT, buff=0.25).move_to([0, -2.95, 0]), 11.2)
