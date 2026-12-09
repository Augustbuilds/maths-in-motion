import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template import *

S = 0.5
ORG = np.array([-2.25, 2.62, 0])      # centre of cell "1"
PR = [(2, CYAN, 2.4), (3, PINK, 4.4), (5, AMBER, 6.2), (7, WHITE, 7.8)]
T_FINAL = 9.4
D = 18.0


def cell(n):
    i = (n - 1) % 10; j = (n - 1) // 10
    return ORG + np.array([i * S, -j * S, 0])


def killed_by(n):
    for p, c, st in PR:
        if n != p and n % p == 0:
            return p, c, st
    return None


PRIMES = [n for n in range(2, 101) if all(n % d for d in range(2, int(n ** 0.5) + 1))]


class P027Sieve(WonderLoop):
    SUBJECT = "Maths"
    TOPIC = "Sieve of Eratosthenes"
    DURATION = D
    HOOK = ("A 2,200-year-old trick to find every prime: cross out the multiples of 2, then 3, then 5, then 7. "
            "Whatever survives is prime. 25 of them below 100.")

    def build(self):
        t = self.t

        boxes = {n: Square(S * 0.92, stroke_color=WHITE, stroke_width=1.4, fill_color=GREEN, fill_opacity=0).move_to(cell(n)) for n in range(1, 101)}
        nums = {n: Text(str(n), font=FONT, font_size=17, color=WHITE, weight=MEDIUM).move_to(cell(n)) for n in range(1, 101)}
        grid = VGroup(*boxes.values(), *nums.values())

        def upd(_):
            tt = t.get_value(); fk = self.kf()
            fin = stage(tt, T_FINAL, 0.7)
            for n in range(1, 101):
                a = stage(tt, 0.3 + 0.012 * n, 0.3) * fk
                kb = killed_by(n)
                col = WHITE; fill = 0; op = 1.0
                if n == 1:
                    op = 1 - 0.75 * stage(tt, 1.9, 0.4)
                if kb:
                    p, c, st = kb
                    k = stage(tt, st + 0.35 + 0.01 * n, 0.3)
                    op = 1 - 0.8 * k
                    col = interpolate_color(ManimColor(WHITE), ManimColor(c), k)
                if n in PRIMES:
                    pc = next((c for p, c, s in PR if p == n), None)
                    hi = stage(tt, next((s for p, c, s in PR if p == n), T_FINAL), 0.4) if pc else fin
                    col = interpolate_color(ManimColor(WHITE), ManimColor(GREEN), hi)
                    fill = 0.28 * hi
                boxes[n].set_stroke(col, opacity=0.45 * a * op).set_fill(GREEN, opacity=fill * a)
                nums[n].set_color(col).set_opacity(a * op)
        grid.add_updater(upd); upd(grid)
        self.add(grid)

        leg = VGroup(*[VGroup(Square(0.16, stroke_width=0, fill_color=c, fill_opacity=0.9), T(f"multiples of {p}", size=15, color=c)).arrange(RIGHT, buff=0.08)
                       for p, c, st in PR]).arrange(RIGHT, buff=0.3).move_to([0, -2.4, 0])
        for (p, c, st), l in zip(PR, leg): self.reveal(l, st)

        def cnt():
            tt = t.get_value(); fk = self.k(T_FINAL)
            return VGroup(Integer(25, font_size=40, color=GREEN), T("primes below 100", size=18, color=GREEN, weight=MEDIUM)).arrange(RIGHT, buff=0.15) \
                .move_to([0, -3.0, 0]).set_opacity(fk)
        self.add(always_redraw(cnt))
        self.reveal(T("a prime has exactly two factors: 1 and itself", size=16, opacity=0.6).move_to([0, -3.55, 0]), T_FINAL + 0.5)
