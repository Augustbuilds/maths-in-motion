import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template import *

D = 16.0                     # loop length (s)
K = 500.0                    # P x V (kPa·L)
V_MAX, V_MIN = 10.0, 5.0

# cylinder geometry (screen units)
X_L = -3.25                  # inner left wall
Y_B, Y_T = 1.2, 2.85         # inner bottom / top
L_MAX = 5.5                  # inner length at V_MAX
PAD = 0.07                   # molecule radius margin

rng = np.random.default_rng(7)
NM = 64
U0 = rng.random(NM); W0 = rng.random(NM)
KX = rng.integers(7, 15, NM)         # whole number of x-bounce cycles per loop -> seamless
KY = rng.integers(9, 21, NM)         # whole number of y-bounce cycles per loop


def vol(t):
    return (V_MAX + V_MIN) / 2 + (V_MAX - V_MIN) / 2 * np.cos(TAU * t / D)


def length(t):
    return L_MAX * vol(t) / V_MAX


# phase that makes molecule speed constant (so hits/second grow as the box shrinks)
_G = np.linspace(0, D, 4001)
_PHI = np.concatenate([[0], np.cumsum(1 / length(_G[:-1]) * (D / 4000))])
_PHI /= _PHI[-1]


def rho(t):
    return np.interp(t % D, _G, _PHI)


def tri(x):
    return 1 - np.abs(2 * (x % 1) - 1)


def molecules(t):
    L = length(t)
    u = tri(U0 + KX * rho(t))
    w = tri(W0 + KY * t / D)
    xs = X_L + PAD + u * (L - 2 * PAD)
    ys = Y_B + PAD + w * (Y_T - Y_B - 2 * PAD)
    return xs, ys, u


