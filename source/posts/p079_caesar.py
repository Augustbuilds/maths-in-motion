import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template import *

C0 = np.array([-1.3, 0.6, 0]); RO, RI = 2.25, 1.6
SHIFT = 3
MSG = "HELLO"
T_TURN, TURN = 2.6, 1.6
T_ENC, ENC_DT = 4.8, 0.9
T_BRUTE = T_ENC + len(MSG) * ENC_DT + 0.6
D = 19.0
LET = [chr(65 + i) for i in range(26)]


def enc(s): return "".join(chr((ord(c) - 65 + SHIFT) % 26 + 65) for c in s)


def inner_rot(t):
    return -TAU / 26 * SHIFT * smooth01((t - T_TURN) / TURN)


class P079Caesar(WonderLoop):
    SUBJECT = "Technology"
    TOPIC = "Encryption"
    DURATION = D
    HOOK = ("Julius Caesar hid messages by shifting every letter 3 places: HELLO becomes KHOOR. Easy to crack, "
            "only 25 keys to try. Your phone uses keys with more combinations than atoms in the universe.")

    def build(self):
        t = self.t
        self.draw(Circle(radius=RO + 0.3, stroke_color=WHITE, stroke_width=2, stroke_opacity=0.4).move_to(C0), 0.3, 0.8)
        self.draw(Circle(radius=RI + 0.3, stroke_color=CYAN, stroke_width=2, stroke_opacity=0.4).move_to(C0), 0.6, 0.8)
        outer = VGroup(*[T(c, size=18, weight=MEDIUM).move_to(C0 + (RO) * np.array([np.sin(TAU * i / 26), np.cos(TAU * i / 26), 0])) for i, c in enumerate(LET)])
        self.reveal(outer, 0.8)

        def inner():
            tt = t.get_value(); fk = self.k(1.2); r = inner_rot(tt); g = VGroup()
            for i, c in enumerate(LET):
                a = TAU * i / 26 - r
                g.add(T(c, size=17, color=CYAN, weight=MEDIUM).move_to(C0 + RI * np.array([np.sin(a), np.cos(a), 0])).set_opacity(fk))
            return g
        self.add(always_redraw(inner))
        self.reveal(VGroup(T("plain", size=14, opacity=0.6), T("secret", size=14, color=CYAN)).arrange(DOWN, buff=0.05).move_to(C0), 1.4)
        self.reveal(T("shift by 3", size=17, color=AMBER).move_to([2.55, 2.75, 0]), T_TURN)

        def encode():
            tt = t.get_value(); fk = self.kf(); g = VGroup()
            k = int(np.clip((tt - T_ENC) / ENC_DT, -1, len(MSG)))
            if tt < T_ENC - 0.3: return g
            plain = VGroup(*[T(c, size=30, weight=BOLD, color=AMBER if i == k else WHITE) for i, c in enumerate(MSG)]).arrange(RIGHT, buff=0.12)
            sec = VGroup(*[T(c, size=30, weight=BOLD, color=CYAN) for c in enc(MSG)]).arrange(RIGHT, buff=0.12)
            for i, s in enumerate(sec): s.set_opacity(1 if i < k or k >= len(MSG) else 0.0)
            box = VGroup(plain, MathTex(r"\downarrow", font_size=36, color=WHITE), sec).arrange(DOWN, buff=0.2).move_to([2.55, 1.3, 0])
            g.add(box.set_opacity(fk * stage(tt, T_ENC - 0.3, 0.3)))
            for i, s in enumerate(sec): s.set_opacity((1 if (i < k or k >= len(MSG)) else 0) * fk)
            if 0 <= k < len(MSG):
                idx = ord(MSG[k]) - 65; a = TAU * idx / 26
                g.add(Line(C0 + (RO - 0.25) * np.array([np.sin(a), np.cos(a), 0]), C0 + (RI + 0.25) * np.array([np.sin(a), np.cos(a), 0]), stroke_color=AMBER, stroke_width=4, stroke_opacity=fk),
                      Circle(radius=0.2, stroke_color=AMBER, stroke_width=3, stroke_opacity=fk).move_to(C0 + RO * np.array([np.sin(a), np.cos(a), 0])))
            return g
        self.add(always_redraw(encode))

        def brute():
            tt = t.get_value(); fk = self.k(T_BRUTE)
            return VGroup(T("keys to try:", size=15, opacity=0.7), T("25", size=26, color=PINK, weight=BOLD), T("crackable in seconds", size=14, color=PINK)).arrange(DOWN, buff=0.06) \
                .move_to([2.55, -0.55, 0]).set_opacity(fk)
        self.add(always_redraw(brute))
        self.reveal(T("modern encryption (AES-256):", size=16, opacity=0.8).move_to([0, -2.2, 0]), T_BRUTE + 1.5)
        eq = MathTex(r"2^{256}", r"\approx 1.2 \times 10^{77}", r"\text{ keys}", font_size=40, color=WHITE)
        eq[0].set_color(GREEN); eq[1].set_color(GREEN)
        eq.move_to([0, -2.9, 0])
        self.reveal(eq, T_BRUTE + 2.0)
        self.reveal(T("more than there are atoms in the Milky Way", size=15, opacity=0.6).move_to([0, -3.5, 0]), T_BRUTE + 2.5)
