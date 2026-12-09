import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template import *

NODES = {"A": (-3.2, 0.45), "B": (-1.9, 2.15), "C": (-1.8, -1.35), "D": (-0.45, 0.6), "E": (0.65, 2.2),
         "F": (0.75, -1.3), "G": (2.0, 0.75), "H": (2.35, -1.55), "I": (3.3, 0.35)}
P = {k: np.array([x, y, 0]) for k, (x, y) in NODES.items()}
EDGES = [("A", "B", 4), ("A", "C", 3), ("A", "D", 7), ("B", "D", 2), ("B", "E", 6), ("C", "D", 5), ("C", "F", 6),
         ("D", "E", 3), ("D", "F", 4), ("D", "G", 6), ("E", "G", 3), ("F", "G", 2), ("F", "H", 5),
         ("G", "I", 3), ("H", "I", 2)]
START, GOAL = "A", "I"
NR = 0.25
T_ALG, STEP = 4.0, 1.1
D = 18.5

# ---- run Dijkstra, recording every step ----
adj = {k: [] for k in NODES}
for a, b, w in EDGES:
    adj[a].append((b, w)); adj[b].append((a, w))
dist = {k: np.inf for k in NODES}; dist[START] = 0; prev = {}
done = set(); STEPS = []            # (node, [(nbr, newdist or None)], dist snapshot after)
while len(done) < len(NODES):
    u = min((k for k in NODES if k not in done), key=lambda k: (dist[k], k))
    done.add(u); rel = []
    for v, w in adj[u]:
        if v in done: continue
        if dist[u] + w < dist[v]:
            dist[v] = dist[u] + w; prev[v] = u; rel.append((v, True))
        else:
            rel.append((v, False))
    STEPS.append((u, rel, dict(dist), set(done)))
PATH = [GOAL]
while PATH[-1] != START: PATH.append(prev[PATH[-1]])
PATH = PATH[::-1]
PATH_E = {frozenset(e) for e in zip(PATH, PATH[1:])}
T_PATH = T_ALG + len(STEPS) * STEP + 0.3


def state(t):
    s = int(np.floor((t - T_ALG) / STEP))
    ph = (t - T_ALG) / STEP - s
    return s, ph


def fmt(d): return "∞" if np.isinf(d) else str(int(d))


