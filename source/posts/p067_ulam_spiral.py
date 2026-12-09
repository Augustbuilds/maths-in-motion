import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template import *

C0 = np.array([0, 0.65])
N_BIG = 151 * 151
T_SMALL, T_BIG, BIG = 0.5, 7.5, 6.5
D = 19.0


def spiral(n):
    pos = np.zeros((n, 2), int); x = y = 0; dx, dy = 1, 0; step = 1; k = 1; i = 1
    while i < n:
        for _ in range(2):
            for _ in range(step):
                if i >= n: break
                x += dx; y += dy; pos[i] = (x, y); i += 1
            dx, dy = -dy, dx
        step += 1
    return pos


POS = spiral(N_BIG)
sieve = np.ones(N_BIG + 1, bool); sieve[:2] = False
for p in range(2, int(N_BIG ** 0.5) + 1):
    if sieve[p]: sieve[p * p::p] = False
PRIME = sieve[1:N_BIG + 1]       # index i -> number i+1


class P067UlamSpiral(WonderLoop):
    SUBJECT = "Maths"
    TOPIC = "Ulam Spiral"
    DURATION = D
    HOOK = ("Write the numbers in a spiral and light up only the primes. Instead of random noise, they line up "
            "along diagonals. A mathematician doodled this in a boring meeting in 1963, and it's still a mystery.")

    def build(self):
        t = self.t
        CS = 0.5
        n_small = 49

        def small():
            tt = t.get_value(); fk = self.kf() * (1 - stage(tt, T_BIG - 0.3, 0.8)); g = VGroup()
            if fk < 1e-3: return g
            k = int(np.clip((tt - T_SMALL) / 4.5, 0, 1) * n_small)
            pts = [np.array([C0[0] + POS[i, 0] * CS, C0[1] + POS[i, 1] * CS, 0]) for i in range(max(k, 1))]
            if k > 1: g.add(VMobject(stroke_color=WHITE, stroke_width=1.5, stroke_opacity=0.35 * fk).set_points_as_corners(pts))
            for i in range(k):
                pr = PRIME[i]
                if pr: g.add(Square(CS * 0.8, stroke_width=0, fill_color=GREEN, fill_opacity=0.3 * fk).move_to(pts[i]))
                g.add(Text(str(i + 1), font=FONT, font_size=15, color=GREEN if pr else WHITE, weight=MEDIUM).move_to(pts[i]).set_opacity(fk * (1 if pr else 0.45)))
            return g
        self.add(always_redraw(small))

        def big():
            tt = t.get_value(); fk = self.kf()
            a = smooth01((tt - T_BIG) / BIG)
            if a <= 0: return Group()
            n = int(49 + a * (N_BIG - 49))
            idx = np.where(PRIME[:n])[0]
            cell = 5.4 / 151
            P = np.column_stack([C0[0] + POS[idx, 0] * cell, C0[1] + POS[idx, 1] * cell])
            return Group(raster(P, np.tile(rgba(GREEN, int(255 * fk)), (len(P), 1)), (-2.75, 2.75), (C0[1] - 2.75, C0[1] + 2.75), dot=3))
        self.add(redraw_group(big))

        def cap():
            tt = t.get_value(); fk = self.kf()
            a = stage(tt, 1.0, 0.4) * (1 - stage(tt, T_BIG, 0.4)); b = stage(tt, T_BIG + 2.0, 0.5)
            return VGroup(T("numbers in a spiral · primes lit green", size=16, opacity=0.8).move_to([0, 3.3, 0]).set_opacity(0.8 * a * fk),
                          T("22,801 numbers: primes crowd onto diagonals", size=16, color=GREEN).move_to([0, 3.3, 0]).set_opacity(b * fk))
        self.add(always_redraw(cap))
        self.reveal(T("why? nobody has fully explained it", size=16, opacity=0.65).move_to([0, -2.55, 0]), T_BIG + BIG)
        self.reveal(T("Stanisław Ulam · 1963", size=15, color=AMBER).move_to([0, -3.15, 0]), T_BIG + BIG + 0.4)
