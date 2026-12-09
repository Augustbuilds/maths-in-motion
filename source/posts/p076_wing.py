import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template import *

MU = complex(-0.09, 0.09); R = abs(1 - MU)
ALPHA = np.deg2rad(7); U = 1.0
BETA = np.arcsin(MU.imag / R)
GAM = 4 * PI * U * R * np.sin(ALPHA + BETA)       # Kutta condition (clockwise -> lift)
SC = 1.55; CEN = np.array([0.0, 0.85])
D = 19.0
T_FLOW = 2.6


def z_of(zeta): return zeta + 1 / zeta


def zeta_of(z):
    s = np.sqrt(z * z - 4 + 0j)
    a = (z + s) / 2; b = (z - s) / 2
    return np.where(np.abs(a - MU) >= np.abs(b - MU), a, b)


def vel(z):
    zt = zeta_of(z)
    dw = U * (np.exp(-1j * ALPHA) - R ** 2 * np.exp(1j * ALPHA) / (zt - MU) ** 2) + 1j * GAM / (2 * PI * (zt - MU))
    return np.conj(dw / (1 - 1 / zt ** 2))


# airfoil outline
TH = np.linspace(0, TAU, 300)
FOIL = z_of(MU + R * np.exp(1j * TH))

# particles
rng = np.random.default_rng(4)
NP = 240
Y0S = np.linspace(-1.9, 2.0, 24)
FPS = 60; NT = int(D * FPS) + 2


def simulate():
    z = np.array([complex(-3.4 - 0.33 * (k % 10), Y0S[k % 24]) for k in range(NP)])
    out = np.zeros((NT, NP), complex); sp = np.zeros((NT, NP))
    dt = 1 / FPS * 0.9
    for i in range(NT):
        v = vel(z); v = np.where(np.isfinite(v), v, 0)
        out[i] = z; sp[i] = np.abs(v)
        z = z + v * dt
        far = z.real > 3.2
        z[far] = z[far] - 6.6
    return out, sp


PZ, PS = simulate()


def S(z): return np.array([CEN[0] + SC * z.real, CEN[1] + SC * z.imag, 0])


class P076Wing(WonderLoop):
    SUBJECT = "Engineering"
    TOPIC = "How a Wing Flies"
    DURATION = D
    HOOK = ("A wing is shaped and tilted so air rushes faster over the top than underneath. Faster air pushes "
            "less, so the higher pressure below lifts a 400-tonne plane into the sky.")

    def build(self):
        t = self.t
        foil = Polygon(*[S(z) for z in FOIL[::3]], stroke_color=WHITE, stroke_width=3, fill_color=WHITE, fill_opacity=0.9)
        self.reveal(foil, 0.3, 1.0)
        self.reveal(T("wing (cross-section)", size=14, opacity=0.6).move_to(S(complex(0, -0.55))), 1.0)

        def flow():
            tt = t.get_value(); fk = self.k(T_FLOW - 0.4, 1.0); i = min(int(tt * FPS), NT - 1)
            g = VGroup()
            if fk < 1e-3: return g
            j = max(i - 7, 0)
            for k in range(NP):
                a, b = PZ[j, k], PZ[i, k]
                if abs(b - a) > 1.0 or b.real < -3.0 or b.real > 3.0 or S(b)[1] > 2.9 or S(b)[1] < -1.8: continue
                s = np.clip((PS[i, k] - 0.7) / 0.9, 0, 1)
                col = interpolate_color(ManimColor(PINK), ManimColor(CYAN), s)
                g.add(Line(S(a), S(b), stroke_color=col, stroke_width=2.5, stroke_opacity=0.85 * fk))
            return g
        self.add(always_redraw(flow))

        def lift():
            tt = t.get_value(); fk = self.k(9.0)
            if fk < 1e-3: return VGroup()
            base = S(complex(-0.2, 0.3))
            ar = Arrow(base, base + UP * 1.45, buff=0, stroke_width=8, color=GREEN, max_tip_length_to_length_ratio=0.2)
            return VGroup(ar.copy().set_stroke(GREEN, 18, opacity=0.18 * fk), ar.set_opacity(fk), T("lift", size=20, color=GREEN, weight=BOLD).move_to(base + UP * 1.7 + RIGHT * 0.4).set_opacity(fk))
        self.add(always_redraw(lift))
        self.reveal(T("fast air above → lower pressure", size=16, color=CYAN).move_to([0, 3.15, 0]), 5.5)
        self.reveal(T("slower air below → higher pressure", size=16, color=PINK).move_to([0, -2.1, 0]), 6.5)
        self.reveal(legend((CYAN, "fast"), (PINK, "slow"), size=14).move_to([2.9, -1.6, 0]), 4.0)
        eq = MathTex(r"L", "=", r"\tfrac{1}{2}\rho v^2 S\, C_L", font_size=38, color=WHITE)
        eq[0].set_color(GREEN)
        eq.move_to([0, -3.0, 0])
        self.reveal(eq, 10.0)
