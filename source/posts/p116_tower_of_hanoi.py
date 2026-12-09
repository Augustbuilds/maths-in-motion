import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template2 import *

PX = [-2.2, 0.0, 2.2]; BASE = -0.95; DH = 0.3; LIFT = 1.75
WID = [1.55, 1.25, 0.95, 0.65]; COLS = [PINK, AMBER, GREEN, CYAN]
M0, MD = 1.0, 0.72                       # first solve: 15 moves
R0 = 12.6                                # second solve (back to the left), keeps things moving


def hanoi(n, a, c, b, out):
    if n == 0:
        return
    hanoi(n - 1, a, b, c, out); out.append((a, c)); hanoi(n - 1, b, c, a, out)


MOVES = []; hanoi(4, 0, 2, 1, MOVES)
BACK = []; hanoi(4, 2, 0, 1, BACK)
SCHED = [(M0 + i * MD, m) for i, m in enumerate(MOVES)] + [(R0 + i * MD, m) for i, m in enumerate(BACK)]


def config(t):
    """pegs (lists of disk ids bottom->top), moving disk (id, from, to, u) or None, moves done in this solve"""
    pegs = [[0, 1, 2, 3], [], []]; mv = None; done = 0
    for k, (st, (a, b)) in enumerate(SCHED):
        if t < st:
            break
        u = (t - st) / (MD * 0.9)
        d = pegs[a].pop()
        if u >= 1:
            pegs[b].append(d); done = k + 1
        else:
            mv = (d, a, b, u); break
    solve_n = done if done <= 15 else done - 15
    return pegs, mv, solve_n


def disk(d, x, y, a):
    return RoundedRectangle(corner_radius=0.1, width=WID[d], height=DH * 0.9, stroke_width=0).set_fill(COLS[d], a).move_to([x, y, 0])


class P116TowerOfHanoi(WonderLoop2):
    SUBJECT = "Maths"
    TOPIC = "Tower of Hanoi"
    HOOK = ("The Tower of Hanoi: move the whole stack to another peg, one disk at a time, never putting a bigger disk on "
            "a smaller one. 4 disks take 15 moves. Every extra disk doubles the work: 64 disks would take 585 billion "
            "years at one move a second.")
    CAPS = [("move the stack to the right, one disk at a time", WHITE, 0.3, 5.0),
            ("never put a bigger disk on a smaller one", PINK, 5.1, 12.0),
            ("n disks need 2ⁿ − 1 moves", GREEN, 12.1, 99)]
    FACTS = [("legend: monks are moving 64 golden disks right now", AMBER),
             ("it's a classic first lesson in recursion for programmers", CYAN),
             ("each extra disk doubles the moves, plus one", WHITE)]

    def build(self):
        t = self.t
        self.reveal(Line([-3.4, BASE, 0], [3.4, BASE, 0], stroke_color=WHITE, stroke_width=5, stroke_opacity=0.7), 0.1)
        for x in PX:
            self.reveal(Line([x, BASE, 0], [x, BASE + 1.5, 0], stroke_color=WHITE, stroke_width=6, stroke_opacity=0.6), 0.1)

        def scene():
            tt = t.get_value(); g = VGroup(); a = stage(tt, 0.2, 0.6)
            pegs, mv, n = config(tt)
            for p, stack in enumerate(pegs):
                for h, d in enumerate(stack):
                    g.add(disk(d, PX[p], BASE + DH * (h + 0.5), a))
            if mv:
                d, s, e, u = mv
                ys = BASE + DH * (len(pegs[s]) + 0.5); ye = BASE + DH * (len(pegs[e]) + 0.5)
                if u < 0.3:
                    x, y = PX[s], ys + (LIFT - ys) * smooth01(u / 0.3)
                elif u < 0.7:
                    x, y = PX[s] + (PX[e] - PX[s]) * smooth01((u - 0.3) / 0.4), LIFT
                else:
                    x, y = PX[e], LIFT + (ye - LIFT) * smooth01((u - 0.7) / 0.3)
                g.add(disk(d, x, y, a))
            kc = stage(tt, 0.8, 0.5)
            g.add(fo(VGroup(L("moves", 19, WHITE), L(str(n), 34, AMBER, BOLD)).arrange(RIGHT, buff=0.25).move_to([0, 2.45, 0]), kc))
            return g
        self.add(fast_redraw(scene))

        def row(label, vals, y, col):
            g = VGroup(L(label, 19, WHITE).move_to([-2.85, y, 0]))
            xs = [-1.8, -1.05, -0.3, 0.45, 2.0]
            for x, v in zip(xs, vals):
                g.add(L(v, 22, col, BOLD).move_to([x, y, 0]))
            g.add(L("…", 22, WHITE).move_to([1.15, y, 0]))
            return g
        self.reveal(row("disks", ["1", "2", "3", "4", "64"], -1.6, WHITE), 12.4)
        self.reveal(row("moves", ["1", "3", "7", "15", "1.8×10¹⁹"], -2.15, AMBER), 13.0)
        self.reveal(L("64 disks at 1 move a second: 585 billion years", 19, GREEN).move_to([0, -2.8, 0]), 13.8)
