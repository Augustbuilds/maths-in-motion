import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template2 import *

# Hamming(7,4) drawn as three overlapping circles: data bits in the overlaps, one check bit per circle
O = np.array([-1.7, -0.45]); R = 1.25
CEN = [O + np.array([-0.65, 0.4]), O + np.array([0.65, 0.4]), O + np.array([0.0, -0.75])]
# regions: (position, circles it lies in)
REG = [(O + np.array([0.0, 0.95]), (0, 1)), (O + np.array([-0.8, -0.45]), (0, 2)), (O + np.array([0.8, -0.45]), (1, 2)),
       (O + np.array([0.0, 0.0]), (0, 1, 2)),
       (O + np.array([-1.25, 0.75]), (0,)), (O + np.array([1.25, 0.75]), (1,)), (O + np.array([0.0, -1.55]), (2,))]
DATA = [1, 0, 1, 1]
PAR = [sum(DATA[i] for i in range(4) if c in REG[i][1]) % 2 for c in range(3)]
WORD = DATA + PAR                                   # 1 0 1 1 | 0 1 0
FLIPS = [(12.0, 3), (16.3, 1), (20.6, 5)]           # (time, which bit noise flips)
CLABEL = [O + np.array([-1.45, 1.75]), O + np.array([1.45, 1.75]), O + np.array([1.55, -1.95])]
BX0, BW = 1.55, 0.36                                # right panel bit rows


def state(t):
    """bit values and per-bit status: 'ok', 'bad' (flipped by noise), 'fixed' (just corrected)."""
    v = list(WORD); st = ["ok"] * 7; fixed = 0
    for te, i in FLIPS:
        if te <= t < te + 2.2:
            v[i] ^= 1; st[i] = "bad"
        elif te + 2.2 <= t < te + 3.4:
            st[i] = "fixed"
        if t >= te + 2.2:
            fixed += 1
    return v, st, fixed


def bolt(p, k):
    a = p + np.array([-0.55, 1.3]); pts = [a]
    for f, dx in ((0.3, 0.18), (0.55, -0.12), (0.8, 0.12)):
        pts.append(a + (p - a) * f + np.array([dx, 0]))
    pts.append(p + np.array([0, 0.18]))
    return VMobject(stroke_color=PINK, stroke_width=5, stroke_opacity=k).set_points_as_corners([[*q, 0] for q in pts])


class P194ErrorCorrecting(WonderLoop2):
    SUBJECT = "Computer Science"
    TOPIC = "Error-Correcting Codes"
    HOOK = ("How do you fix a message you can't ask for again? Spacecraft and satellites add a few check bits to every "
            "block of data. If radiation or noise flips a bit on the way, the checks that break point straight at the "
            "culprit, and the receiver flips it back. This trick, the Hamming code, is the ancestor of the codes in "
            "every phone, disk and space link.")
    CAPS = [("4 data bits sit in the overlaps", WHITE, 0.3, 4.9),
            ("3 check bits make every circle's count even", AMBER, 5.0, 10.9),
            ("noise flips a bit: the odd circles point to it", GREEN, 11.0, 99)]
    FACTS = [("Voyager still sends data home with error-correcting codes", WHITE),
             ("a QR code still scans with up to 30% of it damaged", CYAN),
             ("Richard Hamming published this code in 1950", AMBER)]

    def build(self):
        t = self.t

        def scene():
            tt = t.get_value(); g = VGroup(); a = stage(tt, 0.1, 0.5)
            v, st, nfix = state(tt)
            # which circles are odd right now (only while a flip is live and detected)
            odd = [sum(v[i] for i in range(7) if c in REG[i][1]) % 2 == 1 for c in range(3)]
            det = any(te + 0.6 <= tt < te + 2.2 for te, _ in FLIPS)
            for c in range(3):
                bad = odd[c] and det
                col = PINK if bad else CYAN
                g.add(Circle(R, stroke_color=col, stroke_width=5 if bad else 3.5).set_fill(col, 0.12 if bad else 0.07).move_to([*CEN[c], 0])
                      .set_stroke(opacity=a).set_fill(opacity=(0.12 if bad else 0.07) * a))
            # circle labels: number of ones
            kl = stage(tt, 7.2, 0.5)
            for c in range(3):
                n = sum(v[i] for i in range(7) if c in REG[i][1] and (i < 4 or tt >= 5.2 + 0.6 * (i - 4)))
                bad = odd[c] and det
                g.add(fo(VGroup(L(f"{n} one" + ("" if n == 1 else "s"), 17, PINK if bad else WHITE), L("✗" if bad else "✓", 22, PINK if bad else GREEN, BOLD))
                         .arrange(RIGHT, buff=0.12).move_to([*CLABEL[c], 0]), kl))
            # the culprit ring
            for te, i in FLIPS:
                kr = stage(tt, te + 1.3, 0.4) * (1 - stage(tt, te + 2.6, 0.4))
                if kr > 1e-3:
                    g.add(Circle(0.36, stroke_color=AMBER, stroke_width=5).move_to([*REG[i][0], 0]).set_stroke(opacity=kr))
                kb = stage(tt, te - 0.2, 0.15) * (1 - stage(tt, te + 0.35, 0.3))
                if kb > 1e-3:
                    g.add(bolt(REG[i][0], kb))
            # bits in the regions
            for i, (p, cs) in enumerate(REG):
                k = stage(tt, 0.5 + 0.45 * i, 0.4) if i < 4 else stage(tt, 5.2 + 0.6 * (i - 4), 0.4)
                if k < 1e-3:
                    continue
                col = {"ok": WHITE if i < 4 else AMBER, "bad": PINK, "fixed": GREEN}[st[i]]
                g.add(fo(L(str(v[i]), 34, col, BOLD).move_to([*p, 0]), k))
            # right panel: message / sent / received rows
            rows = [("message", 1.95, 4, 0.5), ("sent", 0.85, 7, 5.2), ("received", -0.25, 7, 11.0)]
            for name, y, n, t0 in rows:
                kr = stage(tt, t0, 0.5)
                if kr < 1e-3:
                    continue
                g.add(fo(L(name, 17, WHITE).move_to([BX0 + 0.05, y + 0.38, 0]).align_to([BX0 - 0.16, 0, 0], LEFT), kr))
                for i in range(n):
                    if name == "sent" and i >= 4 and tt < 5.2 + 0.6 * (i - 4):
                        continue
                    val = v[i] if name == "received" else WORD[i]
                    s = st[i] if name == "received" else "ok"
                    col = {"ok": WHITE if i < 4 else AMBER, "bad": PINK, "fixed": GREEN}[s]
                    x = BX0 + i * BW
                    g.add(fo(VGroup(Square(0.32, stroke_color=col, stroke_width=2.5), L(str(val), 20, col, BOLD)).move_to([x, y, 0]), kr))
            kf = stage(tt, 11.0, 0.5)
            g.add(fo(VGroup(L("errors fixed", 18, GREEN), L(f"{nfix}", 34, GREEN, BOLD)).arrange(DOWN, buff=0.06).move_to([BX0 + 1.1, -1.55, 0]), kf))
            g.add(fo(VGroup(Square(0.22, stroke_width=0).set_fill(WHITE, 0.9), L("data", 15, WHITE),
                            Square(0.22, stroke_width=0).set_fill(AMBER, 0.9), L("check", 15, AMBER)).arrange(RIGHT, buff=0.12)
                     .move_to([BX0 + 1.1, -2.45, 0]), stage(tt, 5.2, 0.5)))
            return g
        self.add(fast_redraw(scene))
