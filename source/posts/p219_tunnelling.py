import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template2 import *

# 1D Schrödinger (split-step), hbar = m = 1: a packet with energy 2 hits a wall of height 3
NG = 4096; XG = np.linspace(-60, 60, NG, endpoint=False); DXG = XG[1] - XG[0]
KG = 2 * np.pi * np.fft.fftfreq(NG, DXG)
K0, V0, AW, SG, XS0 = 2.0, 3.0, 1.0, 2.5, -12.0
DTQ = 0.01; SNAP = 0.04; TMAX = 13.6


def _evolve():
    V = np.where(np.abs(XG) < AW / 2, V0, 0.0)
    psi = np.exp(-(XG - XS0) ** 2 / (4 * SG * SG) + 1j * K0 * XG); psi /= np.sqrt((abs(psi) ** 2).sum() * DXG)
    eV = np.exp(-1j * V * DTQ / 2); eK = np.exp(-1j * KG * KG / 2 * DTQ)
    sel = (XG > -17) & (XG < 17)
    out, trans = [], []
    every = int(round(SNAP / DTQ))
    for i in range(int(TMAX / DTQ) + 1):
        if i % every == 0:
            p = abs(psi) ** 2
            out.append(p[sel][::3]); trans.append(p[XG > AW / 2].sum() * DXG)
        psi = eV * np.fft.ifft(eK * np.fft.fft(eV * psi))
    return XG[sel][::3], np.array(out), np.array(trans)


QX, QP, QT = _evolve()
SXF = 3.75 / 17.0                 # screen units per sim unit
QY0 = -2.35; QH = 5.5             # baseline and |psi|^2 scale
BH = 1.35                         # drawn barrier height (V0)


def simt(t):
    if t < 5.2:
        return 0.0
    u = 1.2 * (t - 5.2)
    return u if u < 8.5 else 8.5 + 1.8 * (1 - np.exp(-(u - 8.5) / 1.8))


# classical ball on a hill (top panel)
HY0 = 0.75; HH = 1.1; HW = 0.7


def hill(x):
    return HY0 + HH * np.exp(-(x / HW) ** 2)


def ball_x(t):
    """rolls in from the left with too little energy, turns back; repeats every 5 s."""
    ph = (t - 0.4) % 5.0
    e = 0.62 * HH                                           # energy reaches 62% of the hill height
    xt = -HW * np.sqrt(-np.log(e / HH))                     # turning point
    u = ph / 5.0
    return -3.6 + (xt + 3.6) * (1 - (2 * u - 1) ** 2) ** 0.5 if 0 <= u <= 1 else -3.6


class P219Tunnelling(WonderLoop2):
    SUBJECT = "Physics"
    TOPIC = "Quantum Tunnelling"
    HOOK = ("Roll a ball at a hill without enough energy and it always rolls back. A quantum particle is different: it "
            "travels as a wave, and the wave doesn't stop dead at a wall, it fades inside it. If the wall is thin, a bit "
            "of the wave reaches the other side, so sometimes the particle simply turns up there.")
    CAPS = [("a ball without enough energy can't get over the hill", WHITE, 0.3, 5.1),
            ("a quantum particle travels as a wave…", CYAN, 5.2, 10.9),
            ("…and part of the wave leaks through the wall", GREEN, 11.0, 99)]
    FACTS = [("the Sun shines because protons tunnel into each other", AMBER),
             ("flash memory stores data by tunnelling electrons", WHITE),
             ("the thinner the wall, the more gets through", CYAN)]

    def build(self):
        t = self.t
        xs = np.linspace(-3.8, 3.8, 160)
        top = VGroup(VMobject(stroke_color=WHITE, stroke_width=3).set_points_smoothly([[x, hill(x), 0] for x in xs]),
                     L("everyday world", 15, WHITE).move_to([-2.9, 2.35, 0]))
        bw = AW * SXF
        bot = VGroup(Line([-3.8, QY0, 0], [3.8, QY0, 0], stroke_color=WHITE, stroke_width=2),
                     Rectangle(width=bw, height=BH, stroke_color=AMBER, stroke_width=2).set_fill(AMBER, 0.45).move_to([0, QY0 + BH / 2, 0]),
                     L("quantum world", 15, WHITE).move_to([-2.9, 0.2, 0]),
                     L("wall", 15, AMBER, BOLD).move_to([0, QY0 + BH + 0.22, 0]))
        self.reveal(top, 0.1)
        self.reveal(bot, 0.2)

        def scene():
            tt = t.get_value(); g = VGroup()
            # classical ball
            bx = ball_x(tt)
            g.add(fo(Circle(0.16, stroke_width=0).set_fill(PINK, 1).move_to([bx, hill(bx) + 0.16, 0]), stage(tt, 0.3, 0.4)))
            g.add(fo(DashedLine([-3.8, HY0 + 0.62 * HH + 0.16, 0], [-0.3, HY0 + 0.62 * HH + 0.16, 0], dash_length=0.08, stroke_color=PINK, stroke_width=1.5)
                     .set_stroke(opacity=0.6), stage(tt, 0.6, 0.4)))
            g.add(fo(L("ball's energy", 14, PINK).move_to([-2.9, HY0 + 0.62 * HH + 0.38, 0]), stage(tt, 0.6, 0.4)))
            # quantum packet
            kq = stage(tt, 5.2, 0.6)
            if kq > 1e-3:
                i = int(np.clip(simt(tt) / SNAP, 0, len(QP) - 1))
                p = QP[i]
                sx = QX * SXF; sy = QY0 + QH * p
                left = sx <= AW / 2 * SXF
                for m_, col in ((left, CYAN), (~left, GREEN)):
                    if m_.sum() > 2:
                        pts = np.c_[sx[m_], sy[m_], np.zeros(m_.sum())]
                        poly = np.vstack([[sx[m_][0], QY0, 0], pts, [sx[m_][-1], QY0, 0]])
                        fa = 0.6 if col == GREEN else 0.35
                        g.add(Polygon(*poly, stroke_color=col, stroke_width=3).set_fill(col, fa).set_stroke(opacity=kq).set_fill(opacity=fa * kq))
                ey = QY0 + BH * (K0 ** 2 / 2) / V0
                g.add(DashedLine([-3.8, ey, 0], [3.8, ey, 0], dash_length=0.08, stroke_color=CYAN, stroke_width=1.5).set_stroke(opacity=0.6 * kq))
                g.add(fo(L("particle's energy", 14, CYAN).move_to([2.9, ey + 0.2, 0]), kq))
                tr = QT[i]
                g.add(fo(VGroup(L("got through", 15, GREEN), L(f"{tr * 100:.0f}%", 26, GREEN, BOLD)).arrange(DOWN, buff=0.05).move_to([2.9, -0.3, 0]),
                         stage(tt, 11.0, 0.5)))
                g.add(fo(VGroup(L("bounced back", 15, CYAN), L(f"{(1 - tr) * 100:.0f}%", 22, CYAN, BOLD)).arrange(DOWN, buff=0.05).move_to([-2.9, -0.3, 0]),
                         stage(tt, 11.0, 0.5)))
            return g
        self.add(fast_redraw(scene))
