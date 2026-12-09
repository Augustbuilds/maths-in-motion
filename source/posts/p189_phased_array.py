import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template2 import *

NEL, DX, LAM = 8, 0.5, 1.0
EY = -2.25
EX = (np.arange(NEL) - (NEL - 1) / 2) * DX
K = 2 * np.pi / LAM; W = 2 * np.pi * 1.1
X0, X1, Y0, Y1 = -4.0, 4.0, EY + 0.1, 2.45
PX = 70
GX, GY = np.meshgrid(np.linspace(X0, X1, int((X1 - X0) * PX)), np.linspace(Y1, Y0, int((Y1 - Y0) * PX)))
DIST = [np.hypot(GX - x, GY - EY) for x in EX]
C_POS, C_NEG = np.array([0x22, 0xD3, 0xEE]), np.array([0xFF, 0x4D, 0x8D])


def steer(t):
    """beam angle from vertical (radians)."""
    if t < 5.2:
        return 0.0
    if t < 9.6:
        return np.radians(32) * smooth01((t - 5.2) / 2.0)
    return np.radians(32) * np.cos(0.55 * (t - 9.6))


def field(t, amp):
    th = steer(t)
    dphi = K * DX * np.sin(th)
    re = np.zeros_like(GX)
    for n in range(NEL):
        ph = -n * dphi
        re += np.cos(K * DIST[n] - W * t + ph) / np.sqrt(DIST[n] + 0.4)
    v = np.clip(re / 2.6, -1, 1) * amp
    img = np.zeros(GX.shape + (4,), np.uint8)
    pos = np.clip(v, 0, 1); neg = np.clip(-v, 0, 1)
    img[..., :3] = (pos[..., None] * C_POS + neg[..., None] * C_NEG * 0.0).astype(np.uint8)
    img[..., 3] = (255 * pos ** 0.9).astype(np.uint8)
    im = ImageMobject(img); im.set_resampling_algorithm(RESAMPLING_ALGORITHMS["linear"])
    im.stretch_to_fit_width(X1 - X0).stretch_to_fit_height(Y1 - Y0)
    return im.move_to([(X0 + X1) / 2, (Y0 + Y1) / 2, 0])


class P189PhasedArray(WonderLoop2):
    SUBJECT = "Physics"
    TOPIC = "Phased-Array Antennas"
    HOOK = ("A phased-array antenna steers its beam without moving. It's a grid of tiny antennas that all send the same "
            "wave. In step, their waves add up straight ahead. Delay each one a little more than its neighbour and the "
            "waves line up at an angle instead, so the beam swings across the sky in microseconds.")
    CAPS = [("many small antennas send the same wave", WHITE, 0.3, 4.9),
            ("delay each one a little more: the beam tilts", AMBER, 5.0, 9.6),
            ("no moving parts: the beam follows the satellite", GREEN, 9.7, 99)]
    FACTS = [("flat satellite-internet dishes are phased arrays", WHITE),
             ("the beam can jump between satellites in microseconds", CYAN),
             ("the same trick steers modern radar and 5G", AMBER)]

    def build(self):
        t = self.t
        self.add(fast_redraw(lambda: Group(field(t.get_value(), stage(t.get_value(), 0.3, 1.0)))))

        def scene():
            tt = t.get_value(); g = VGroup(); a = stage(tt, 0.1, 0.5)
            th = steer(tt); dphi = K * DX * np.sin(th)
            for n, x in enumerate(EX):
                g.add(fo(Rectangle(width=0.3, height=0.16, stroke_width=0).set_fill(WHITE, 0.9).move_to([x, EY - 0.05, 0]), a))
                # delay bars
                d = ((n * dphi) % (2 * np.pi)) / (2 * np.pi) if abs(th) > 1e-3 else 0.0
                kd = stage(tt, 5.0, 0.5)
                if kd > 1e-3 and d > 0.01:
                    g.add(Rectangle(width=0.22, height=0.45 * d, stroke_width=0).set_fill(AMBER, 0.9 * kd).move_to([x, EY - 0.2 - 0.225 * d, 0]))
            g.add(fo(L("delay", 16, AMBER, BOLD).move_to([EX[0] - 0.6, EY - 0.35, 0]), stage(tt, 5.0, 0.5)))
            # beam direction + satellite
            kb = stage(tt, 0.8, 0.5)
            d = np.array([np.sin(-th), np.cos(th)])
            g.add(DashedLine([0, EY, 0], [*(np.array([0, EY]) + d * 4.3), 0], dash_length=0.1, stroke_color=WHITE, stroke_width=2.5, stroke_opacity=0.6 * kb))
            ks = stage(tt, 9.8, 0.5)
            if ks > 1e-3:
                sp = np.array([0, EY]) + d * 4.35
                g.add(fo(VGroup(Rectangle(width=0.22, height=0.16, stroke_width=0).set_fill(WHITE, 1).move_to([*sp, 0]),
                                Rectangle(width=0.5, height=0.08, stroke_width=0).set_fill(CYAN, 1).move_to([*sp, 0]).rotate(0.0)), ks))
                g.add(fo(L("satellite", 16, WHITE).move_to([sp[0] + 0.75, sp[1] - 0.05, 0]), ks))
            g.add(fo(VGroup(L("beam", 18, WHITE), L((f"{np.degrees(-th):+.0f}" if abs(np.degrees(th)) > 0.5 else "0") + "°", 24, GREEN, BOLD)).arrange(DOWN, buff=0.06).move_to([3.1, -1.75, 0]), kb))
            return g
        self.add(fast_redraw(scene))
