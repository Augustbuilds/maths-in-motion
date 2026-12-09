import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template import *

C = np.array([0, 0.45, 0])              # Sun / orbit centre
RO = 2.8
EPS = np.arcsin(0.39)                   # view elevation
TILT = np.deg2rad(23.44)
AX = np.array([np.sin(TILT), np.cos(TILT), 0.0])     # Earth's axis (world)
RIGHT_W = np.array([1.0, 0, 0]); UP_W = np.array([0, np.cos(EPS), -np.sin(EPS)]); VIEW_W = np.array([0, np.sin(EPS), np.cos(EPS)])
RE = 0.5; PX = 150
T_GO, YEAR = 4.8, 12.0
D = 18.5

n_px = int(2 * RE * PX)
_u = (np.arange(n_px) + 0.5) / n_px * 2 - 1
UU, VV = np.meshgrid(_u, -_u)
MASK = UU ** 2 + VV ** 2 < 1
WW = np.sqrt(np.clip(1 - UU ** 2 - VV ** 2, 0, 1))
NRM = UU[..., None] * RIGHT_W + VV[..., None] * UP_W + WW[..., None] * VIEW_W
LAT = np.degrees(np.arcsin(np.clip(NRM @ AX, -1, 1)))
GRN = np.array(ManimColor(GREEN).to_rgb()); AMB = np.array(ManimColor(AMBER).to_rgb()); WHT = np.array(ManimColor(WHITE).to_rgb())


def phi(t):
    return PI - TAU * np.clip((t - T_GO) / YEAR, 0, 1)


def world(p):
    return RO * np.array([np.cos(p), 0, np.sin(p)])


def screen(w):
    return C + np.array([w @ RIGHT_W, w @ UP_W, 0])


def sun_dir(p):
    w = world(p); return -w / np.linalg.norm(w)


def earth_img(p, alpha):
    s = sun_dir(p)
    d = NRM @ s
    lum = smooth01((d + 0.04) / 0.16) * (0.45 + 0.55 * np.clip(d, 0, 1))
    rgb = GRN * (0.1 + 0.9 * lum)[..., None]
    eq = np.abs(LAT) < 1.6
    rgb[eq] = rgb[eq] * 0.4 + WHT * 0.6 * (0.35 + 0.65 * lum[eq, None])
    l45 = np.abs(LAT - 45) < 1.9
    rgb[l45] = AMB * (0.35 + 0.65 * lum[l45, None])
    img = np.zeros((n_px, n_px, 4), np.uint8)
    img[..., :3] = (np.clip(rgb, 0, 1) * 255).astype(np.uint8)
    img[..., 3] = (MASK * 255 * alpha).astype(np.uint8)
    im = ImageMobject(img); im.set_resampling_algorithm(RESAMPLING_ALGORITHMS["linear"])
    return im.stretch_to_fit_width(2 * RE).stretch_to_fit_height(2 * RE).move_to(screen(world(p)))


def decl(p):
    return np.degrees(np.arcsin(sun_dir(p) @ AX))


class P084Seasons(WonderLoop):
    SUBJECT = "Earth Science"
    TOPIC = "Seasons"
    DURATION = D
    HOOK = ("Summer isn't when Earth is closest to the Sun. We're actually closest in January. Seasons come from "
            "a 23.4° tilt: for half the year your hemisphere leans into the sunlight, then away from it.")

    def build(self):
        t = self.t
        orbit = Ellipse(width=2 * RO, height=2 * RO * np.sin(EPS), stroke_color=WHITE, stroke_width=1.5, stroke_opacity=0.3).move_to(C)
        self.draw(orbit, 0.9, 1.0)
        sun = VGroup(Dot(C, radius=0.62, color=AMBER).set_opacity(0.1), Dot(C, radius=0.48, color=AMBER).set_opacity(0.2), Dot(C, radius=0.36, color=AMBER))


        def earth():
            tt = t.get_value(); p = phi(tt); a = self.k(1.6)
            fs = self.k(0.3)
            for d, o in zip(sun, (0.1, 0.2, 1.0)): d.set_fill(opacity=o * fs)
            g = Group()
            if a < 1e-3: return Group(sun)
            ctr = screen(world(p))
            e = Group(earth_img(p, a))
            ka = self.k(2.4)
            ax2 = np.array([AX @ RIGHT_W, AX @ UP_W, 0]); ax2 /= np.linalg.norm(ax2)
            e.add(DashedLine(ctr + DOWN * 0.78, ctr + UP * 0.78, dash_length=0.05, stroke_color=WHITE, stroke_width=1.2, stroke_opacity=0.35 * ka),
                  Line(ctr - ax2 * 0.8, ctr + ax2 * 0.8, stroke_color=WHITE, stroke_width=2.5, stroke_opacity=ka))
            kt = self.k(2.9)
            e.add(T("23.4°", size=12, color=WHITE, opacity=0.8 * kt).move_to(ctr + UP * 1.0 + RIGHT * 0.2))
            if world(p)[2] < 0:
                g.add(e, sun)
            else:
                g.add(sun, e)
            return g
        self.add(redraw_group(earth))

        yb = RO * np.sin(EPS)
        for txt, pos, st in (("June", C + LEFT * RO + DOWN * 0.78, 3.4), ("September", C + DOWN * (yb + 0.72), 3.6),
                             ("December", C + RIGHT * RO + DOWN * 0.78, 3.8), ("March", C + UP * (yb + 0.35) + RIGHT * 1.2, 4.0)):
            self.reveal(T(txt, size=14, opacity=0.6).move_to(pos), st)
        self.reveal(T("Earth's axis always points the same way", size=17, opacity=0.75).move_to([0, 3.07, 0]), 2.6)

        def ro():
            tt = t.get_value(); fk = self.k(4.2); p = phi(tt); dl = decl(p)
            u = np.clip((tt - T_GO) / YEAR, 0, 1) % 1
            if dl > 9: s, c = "summer", AMBER
            elif dl < -9: s, c = "winter", CYAN
            else: s, c = ("autumn", PINK) if u < 0.5 else ("spring", GREEN)
            hours = 24 / PI * np.arccos(np.clip(-np.tan(np.radians(45)) * np.tan(np.radians(dl)), -1, 1))
            row1 = VGroup(T("northern hemisphere:", size=16, opacity=0.75), T(s, size=18, color=c, weight=MEDIUM)).arrange(RIGHT, buff=0.15)
            row2 = VGroup(T("daylight at", size=15, opacity=0.7), T("45°N", size=15, color=AMBER),
                          DecimalNumber(hours, num_decimal_places=1, font_size=32, color=WHITE), T("hours", size=15, opacity=0.7)).arrange(RIGHT, buff=0.12)
            return VGroup(row1, row2).arrange(DOWN, buff=0.18).move_to([0, -2.35, 0]).set_opacity(fk)
        self.add(always_redraw(ro))
        self.reveal(T("tilt, not distance: Earth is closest to the Sun in January", size=15, opacity=0.6).move_to([0, -3.3, 0]), T_GO + 1.5)
