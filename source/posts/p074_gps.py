import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template import *

RX = np.array([0.35, 0.2, 0])
SATS = [np.array([-2.9, 2.55, 0]), np.array([3.0, 2.3, 0]), np.array([-0.4, -2.25, 0])]
COLS = [CYAN, PINK, AMBER]
T_S = [2.2, 5.6, 9.0]
GROW = 1.8
D = 19.0


class P074GPS(WonderLoop):
    SUBJECT = "Technology"
    TOPIC = "How GPS Works"
    DURATION = D
    HOOK = ("Your phone listens to satellites. Each signal says when it was sent, so your phone knows how far away "
            "each satellite is. One distance gives a circle, two give two points, three give your exact spot.")

    def build(self):
        t = self.t
        grid = VGroup(*[Line([x, -2.6, 0], [x, 3.0, 0]) for x in np.arange(-3.6, 3.7, 0.6)], *[Line([-3.8, y, 0], [3.8, y, 0]) for y in np.arange(-2.4, 3.0, 0.6)]).set_stroke(WHITE, 0.8, opacity=0.08)
        self.reveal(grid, 0.3)
        for i, (s, c) in enumerate(zip(SATS, COLS)):
            icon = VGroup(Square(0.2, stroke_width=0, fill_color=c, fill_opacity=1), Rectangle(width=0.5, height=0.08, stroke_width=0, fill_color=c, fill_opacity=0.6)).move_to(s)
            self.reveal(icon, T_S[i] - 0.8)
            self.reveal(T(f"satellite {i + 1}", size=14, color=c).move_to(s + DOWN * 0.3 + (RIGHT * 0.2 if s[0] < 2 else LEFT * 0.3)), T_S[i] - 0.6)

        def circles():
            tt = t.get_value(); fk = self.kf(); g = VGroup()
            for s, c, st in zip(SATS, COLS, T_S):
                a = stage(tt, st, GROW)
                if a < 1e-3: continue
                r = np.linalg.norm(RX - s) * a
                g.add(Circle(radius=r, stroke_color=c, stroke_width=3, stroke_opacity=0.85 * fk).move_to(s))
                # signal pulses travelling out
                for k in range(3):
                    rr = ((tt - st) * 1.6 + k * 0.5) % max(np.linalg.norm(RX - s), 0.1)
                    g.add(Circle(radius=rr, stroke_color=c, stroke_width=1.2, stroke_opacity=0.25 * fk * (1 - rr / np.linalg.norm(RX - s))).move_to(s))
            return g
        self.add(always_redraw(circles))

        def you():
            tt = t.get_value(); fk = self.kf(); g = VGroup()
            two = stage(tt, T_S[1] + GROW, 0.4) * (1 - stage(tt, T_S[2] + GROW, 0.4))
            # second intersection of circles 1 & 2
            a, b = SATS[0][:2], SATS[1][:2]; r1 = np.linalg.norm(RX[:2] - a); r2 = np.linalg.norm(RX[:2] - b)
            d = np.linalg.norm(b - a); x = (d ** 2 + r1 ** 2 - r2 ** 2) / (2 * d); h = np.sqrt(max(r1 ** 2 - x ** 2, 0))
            e = (b - a) / d; n = np.array([-e[1], e[0]])
            for p in (a + e * x + n * h, a + e * x - n * h):
                g.add(Dot([p[0], p[1], 0], radius=0.1, color=WHITE).set_opacity(two * fk))
            one = stage(tt, T_S[2] + GROW, 0.5)
            g.add(Dot(RX, radius=0.35, color=GREEN).set_opacity(0.2 * one * fk), Dot(RX, radius=0.14, color=GREEN).set_opacity(one * fk),
                  T("you are here", size=17, color=GREEN, weight=BOLD).move_to(RX + RIGHT * 1.15 + UP * 0.05).set_opacity(one * fk))
            return g
        self.add(always_redraw(you))

        def cap():
            tt = t.get_value(); fk = self.kf(); g = VGroup()
            msgs = [(T_S[0] + GROW, T_S[1] + GROW, "1 satellite: you're somewhere on this circle", CYAN),
                    (T_S[1] + GROW, T_S[2] + GROW, "2 satellites: one of two points", PINK),
                    (T_S[2] + GROW, D, "3 satellites: exactly one spot", GREEN)]
            for a, b, m, c in msgs:
                o = stage(tt, a, 0.4) * (1 - stage(tt, b, 0.3))
                g.add(T(m, size=17, color=c, weight=MEDIUM).move_to([0, 3.2, 0]).set_opacity(o * fk))
            return g
        self.add(always_redraw(cap))
        eq = MathTex(r"\text{distance}", "=", r"c", r"\times", r"\text{travel time}", font_size=34, color=WHITE)
        eq[2].set_color(GREEN)
        eq.move_to([0, -3.05, 0])
        self.reveal(eq, 3.8)
        self.reveal(T("real GPS uses a 4th satellite to fix your clock", size=14, opacity=0.55).move_to([0, -3.6, 0]), T_S[2] + GROW + 1.0)
