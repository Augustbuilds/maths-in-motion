import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template2 import *

SY = -1.05                                   # sarcomere centre line
Z_RELAX, Z_TIGHT = 3.25, 2.3
ACT_LEN = 2.05
THICK = [SY + 0.7, SY, SY - 0.7]             # myosin rows
THIN = [SY + 1.05, SY + 0.35, SY - 0.35, SY - 1.05]
T_GO, PER = 4.8, 4.2
SH, EL = np.array([-3.0, 1.55]), np.array([-1.15, 1.55])     # arm: shoulder, elbow


def squeeze(t):
    """0 relaxed -> 1 contracted, cycling from T_GO."""
    if t < T_GO:
        return 0.0
    u = (t - T_GO) % PER
    if u < 1.9:
        return smooth01(u / 1.9)
    if u < 2.6:
        return 1.0
    return 1 - smooth01((u - 2.6) / 1.4)


def pulling(t):
    if t < T_GO:
        return False
    return ((t - T_GO) % PER) < 1.9


class P162Muscle(WonderLoop2):
    SUBJECT = "Biology"
    TOPIC = "Muscle Contraction"
    HOOK = ("How a muscle contracts: inside every muscle fibre are tiny units called sarcomeres. Thick myosin filaments "
            "have little heads that grab the thin actin filaments and pull, again and again, so the filaments slide past "
            "each other and the unit shortens. Millions shortening together bend your arm.")
    CAPS = [("inside a muscle: thin actin and thick myosin", WHITE, 0.3, 4.7),
            ("myosin heads grab, pull and let go: they slide", CYAN, 4.8, 9.6),
            ("millions shorten at once: the muscle contracts", GREEN, 9.7, 99)]
    FACTS = [("each pull of a myosin head uses one molecule of ATP", AMBER),
             ("the filaments never shrink: they just slide past each other", WHITE),
             ("your biceps holds roughly 250,000 muscle fibres", CYAN)]

    def build(self):
        t = self.t

        def sarcomere():
            tt = t.get_value(); g = VGroup(); a = stage(tt, 0.2, 0.6)
            s = squeeze(tt); zx = Z_RELAX + (Z_TIGHT - Z_RELAX) * s
            for sx in (-1, 1):
                z = sx * zx
                g.add(Line([z, SY - 1.3, 0], [z, SY + 1.3, 0], stroke_color=WHITE, stroke_width=6).set_stroke(opacity=a))
                for y in THIN:
                    g.add(Line([z, y, 0], [z - sx * ACT_LEN, y, 0], stroke_color=CYAN, stroke_width=5).set_stroke(opacity=a))
            ka = stage(tt, 0.8, 0.6)
            for y in THICK:
                g.add(Line([-1.55, y, 0], [1.55, y, 0], stroke_color=PINK, stroke_width=11).set_stroke(opacity=ka))
                # heads, angled toward the centre on each half, reaching the actin rows above and below
                for sx in (-1, 1):
                    for i, x in enumerate(np.arange(0.35, 1.5, 0.23)):
                        for dy in (1, -1):
                            if not any(abs(y + dy * 0.35 - yy) < 1e-6 for yy in THIN):
                                continue
                            ph = (tt * 3.2 + i * 0.37 + (0.5 if dy < 0 else 0)) % 1.0
                            if pulling(tt):
                                ang = np.radians(55 + 70 * (ph if ph < 0.6 else 0))       # power stroke then reset
                                reach = 0.33 if ph < 0.6 else 0.22
                            else:
                                ang = np.radians(80); reach = 0.2
                            hx = sx * x; tipx = hx - sx * reach * np.cos(ang) * 0.6
                            tip = np.array([tipx, y + dy * reach * np.sin(ang)])
                            g.add(Line([hx, y, 0], [*tip, 0], stroke_color=PINK, stroke_width=4).set_stroke(opacity=ka))
                            g.add(Dot([*tip, 0], radius=0.045, color=AMBER if (pulling(tt) and ph < 0.6) else PINK).set_opacity(ka))
            # length readout
            kr = stage(tt, 5.0, 0.5)
            um = 2.0 + 0.5 * (zx - Z_TIGHT) / (Z_RELAX - Z_TIGHT)
            g.add(fo(VGroup(L("sarcomere:", 20, WHITE), L(f"{um:.1f} µm", 22, GREEN, BOLD)).arrange(RIGHT, buff=0.15).move_to([2.1, 1.75, 0]), kr))
            g.add(fo(VGroup(Line([-zx, SY - 1.55, 0], [zx, SY - 1.55, 0], stroke_color=GREEN, stroke_width=3),
                            Line([-zx, SY - 1.45, 0], [-zx, SY - 1.65, 0], stroke_color=GREEN, stroke_width=3),
                            Line([zx, SY - 1.45, 0], [zx, SY - 1.65, 0], stroke_color=GREEN, stroke_width=3)), kr))
            return g
        self.add(fast_redraw(sarcomere))
        self.reveal(VGroup(L("actin", 19, CYAN, BOLD).move_to([-2.25, SY + 1.45, 0]), L("myosin", 19, PINK, BOLD).move_to([0, SY + 1.45, 0]),
                           L("actin", 19, CYAN, BOLD).move_to([2.25, SY + 1.45, 0])), 1.2)

        def arm():
            tt = t.get_value(); g = VGroup(); a = stage(tt, 0.4, 0.6)
            s = squeeze(tt)
            ang = np.radians(-40 + 95 * s)
            hand = EL + 1.2 * np.array([np.cos(ang), np.sin(ang)])
            g.add(Line([*SH, 0], [*EL, 0], stroke_color=WHITE, stroke_width=14))
            g.add(Line([*EL, 0], [*hand, 0], stroke_color=WHITE, stroke_width=12))
            g.add(Dot([*EL, 0], radius=0.11, color=WHITE))
            g.add(Circle(0.17, stroke_width=0).set_fill(WHITE, 1).move_to([*hand, 0]))
            bul = 0.28 + 0.2 * s
            g.add(Ellipse(width=1.35 - 0.2 * s, height=bul * 2, stroke_width=0).set_fill(PINK, 0.9)
                  .move_to([(SH[0] + EL[0]) / 2 + 0.15 * s, SH[1] + 0.12 + bul * 0.6, 0]))
            g.add(L("biceps", 18, PINK, BOLD).move_to([(SH[0] + EL[0]) / 2, SH[1] - 0.35, 0]))
            return fo(g, a)
        self.add(fast_redraw(arm))
