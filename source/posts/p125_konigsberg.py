import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template2 import *

# simplified map of old Königsberg: north bank A, south bank B, island C, eastern land D
LAND = {"A": ([-3.4, 1.3], [3.4, 2.4]), "B": ([-3.4, -2.4], [3.4, -1.3]), "D": ([1.9, -0.95], [3.4, 0.95])}
C_C, C_W, C_H = np.array([-1.1, 0.0]), 2.2, 1.15
NODE = {"A": np.array([-0.4, 1.85]), "B": np.array([-0.4, -1.85]), "C": np.array([-1.1, 0.0]), "D": np.array([2.65, 0.0])}
BR = {  # bridge endpoints
    "AC1": ([-1.75, 1.3], [-1.75, 0.5]), "AC2": ([-0.45, 1.3], [-0.45, 0.5]),
    "BC1": ([-1.75, -1.3], [-1.75, -0.5]), "BC2": ([-0.45, -1.3], [-0.45, -0.5]),
    "CD": ([0.0, 0.0], [1.9, 0.0]), "AD": ([2.65, 1.3], [2.65, 0.95]), "BD": ([2.65, -1.3], [2.65, -0.95])}
WALK = [("AC1", 0), ("BC1", 1), ("BC2", 0), ("AC2", 1), ("AD", 0), ("CD", 1)]    # (bridge, direction)
W0, WD = 0.6, 0.62
STUCK = W0 + WD * len(WALK)


def walk_state(t):
    done, pos = [], None
    prev_end = np.array([-1.1, 1.9])
    for k, (b, d) in enumerate(WALK):
        p0, p1 = (np.array(BR[b][0]), np.array(BR[b][1]))
        if d:
            p0, p1 = p1, p0
        st = W0 + k * WD
        if t < st:
            break
        u = (t - st) / WD
        if u >= 1:
            done.append(b); prev_end = p1; pos = p1; continue
        if u < 0.35:
            pos = prev_end + (p0 - prev_end) * smooth01(u / 0.35)
        else:
            pos = p0 + (p1 - p0) * smooth01((u - 0.35) / 0.65)
        break
    return done, pos


class P125Konigsberg(WonderLoop2):
    SUBJECT = "Maths"
    TOPIC = "Seven Bridges of Königsberg"
    HOOK = ("The seven bridges of Königsberg: can you walk across every bridge exactly once? People tried for years. "
            "In 1736 Euler proved it's impossible by turning the map into dots and lines, and in doing so he invented "
            "graph theory.")
    CAPS = [("can you cross all 7 bridges, each exactly once?", WHITE, 0.3, 4.9),
            ("Euler's trick (1736): land = dots, bridges = lines", AMBER, 5.0, 9.6),
            ("every dot has an odd number of lines: impossible", GREEN, 9.7, 99)]
    FACTS = [("this puzzle was the birth of graph theory", WHITE),
             ("the same maths now routes delivery vans and the internet", CYAN),
             ("the rule: a route works only with 0 or 2 odd dots", AMBER)]

    def build(self):
        t = self.t

        def scene():
            tt = t.get_value(); g = VGroup(); a = stage(tt, 0.1, 0.6)
            fm = 1 - 0.8 * stage(tt, 5.2, 1.0)          # map fades back when the graph appears
            g.add(Rectangle(width=6.8, height=2.6, stroke_width=0).set_fill(CYAN, 0.18 * a * fm).move_to([0, 0, 0]))
            for k, (lo, hi) in LAND.items():
                w, h = hi[0] - lo[0], hi[1] - lo[1]
                g.add(Rectangle(width=w, height=h, stroke_width=0).set_fill(WHITE, 0.12 * a * fm).move_to([(lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, 0]))
            g.add(Ellipse(width=C_W, height=C_H, stroke_width=0).set_fill(WHITE, 0.12 * a * fm).move_to([*C_C, 0]))
            done, pos = walk_state(tt)
            stuck = stage(tt, STUCK + 0.1, 0.4) * (1 - stage(tt, 5.2, 0.5))
            for b, (p0, p1) in BR.items():
                col = GREEN if b in done else (PINK if (b == "BD" and stuck > 0.5) else AMBER)
                g.add(Line([*p0, 0], [*p1, 0], stroke_color=col, stroke_width=9, stroke_opacity=a * (1 - 0.94 * stage(tt, 5.2, 1.0))))
            if pos is not None and tt < 5.4:
                g.add(Dot([*pos, 0], radius=0.12, color=WHITE).set_opacity(a * (1 - stage(tt, 5.0, 0.4))))
            if stuck > 1e-3:
                g.add(fo(L("stuck: 1 bridge left!", 20, PINK, BOLD).move_to([1.3, -0.55, 0]), stuck))
            # Euler's graph
            kg = stage(tt, 5.6, 0.8)
            if kg > 1e-3:
                def edge(p, q, bend):
                    return ArcBetweenPoints([*p, 0], [*q, 0], angle=bend, stroke_color=WHITE, stroke_width=5, stroke_opacity=kg)
                N = NODE
                g.add(edge(N["A"], N["C"], 1.0), edge(N["A"], N["C"], -1.0), edge(N["B"], N["C"], 1.0), edge(N["B"], N["C"], -1.0),
                      edge(N["C"], N["D"], 0.0001), edge(N["A"], N["D"], -0.3), edge(N["B"], N["D"], 0.3))
                deg = {"A": 3, "B": 3, "C": 5, "D": 3}
                kd = stage(tt, 10.0, 0.6)
                for k, p in N.items():
                    g.add(Circle(0.27, stroke_color=WHITE, stroke_width=3, stroke_opacity=kg).set_fill(BLACK, kg).move_to([*p, 0]))
                    g.add(fo(L(k, 22, WHITE, BOLD).move_to([*p, 0]), kg))
                    if kd > 1e-3:
                        off = np.array([0.55, 0.3]) if k != "D" else np.array([0.0, 0.55])
                        g.add(Circle(0.22, stroke_width=0).set_fill(PINK, kd).move_to([*(p + off), 0]))
                        g.add(fo(L(str(deg[k]), 20, BLACK, BOLD).move_to([*(p + off), 0]), kd))
            return g
        self.add(fast_redraw(scene))
        self.reveal(VGroup(Circle(0.16, stroke_width=0).set_fill(PINK, 1), L("= lines at each dot: 3, 3, 5, 3, all odd", 19, WHITE))
                    .arrange(RIGHT, buff=0.15).move_to([0, -2.85, 0]), 10.6)
