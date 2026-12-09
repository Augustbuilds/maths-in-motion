import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template2 import *
from collections import deque

N = 40; RC = np.array([-1.25, -0.4]); RR = 2.1
POS = [RC + RR * np.array([np.cos(np.pi / 2 - 2 * np.pi * i / N), np.sin(np.pi / 2 - 2 * np.pi * i / N)]) for i in range(N)]
BASE = sorted({tuple(sorted((i, (i + d) % N))) for i in range(N) for d in (1, 2)})
SHORT = [(17, 38), (5, 22), (11, 30), (0, 9), (22, 31)]
ST = [5.6, 6.7, 7.8, 8.9, 10.0]
A_, B_ = 0, 20


def edges(t):
    return BASE + [e for e, s in zip(SHORT, ST) if t >= s]


def bfs(E, s):
    adj = {i: [] for i in range(N)}
    for a, b in E:
        adj[a].append(b); adj[b].append(a)
    D = {s: 0}; P = {s: None}; q = deque([s])
    while q:
        u = q.popleft()
        for v in sorted(adj[u]):
            if v not in D:
                D[v] = D[u] + 1; P[v] = u; q.append(v)
    return D, P


def stats(E):
    D, P = bfs(E, A_)
    path = [B_]
    while P[path[-1]] is not None:
        path.append(P[path[-1]])
    avg = np.mean([d for s in range(N) for k, d in bfs(E, s)[0].items() if k != s])
    return D[B_], path[::-1], avg


CACHE = {}


def stats_t(t):
    k = sum(t >= s for s in ST)
    if k not in CACHE:
        CACHE[k] = stats(edges(t))
    return CACHE[k]


class P226SixDegrees(WonderLoop2):
    SUBJECT = "Maths"
    TOPIC = "Six Degrees of Separation"
    HOOK = ("You're only about six handshakes from almost anyone on Earth. If everyone knew only their neighbours, a "
            "stranger across the world would be hundreds of steps away. But a few people know someone far away, and "
            "those rare long links act like shortcuts, collapsing the distance between everyone.")
    CAPS = [("if people only knew their neighbours…", WHITE, 0.3, 5.3),
            ("add a few friends who live far away…", GREEN, 5.4, 11.2),
            ("…and every stranger is just a few steps away", AMBER, 11.3, 99)]
    FACTS = [("Stanley Milgram's 1967 letter experiment found about six steps", WHITE),
             ("a 2016 study of Facebook found about 3.5 steps", CYAN),
             ("mathematicians call this a 'small world' network", AMBER)]

    def build(self):
        t = self.t

        def scene():
            tt = t.get_value(); g = VGroup(); a = stage(tt, 0.1, 0.5)
            for i, j in BASE:
                g.add(Line([*POS[i], 0], [*POS[j], 0], stroke_color=WHITE, stroke_width=1.6, stroke_opacity=0.35 * a))
            for (i, j), s in zip(SHORT, ST):
                k = stage(tt, s, 0.6)
                if k > 1e-3:
                    p, q = POS[i], POS[j]
                    m = p + (q - p) * k
                    g.add(Line([*p, 0], [*m, 0], stroke_color=GREEN, stroke_width=3.5))
            d, path, avg = stats_t(tt)
            kp = stage(tt, 1.0, 0.6)
            for u, v in zip(path, path[1:]):
                g.add(Line([*POS[u], 0], [*POS[v], 0], stroke_color=AMBER, stroke_width=7, stroke_opacity=0.9 * kp))
            for i, p in enumerate(POS):
                col = AMBER if i == A_ else (PINK if i == B_ else (AMBER if i in path else WHITE))
                g.add(Dot([*p, 0], radius=0.11 if i in (A_, B_) else 0.075, color=col).set_opacity(a))
            g.add(fo(L("you", 17, AMBER, BOLD).move_to([*(POS[A_] + np.array([0, 0.32])), 0]), a))
            g.add(fo(L("a stranger", 17, PINK, BOLD).move_to([*(POS[B_] + np.array([0, -0.32])), 0]), a))
            g.add(fo(VGroup(L("steps from you", 15, WHITE), L("to the stranger", 15, WHITE), L(str(d), 40, AMBER, BOLD)).arrange(DOWN, buff=0.06).move_to([2.85, 1.2, 0]), kp))
            g.add(fo(VGroup(L("average steps", 15, WHITE), L("between anyone", 15, WHITE), L(f"{avg:.1f}", 30, GREEN, BOLD)).arrange(DOWN, buff=0.06).move_to([2.85, -1.0, 0]), stage(tt, 2.0, 0.5)))
            ks = stage(tt, 5.6, 0.5)
            g.add(fo(VGroup(Line(LEFT * 0.2, RIGHT * 0.2, stroke_color=GREEN, stroke_width=4), L("long-distance friend", 14, GREEN)).arrange(RIGHT, buff=0.1).move_to([2.65, -2.4, 0]), ks))
            return g
        self.add(fast_redraw(scene))