class P004BoylesLaw(WonderLoop):
    SUBJECT = "Science"
    TOPIC = "Boyle's Law"
    DURATION = D
    HOOK = ("Squeeze a gas into half the space and it pushes back twice as hard. The molecules don't get "
            "stronger, they just hit the walls more often. That's Boyle's Law: P × V stays constant.")

    def build(self):
        t = self.t

        # ---------- cylinder ----------
        wall = dict(stroke_color=WHITE, stroke_width=3.5, stroke_opacity=0.85)
        top = Line([X_L - 0.06, Y_T + 0.06, 0], [X_L + L_MAX + 0.45, Y_T + 0.06, 0], **wall)
        bot = Line([X_L - 0.06, Y_B - 0.06, 0], [X_L + L_MAX + 0.45, Y_B - 0.06, 0], **wall)
        left = Line([X_L - 0.06, Y_B - 0.06, 0], [X_L - 0.06, Y_T + 0.06, 0], **wall)

        def gas():
            L = length(t.get_value())
            return Rectangle(width=L, height=Y_T - Y_B, stroke_width=0, fill_color=CYAN,
                             fill_opacity=0.07).move_to([X_L + L / 2, (Y_B + Y_T) / 2, 0])

        def piston():
            xp = X_L + length(t.get_value())
            head = Rectangle(width=0.13, height=Y_T - Y_B, stroke_width=0, fill_color=WHITE,
                             fill_opacity=0.92).move_to([xp + 0.065, (Y_B + Y_T) / 2, 0])
            rod = Line([xp + 0.13, (Y_B + Y_T) / 2, 0], [xp + 1.05, (Y_B + Y_T) / 2, 0],
                       stroke_color=WHITE, stroke_width=6, stroke_opacity=0.6)
            grip = RoundedRectangle(corner_radius=0.04, width=0.12, height=0.62, stroke_width=0,
                                    fill_color=WHITE, fill_opacity=0.6).move_to([xp + 1.1, (Y_B + Y_T) / 2, 0])
            return VGroup(rod, grip, head)

        mols = VGroup(*[VGroup(Dot(radius=0.085, color=CYAN).set_opacity(0.18),
                               Dot(radius=0.042, color=CYAN)) for _ in range(NM)])

        def move(m):
            xs, ys, _ = molecules(t.get_value())
            for g, x, y in zip(m, xs, ys):
                g.move_to([x, y, 0])
        mols.add_updater(move); move(mols)

        # wall hits = pressure (pink flash where a molecule meets a wall)
        def hits():
            tt = t.get_value(); L = length(tt)
            xs, ys, u = molecules(tt)
            g = VGroup()
            for y, uu in zip(ys, u):
                for edge, x in ((0.0, X_L - 0.02), (1.0, X_L + L - 0.02)):
                    d = abs(uu - edge)
                    if d < 0.05:
                        a = 1 - d / 0.05
                        seg = Line([x, y - 0.13, 0], [x, y + 0.13, 0], stroke_color=PINK, stroke_width=6, stroke_opacity=a)
                        g.add(seg.copy().set_stroke(PINK, 16, opacity=0.25 * a), seg)
            return g

        cap = T("each dot = a gas molecule  ·  each pink flash = a hit on the wall",
                size=16, opacity=0.6).move_to([-0.1, 0.78, 0])

        # ---------- readouts (left) ----------
        def row(sym, col, unit, fn, places, y):
            lab = MathTex(sym, "=", font_size=40, color=col)
            num = DecimalNumber(fn(0), num_decimal_places=places, font_size=40, color=col)
            u = T(unit, size=20, color=col, opacity=0.75)
            g = VGroup(lab, num, u)
            def upd(m):  # anchored on the left edge so digits never jump
                num.set_value(fn(t.get_value()))
                lab.move_to([-3.55, y, 0], aligned_edge=LEFT)
                num.next_to(lab, RIGHT, buff=0.14)
                u.next_to(num, RIGHT, buff=0.12).align_to(num, DOWN)
            g.add_updater(upd); upd(g)
            return g

        rv = row("V", CYAN, "litres", vol, 2, -0.2)
        rp = row("P", PINK, "kPa", lambda tt: K / vol(tt), 1, -0.95)
        sep = Line([-3.55, -1.5, 0], [-0.75, -1.5, 0], stroke_color=WHITE, stroke_width=1, stroke_opacity=0.25)
        law = MathTex(r"P \times V", "=", r"500", font_size=46, color=GREEN).move_to([-3.55, -2.05, 0], aligned_edge=LEFT)
        const = T("stays constant", size=18, color=GREEN, opacity=0.8).next_to(law, DOWN, buff=0.14, aligned_edge=LEFT)
        temp = T("(same gas, same temperature)", size=15, opacity=0.5).next_to(const, DOWN, buff=0.1, aligned_edge=LEFT)

        # ---------- P–V graph (right) ----------
        ax = Axes(x_range=[0, 12, 5], y_range=[0, 120, 50], x_length=3.3, y_length=3.0,
                  axis_config=dict(stroke_color=WHITE, stroke_width=2, stroke_opacity=0.7,
                                   include_tip=True, tip_length=0.14, tip_width=0.14),
                  ).move_to([2.05, -1.55, 0])
        xl = MathTex("V", font_size=30, color=CYAN).next_to(ax.x_axis.get_end(), DOWN, buff=0.12)
        yl = MathTex("P", font_size=30, color=PINK).next_to(ax.y_axis.get_end(), LEFT, buff=0.12)
        full = ax.plot(lambda v: K / v, x_range=[4.3, 12], color=GREEN, stroke_width=2.5).set_stroke(opacity=0.3)
        work = ax.plot(lambda v: K / v, x_range=[V_MIN, V_MAX], color=GREEN, stroke_width=5)
        work_glow = work.copy().set_stroke(GREEN, 13, opacity=0.18)
        curve_lbl = MathTex(r"P = \tfrac{k}{V}", font_size=30, color=GREEN).move_to(ax.c2p(9.6, 88))
        ticks = VGroup(
            MathTex("5", font_size=26, color=WHITE).set_opacity(0.65).next_to(ax.c2p(5, 0), DOWN, buff=0.1),
            MathTex("10", font_size=26, color=WHITE).set_opacity(0.65).next_to(ax.c2p(10, 0), DOWN, buff=0.1),
            MathTex("50", font_size=26, color=WHITE).set_opacity(0.65).next_to(ax.c2p(0, 50), LEFT, buff=0.1),
            MathTex("100", font_size=26, color=WHITE).set_opacity(0.65).next_to(ax.c2p(0, 100), LEFT, buff=0.1),
        )

        def marker():
            v = vol(t.get_value()); p = K / v; pt = ax.c2p(v, p)
            return VGroup(
                DashedLine(ax.c2p(v, 0), pt, dash_length=0.06, stroke_color=CYAN, stroke_width=2, stroke_opacity=0.8),
                DashedLine(ax.c2p(0, p), pt, dash_length=0.06, stroke_color=PINK, stroke_width=2, stroke_opacity=0.8),
                Dot(pt, radius=0.14, color=WHITE).set_opacity(0.15),
                Dot(pt, radius=0.075, color=WHITE),
            )

        self.add(always_redraw(gas), top, bot, left, mols, always_redraw(hits), always_redraw(piston), cap,
                 rv, rp, sep, law, const, temp,
                 ax, xl, yl, ticks, full, work_glow, work, curve_lbl, always_redraw(marker))
