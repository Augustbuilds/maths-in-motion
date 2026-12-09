import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template2 import *
from scipy.optimize import brentq

CY = 0.85
XA, XT, XE = -3.45, -0.75, 3.3          # chamber start, throat, exit
G = 1.2                                 # ratio of specific heats for hot exhaust


def radius(x):
    if x < -2.3:
        return 1.26
    if x < XT:
        u = (x + 2.3) / (XT + 2.3)
        return 0.48 + (1.26 - 0.48) * 0.5 * (1 + np.cos(np.pi * u))
    u = (x - XT) / (XE - XT)
    return 0.48 + (1.44 - 0.48) * (1 - (1 - u) ** 1.6)


def area_mach(ar, supersonic):
    f = lambda M: (1 / M) * ((2 / (G + 1)) * (1 + (G - 1) / 2 * M * M)) ** ((G + 1) / (2 * (G - 1))) - ar
    return brentq(f, 1.0001, 20) if supersonic else brentq(f, 1e-4, 0.9999)


XS = np.linspace(XA, XE + 0.6, 500)
MACH = np.array([area_mach((radius(min(x, XE)) / 0.48) ** 2, x > XT) if abs(x - XT) > 1e-3 else 1.0 for x in XS])
TEMP = 1 / (1 + (G - 1) / 2 * MACH ** 2)
VEL = MACH * np.sqrt(TEMP)                          # speed (relative to chamber sound speed)
PRES = TEMP ** (G / (G - 1))
# time to travel along the nozzle (visual speed scaled)
VIS = 0.35 + 1.35 * VEL
TT = np.concatenate([[0], np.cumsum(np.diff(XS) / ((VIS[1:] + VIS[:-1]) / 2))])
rng = np.random.default_rng(2)
NP = 620
PH = rng.uniform(0, 1, NP); LAT = rng.uniform(-0.92, 0.92, NP)
C_SUB, C_SUP = rgba(CYAN), rgba(AMBER)
PX = 100
X0, X1, Y0, Y1 = -4.0, 4.0, CY - 1.6, CY + 1.6


def flow_image(t, a):
    w, h = int((X1 - X0) * PX), int((Y1 - Y0) * PX)
    img = np.zeros((h, w, 4), np.uint8)
    s = ((t * 0.32 + PH) % 1.0) * TT[-1]
    x = np.interp(s, TT, XS)
    r = np.array([radius(min(xx, XE)) for xx in x])
    r = np.where(x > XE, r + (x - XE) * 0.35, r)
    y = CY + LAT * r * 0.95
    m = np.interp(x, XS, MACH)
    col = np.where((m > 1)[:, None], C_SUP, C_SUB).copy()
    col[:, 3] = (230 * a * np.clip(1 - (x - XE) / 0.7, 0, 1) * np.clip((t - 0.2) / 0.6, 0, 1)).astype(np.uint8)
    u = ((x - X0) * PX).astype(int); v = ((Y1 - y) * PX).astype(int)
    ok = (u >= 0) & (u < w - 3) & (v >= 0) & (v < h - 3)
    for dx in range(3):
        for dy in range(3):
            img[v[ok] + dy, u[ok] + dx] = col[ok]
    im = ImageMobject(img); im.set_resampling_algorithm(RESAMPLING_ALGORITHMS["linear"])
    im.stretch_to_fit_width(X1 - X0).stretch_to_fit_height(Y1 - Y0)
    return im.move_to([(X0 + X1) / 2, (Y0 + Y1) / 2, 0])


GY0, GH = -2.8, 1.35


class P166DeLaval(WonderLoop2):
    SUBJECT = "Physics"
    TOPIC = "De Laval Nozzle"
    HOOK = ("The de Laval nozzle, the bell on every rocket engine: hot gas is squeezed through a narrow throat, where it "
            "reaches exactly the speed of sound. Then, surprisingly, the nozzle widens, and the gas speeds up even more, "
            "going supersonic as its pressure and heat turn into pure speed.")
    CAPS = [("hot gas squeezes through a narrow throat", WHITE, 0.3, 4.7),
            ("at the throat it reaches the speed of sound", CYAN, 4.8, 9.6),
            ("then it widens… and the gas goes supersonic", AMBER, 9.7, 99)]
    FACTS = [("Gustaf de Laval invented it in the 1880s for steam turbines", WHITE),
             ("rocket exhaust leaves at around 3 to 4.5 km/s", AMBER),
             ("in supersonic flow, a wider pipe means faster gas", CYAN)]

    def build(self):
        t = self.t
        xs = np.linspace(XA, XE, 120)
        for s in (1, -1):
            wall = VMobject(stroke_color=WHITE, stroke_width=5).set_points_as_corners([[x, CY + s * (radius(x) + 0.04), 0] for x in xs])
            self.reveal(wall, 0.1)
        self.add(fast_redraw(lambda: Group(flow_image(t.get_value(), 1.0))))
        self.reveal(VGroup(L("chamber", 18, WHITE).move_to([-2.9, CY + 1.55, 0]), L("throat", 18, WHITE).move_to([XT, CY + 0.8, 0]),
                           L("bell", 18, WHITE).move_to([2.2, CY + 1.62, 0])), 0.8)
        # graph axes (speed and pressure along the nozzle)
        self.reveal(VGroup(Line([XA, GY0, 0], [XE + 0.4, GY0, 0], stroke_color=WHITE, stroke_width=2.5),
                           DashedLine([XT, GY0, 0], [XT, GY0 + GH + 0.1, 0], dash_length=0.07, stroke_color=WHITE, stroke_width=2, stroke_opacity=0.5)), 9.9)

        def overlay():
            tt = t.get_value(); g = VGroup()
            # mach labels at three stations
            for x, txt, st in ((-2.9, "Mach 0.1", 5.0), (XT, "Mach 1", 5.4), (2.85, f"Mach {np.interp(XE, XS, MACH):.1f}", 5.8)):
                k = stage(tt, st, 0.5)
                col = CYAN if x < XT else (WHITE if x == XT else AMBER)
                g.add(fo(L(txt, 22, col, BOLD).move_to([x, -1.0, 0]), k))
            # graphs
            kg = stage(tt, 10.0, 1.2)
            if kg > 1e-3:
                n = max(int(len(XS) * kg), 2)
                for arr, col, name, lx in ((VEL / VEL.max(), GREEN, "speed", 2.5), (PRES, PINK, "pressure", -2.6)):
                    pts = np.c_[XS[:n], GY0 + 0.05 + arr[:n] * GH, np.zeros(n)]
                    g.add(VMobject(stroke_color=col, stroke_width=4).set_points_as_corners(pts))
                    g.add(fo(L(name, 19, col, BOLD).move_to([lx, GY0 + GH - 0.3, 0]), stage(tt, 11.0, 0.5)))
            return g
        self.add(fast_redraw(overlay))
