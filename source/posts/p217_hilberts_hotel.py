import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template2 import *

NR = 12; RW = 0.58; X0 = -(NR - 1) * RW / 2 - 0.22; RY = 0.35
T1, T2 = 5.6, 12.0                 # shift by one, then double


def rx(n):                         # centre of room n (1-based)
    return X0 + (n - 1) * RW


def guest_pos(n, t):
    """where the guest who started in room n is at time t (room number, may be fractional)."""
    a = smooth01((t - T1) / 1.8)
    r = n + a
    b = smooth01((t - T2) / 2.4)
    return r + (2 * (n + 1) - (n + 1)) * b


def person(x, y, col, op=1.0):
    return _person(x, y, col, op).scale(1.3)


def _person(x, y, col, op=1.0):
    return VGroup(Circle(0.09, stroke_width=0).set_fill(col, op).move_to([x, y + 0.2, 0]),
                  RoundedRectangle(corner_radius=0.06, width=0.2, height=0.24, stroke_width=0).set_fill(col, op).move_to([x, y - 0.02, 0]))


class P217HilbertsHotel(WonderLoop2):
    SUBJECT = "Maths"
    TOPIC = "Hilbert's Hotel"
    HOOK = ("Picture a hotel with infinitely many rooms, every one taken. A new guest arrives, and there's room: everyone "
            "moves from room n to room n+1, freeing room 1. Then a bus with infinitely many guests pulls up. Easy: move "
            "everyone to room 2n, and every odd room is free. Infinity doesn't behave like a big number.")
    CAPS = [("infinitely many rooms, and every one is full", WHITE, 0.3, 5.3),
            ("one new guest? everyone moves up one room", AMBER, 5.4, 11.7),
            ("infinitely many new guests? move to room 2n", PINK, 11.8, 99)]
    FACTS = [("David Hilbert dreamed up this hotel in 1924", WHITE),
             ("∞ + 1 = ∞, and ∞ + ∞ = ∞ too", AMBER),
             ("some infinities are bigger: there are more real numbers", CYAN)]

    def build(self):
        t = self.t
        rooms = VGroup()
        for n in range(1, NR + 1):
            rooms.add(Rectangle(width=RW - 0.06, height=1.15, stroke_color=WHITE, stroke_width=2.5).move_to([rx(n), RY, 0]))
            rooms.add(L(str(n), 16, WHITE).move_to([rx(n), RY - 0.8, 0]))
        rooms.add(L("…", 30, WHITE).move_to([rx(NR) + 0.48, RY, 0]))
        rooms.add(L("rooms go on forever →", 15, WHITE).move_to([rx(NR) - 1.0, RY + 1.3, 0]))
        self.reveal(rooms, 0.1)

        def scene():
            tt = t.get_value(); g = VGroup(); a = stage(tt, 0.3, 0.6)
            # original guests (white), the single newcomer (amber) and the bus load (pink)
            for n in range(1, 25):
                r = guest_pos(n, tt)
                x = rx(r)
                if x > rx(NR) + 0.3:
                    continue
                g.add(person(x, RY - 0.12, WHITE, a * min(1, (rx(NR) + 0.3 - x) / 0.3)))
            # newcomer: arrives at room 1 after the shift, then moves to room 2 in the doubling
            kn = stage(tt, T1 + 1.6, 0.5)
            if kn > 1e-3:
                r = 1 + smooth01((tt - T2) / 2.4)
                xin = rx(1) - 1.2 * (1 - kn)
                g.add(person(rx(r) if tt >= T2 else xin, RY - 0.12, AMBER, kn))
            # the bus guests fill the odd rooms
            kb = stage(tt, T2 + 2.4, 0.4)
            if kb > 1e-3:
                for j in range(NR // 2):
                    kk = stage(tt, T2 + 2.5 + 0.35 * j, 0.4)
                    if kk > 1e-3:
                        g.add(person(rx(2 * j + 1), RY - 0.12 + 0.6 * (1 - kk), PINK, kk))
            # arrows showing the move
            for n in range(1, 8):
                k1 = stage(tt, T1 - 0.3, 0.3) * (1 - stage(tt, T1 + 2.0, 0.4))
                if k1 > 1e-3 and n < NR:
                    g.add(ArcBetweenPoints([rx(n), RY + 0.7, 0], [rx(n + 1), RY + 0.7, 0], angle=-1.4, stroke_width=3, color=AMBER).set_stroke(opacity=k1))
            for n in range(1, 6):
                k2 = stage(tt, T2 - 0.3, 0.3) * (1 - stage(tt, T2 + 2.6, 0.4))
                if k2 > 1e-3:
                    g.add(ArcBetweenPoints([rx(n + 1), RY + 0.7, 0], [rx(2 * (n + 1)), RY + 0.7, 0], angle=-1.0, stroke_width=3, color=PINK).set_stroke(opacity=k2))
            # rule readouts
            g.add(fo(VGroup(L("room", 20, WHITE), M(r"n \rightarrow n+1", 36, AMBER)).arrange(RIGHT, buff=0.2).move_to([-1.6, -1.25, 0]), stage(tt, T1 - 0.4, 0.5)))
            g.add(fo(VGroup(L("room", 20, WHITE), M(r"n \rightarrow 2n", 36, PINK)).arrange(RIGHT, buff=0.2).move_to([1.7, -1.25, 0]), stage(tt, T2 - 0.4, 0.5)))
            kbus = stage(tt, T2 + 0.6, 0.5)
            if kbus > 1e-3:
                bx = -2.4
                g.add(fo(VGroup(RoundedRectangle(corner_radius=0.12, width=2.2, height=0.62, stroke_color=PINK, stroke_width=3).set_fill(PINK, 0.12),
                                L("bus: ∞ new guests", 16, PINK, BOLD)).move_to([bx, -2.25, 0]), kbus))
                g.add(fo(VGroup(L("odd rooms", 16, WHITE), L("1, 3, 5, 7 …", 18, PINK, BOLD), L("now free", 16, WHITE)).arrange(RIGHT, buff=0.15).move_to([1.55, -2.25, 0]), stage(tt, T2 + 1.8, 0.5)))
            g.add(fo(VGroup(L("guests", 15, WHITE), L("∞", 26, WHITE, BOLD)).arrange(RIGHT, buff=0.12).move_to([-2.9, 1.65, 0]), a))
            return g
        self.add(fast_redraw(scene))
