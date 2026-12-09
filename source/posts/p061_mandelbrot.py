import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template import *

XR, YR = (-3.1, 3.1), (-1.95, 3.15)
PXW, PXH = 420, 345
TARGET = complex(-0.743643887037151, 0.131825904205330)
START_C, START_W = complex(-0.6, 0.0), 3.2
T_IN, T_ZOOM, ZOOM = 0.4, 5.0, 10.0
W_END = 3.2e-4
D = 18.0
PAL = np.array([ManimColor(c).to_rgb() for c in (CYAN, GREEN, AMBER, PINK, CYAN)]) * 255


def view(t):
    a = smooth01((t - T_ZOOM) / ZOOM)
    w = START_W * (W_END / START_W) ** a
    # centre glides from the whole set to the target early in the zoom
    m = smooth01((t - T_ZOOM) / (ZOOM * 0.35))
    c = START_C + (TARGET - START_C) * m
    return c, w


def render(t, maxit):
    c0, w = view(t)
    h = w * PXH / PXW
    xs = np.linspace(c0.real - w / 2, c0.real + w / 2, PXW); ys = np.linspace(c0.imag + h / 2, c0.imag - h / 2, PXH)
    C = xs[None, :] + 1j * ys[:, None]
    Z = np.zeros_like(C); it = np.full(C.shape, maxit, float); alive = np.ones(C.shape, bool)
    for i in range(maxit):
        Z[alive] = Z[alive] ** 2 + C[alive]
        esc = alive & (np.abs(Z) > 4)
        it[esc] = i + 1 - np.log2(np.log2(np.abs(Z[esc]) + 1e-9) + 1e-9)
        alive &= ~esc
    img = np.zeros(C.shape + (4,), np.uint8)
    out = ~alive
    s = (np.sqrt(np.clip(it[out], 0, None)) * 0.18) % 1 * (len(PAL) - 1)
    k = s.astype(int); f = (s - k)[:, None]
    rgb = PAL[k] * (1 - f) + PAL[np.minimum(k + 1, len(PAL) - 1)] * f
    img[out, :3] = rgb.astype(np.uint8)
    img[out, 3] = np.clip(40 + 215 * np.clip(it[out] / 30, 0, 1), 0, 255).astype(np.uint8)
    return img


class P061Mandelbrot(WonderLoop):
    SUBJECT = "Maths"
    TOPIC = "Mandelbrot Set"
    DURATION = D
    HOOK = ("One tiny rule, z → z² + c, repeated over and over. The points that never escape form the Mandelbrot "
            "set, and its edge holds endless detail. You could zoom forever and never reach the bottom.")

    def build(self):
        t = self.t

        def frac():
            tt = t.get_value(); fk = self.kf()
            maxit = int(8 + 112 * stage(tt, T_IN, 3.0)) + int(160 * smooth01((tt - T_ZOOM) / ZOOM))
            img = render(tt, maxit)
            img[..., 3] = (img[..., 3] * fk * stage(tt, T_IN, 0.8)).astype(np.uint8)
            im = ImageMobject(img); im.stretch_to_fit_width(XR[1] - XR[0]).stretch_to_fit_height(YR[1] - YR[0])
            return Group(im.move_to([(XR[0] + XR[1]) / 2, (YR[0] + YR[1]) / 2, 0]))
        self.add(redraw_group(frac))

        def ro():
            tt = t.get_value(); fk = self.k(T_ZOOM)
            _, w = view(tt)
            return VGroup(T("zoom", size=15, opacity=0.7), Integer(int(START_W / w), font_size=34, color=GREEN), MathTex(r"\times", font_size=30, color=GREEN)).arrange(RIGHT, buff=0.1) \
                .move_to([0, -2.35, 0]).set_opacity(fk)
        self.add(always_redraw(ro))
        eq = MathTex(r"z", r"\;\to\;", r"z^2 + c", font_size=46, color=WHITE)
        eq[2].set_color(GREEN)
        eq.move_to([0, -3.4, 0])
        self.reveal(eq, 2.2)
        self.reveal(T("the black shape = points that never escape", size=16, opacity=0.75).move_to([0, -2.85, 0]), 3.0)