class P086Dijkstra(WonderLoop):
    SUBJECT = "Computer Science"
    TOPIC = "Shortest Path"
    DURATION = D
    HOOK = ("How does your maps app find the fastest route among millions of roads? A 1956 idea by Edsger "
            "Dijkstra: always settle the closest place you haven't finished yet. Watch it find the route.")

    def build(self):
        t = self.t

        def edges():
            tt = t.get_value(); fk = self.kf(); s, ph = state(tt); g = VGroup()
            kp = stage(tt, T_PATH, 0.8)
            for i, (a, b, w) in enumerate(EDGES):
                ea = stage(tt, 1.2 + i * 0.07, 0.5)
                if ea < 1e-3: continue
                u, v = P[a], P[b]; dvec = (v - u) / np.linalg.norm(v - u)
                p0, p1 = u + dvec * NR, v - dvec * NR
                col, sw, op = WHITE, 2, 0.35
                if 0 <= s < len(STEPS) and 0.15 < ph < 0.9:
                    node, rel, _, _ = STEPS[s]
                    for nb, _imp in rel:
                        if {a, b} == {node, nb}: col, sw, op = AMBER, 4, 1.0
                if frozenset((a, b)) in PATH_E and kp > 0:
                    col = interpolate_color(ManimColor(col), ManimColor(GREEN), kp); sw = sw + (6 - sw) * kp; op = op + (1 - op) * kp
                ln = Line(p0, p0 + (p1 - p0) * ea, stroke_color=col, stroke_width=sw, stroke_opacity=op * fk)
                if frozenset((a, b)) in PATH_E and kp > 0:
                    g.add(ln.copy().set_stroke(GREEN, 16, opacity=0.15 * kp * fk))
                g.add(ln)
            return g
        self.add(always_redraw(edges))

        wl = VGroup()
        for i, (a, b, w) in enumerate(EDGES):
            mid = (P[a] + P[b]) / 2
            wl.add(VGroup(Circle(0.14, stroke_width=0).set_fill(BLACK, 1).move_to(mid), T(str(w), size=13, opacity=0.7).move_to(mid)))
        self.reveal(wl, 2.4, 0.8)

        def nodes():
            tt = t.get_value(); fk = self.kf(); s, ph = state(tt); g = VGroup()
            settled = STEPS[min(s, len(STEPS)) - 1][3] if s >= 1 else set()
            if s >= len(STEPS): settled = set(NODES)
            cur = STEPS[s][0] if 0 <= s < len(STEPS) else None
            kp = stage(tt, T_PATH, 0.8)
            for j, (k, p) in enumerate(P.items()):
                a = stage(tt, 0.4 + j * 0.11, 0.5)
                if a < 1e-3: continue
                c = WHITE; fill = 0
                if k in settled: c, fill = CYAN, 0.25
                if k == cur and ph > 0.05: c, fill = AMBER, 0.35
                if k in PATH and kp > 0: c = interpolate_color(ManimColor(c), ManimColor(GREEN), kp); fill = 0.3
                ring = Circle(NR, stroke_color=c, stroke_width=3).set_fill(c, fill).move_to(p)
                ring.set_stroke(opacity=a * fk); ring.set_fill(opacity=fill * a * fk)
                g.add(Circle(NR, stroke_width=0).set_fill(BLACK, a * fk).move_to(p), ring,
                      T(k, size=15, weight=MEDIUM).move_to(p).set_opacity(a * fk))
            return g
        self.add(always_redraw(nodes))

        def dists():
            tt = t.get_value(); fk = self.k(3.2); s, ph = state(tt); g = VGroup()
            if s < 0: dd = {k: (0 if k == START else np.inf) for k in NODES}
            elif s >= len(STEPS): dd = STEPS[-1][2]
            else:
                dd = STEPS[s - 1][2] if s >= 1 else {k: (0 if k == START else np.inf) for k in NODES}
                if ph > 0.55: dd = STEPS[s][2]
            for k, p in P.items():
                just = 0 <= s < len(STEPS) and any(nb == k and imp for nb, imp in STEPS[s][1]) and 0.55 < ph < 1
                col = GREEN if (s >= len(STEPS) and k in PATH) else (AMBER if just else WHITE)
                off = UP * 0.43 if p[1] < 1.9 else DOWN * 0.45
                g.add(T(fmt(dd[k]), size=17 if just else 15, color=col, weight=MEDIUM, opacity=(0.95 if dd[k] < np.inf else 0.5) * fk).move_to(p + off))
            return g
        self.add(always_redraw(dists))

        self.reveal(T("start", size=14, color=GREEN).move_to(P[START] + DOWN * 0.45), 2.8)
        self.reveal(T("goal", size=14, color=GREEN).move_to(P[GOAL] + DOWN * 0.45), 2.9)
        self.reveal(T("always settle the closest unfinished stop", size=17, opacity=0.75).move_to([0, 3.07, 0]), T_ALG - 0.3)

        lg = legend((AMBER, "checking"), (CYAN, "settled"), (GREEN, "shortest route"), size=15)
        self.reveal(lg.move_to([0, -2.35, 0]), T_ALG + 0.6)
        eq = MathTex(r"d(v)", "=", r"\min\big(", r"d(v)", ",\ ", r"d(u) + w", r"\big)", font_size=36, color=WHITE)
        eq[0].set_color(CYAN); eq[5].set_color(AMBER)
        eq.move_to([0, -3.05, 0])
        self.reveal(eq, T_ALG + 2.0)

        def res():
            tt = t.get_value(); fk = self.k(T_PATH + 0.4)
            return VGroup(T("shortest A → I =", size=16, color=GREEN), Integer(int(STEPS[-1][2][GOAL]), font_size=34, color=GREEN)
                          ).arrange(RIGHT, buff=0.12).move_to([0, -3.55, 0]).set_opacity(fk)
        self.add(always_redraw(res))
