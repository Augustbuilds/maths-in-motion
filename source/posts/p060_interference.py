import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template import *

XR, YR = (-3.9, 3.9), (-1.75, 3.1)
S1 = np.array([-0.75, -1.55]); S2 = np.array([0.75, -1.55])
LAM = 0.55; K = TAU / LAM; W = TAU / 0.9; C = LAM / 0.9
T1, T2 = 1.0, 5.0
PX = 70
D = 19.0
xs = np.linspace(XR[0], XR[1], int((XR[1] - XR[0]) * PX)); ys = np.linspace(YR[1], YR[0], int((YR[1] - YR[0]) * PX))
GX, GY = np.meshgrid(xs, ys)
R1 = np.hypot(GX - S1[0], GY - S1[1]); R2 = np.hypot(GX - S2[0], GY - S2[1])
CY = np.array(ManimColor(CYAN).to_rgb()) * 255; PK = np.array(ManimColor(PINK).to_rgb()) * 255


def wave(r, t, t0):
    if t < t0: return np.zeros_like(r)
    front = C * (t - t0)
    env = np.clip((front - r) / 0.4, 0, 1)
    return np.cos(K * r - W * (t - t0)) / np.sqrt(r + 0.4) * env


class P060Interference(WonderLoop):
    SUBJECT = "Physics"
    TOPIC = "Wave Interference"
    DURATION = D
    HOOK = ("Drop two stones in a pond. Where crest meets crest the water leaps higher; where crest meets trough "
            "it goes flat. Those calm lines are waves cancelling out, and light and sound do it too.")

    def build(self):
        t = self.t

        def field():
            tt = t.get_value(); fk = self.kf()
            v = wave(R1, tt, T1) + wave(R2, tt, T2) * stage(tt, T2, 0.3)
            v = np.clip(v * 1.3, -1, 1)
            img = np.zeros(GX.shape + (4,), np.uint8)
            pos = np.clip(v, 0, 1)[..., None]; neg = np.clip(-v, 0, 1)[..., None]
            rgb = pos * CY + neg * PK
            img[..., :3] = np.clip(rgb, 0, 255).astype(np.uint8)
            img[..., 3] = np.clip(np.abs(v) * 255 * fk, 0, 255).astype(np.uint8)
            im = ImageMobject(img); im.stretch_to_fit_width(XR[1] - XR[0]).stretch_to_fit_height(YR[1] - YR[0])
            return Group(im.move_to([(XR[0] + XR[1]) / 2, (YR[0] + YR[1]) / 2, 0]))
        self.add(redraw_group(field))
        for s, st, nm in ((S1, T1 - 0.6, "source 1"), (S2, T2 - 0.6, "source 2")):
            self.reveal(VGroup(Dot([s[0], s[1], 0], radius=0.1, color=WHITE), T(nm, size=14, opacity=0.7).move_to([s[0], s[1] - 0.32, 0])), st)
        self.reveal(legend((CYAN, "crest"), (PINK, "trough"), size=15).move_to([0, 3.05, 0]), 1.6)
        self.reveal(T("calm lines = waves cancelling", size=17, color=GREEN, weight=MEDIUM).move_to([0, -2.35, 0]), T2 + 4.0)
        eq = MathTex(r"\Delta d = n\lambda", r"\Rightarrow \text{ loud}", r"\qquad", r"\Delta d = (n+\tfrac12)\lambda", r"\Rightarrow \text{ silent}", font_size=30, color=WHITE)
        eq[1].set_color(CYAN); eq[4].set_color(GREEN)
        eq.move_to([0, -3.1, 0])
        self.reveal(eq, T2 + 5.0)
