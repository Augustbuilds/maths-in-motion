import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template import *

BX0, BX1, BY = -3.3, 3.3, -0.75
UW = (BX1 - BX0) / 15            # 15 cells: pH 0..14
BEAK = np.array([0, 1.75, 0]); BW, BH = 2.3, 1.75
T_SWEEP = 8.0
D = 20.0

rng = np.random.default_rng(3)
PTS = rng.random((40, 2)); FX = rng.integers(1, 4, 40); FY = rng.integers(1, 4, 40); PH0 = rng.random((40, 2))


def ph_at(t):
    if t < T_SWEEP: return 7.0
    s = (t - T_SWEEP) / 9.0
    if s >= 1: return 7.0
    # 7 -> 2 -> 13 -> 7, easing
    keys = [7, 2, 13, 7]
    k = min(int(s * 3), 2); f = smooth01(s * 3 - k)
    return keys[k] + (keys[k + 1] - keys[k]) * f


def cell_col(i):
    if i <= 7:
        return interpolate_color(ManimColor(PINK), ManimColor(GREEN), i / 7)
    return interpolate_color(ManimColor(GREEN), ManimColor(CYAN), (i - 7) / 7)


def x_of(ph):
    return BX0 + (ph + 0.5) * UW


class P018PhScale(WonderLoop):
    SUBJECT = "Chemistry"
    TOPIC = "The pH Scale"
    DURATION = D
    HOOK = ("Lemon juice, pure water, bleach: one number tells you how acidic they are. And every step on the "
            "pH scale is 10 times stronger than the last. pH 2 is 100,000× more acidic than water.")

    def build(self):
        t = self.t
        for i in range(15):
            cell = Rectangle(width=UW * 0.94, height=0.42, stroke_width=0, fill_color=cell_col(i), fill_opacity=0.9)
            cell.move_to([x_of(i), BY, 0])
            self.reveal(cell, 0.3 + 0.07 * i, 0.35)
            self.reveal(MathTex(str(i), font_size=24, color=WHITE).set_opacity(0.8).move_to([x_of(i), BY + 0.42, 0]), 1.5 + 0.03 * i)
        self.reveal(T("acidic", size=18, color=PINK, weight=MEDIUM).move_to([x_of(1.5), BY - 0.5, 0]), 2.4)
        self.reveal(T("neutral", size=18, color=GREEN, weight=MEDIUM).move_to([x_of(7), BY - 0.5, 0]), 2.4)
        self.reveal(T("basic", size=18, color=CYAN, weight=MEDIUM).move_to([x_of(12.5), BY - 0.5, 0]), 2.4)
        ex = [(2, "lemon", 0), (5, "coffee", 1), (7, "pure water", 0), (9, "baking soda", 1), (13, "bleach", 0)]
        for ph, name, row in ex:
            y = BY - 0.95 - 0.36 * row
            tick = Line([x_of(ph), BY - 0.24, 0], [x_of(ph), y + 0.14, 0], stroke_color=WHITE, stroke_width=1, stroke_opacity=0.35)
            self.reveal(VGroup(tick, T(name, size=15, opacity=0.8).move_to([x_of(ph), y, 0])), 3.1 + 0.2 * ex.index((ph, name, row)))

        # beaker
        beaker = VMobject(stroke_color=WHITE, stroke_width=3, stroke_opacity=0.85).set_points_as_corners(
            [BEAK + np.array([-BW / 2, BH / 2 + 0.15, 0]), BEAK + np.array([-BW / 2, -BH / 2, 0]),
             BEAK + np.array([BW / 2, -BH / 2, 0]), BEAK + np.array([BW / 2, BH / 2 + 0.15, 0])])
        self.draw(beaker, 4.3, 0.8)

        def liquid():
            tt = t.get_value(); f = self.k(4.8)
            ph = ph_at(tt)
            col = cell_col(ph) if ph <= 14 else CYAN
            g = VGroup(Rectangle(width=BW - 0.06, height=BH - 0.08, stroke_width=0, fill_color=col, fill_opacity=0.12 * f)
                       .move_to(BEAK + DOWN * 0.04))
            # ions: H+ count grows as pH falls, OH- grows as pH rises
            nh = int(round(2 + 18 * ((14 - ph) / 14) ** 2.2))
            no = int(round(2 + 18 * (ph / 14) ** 2.2))
            fi = self.k(5.4)
            for idx in range(nh + no):
                if idx >= 40: break
                x = (np.abs(((PTS[idx, 0] + FX[idx] * tt / 20 + PH0[idx, 0]) % 2) - 1))
                y = (np.abs(((PTS[idx, 1] + FY[idx] * tt / 23 + PH0[idx, 1]) % 2) - 1))
                p = BEAK + np.array([(x - 0.5) * (BW - 0.35), (y - 0.5) * (BH - 0.35) - 0.03, 0])
                is_h = idx < nh
                g.add(Dot(p, radius=0.075 if is_h else 0.09, color=PINK if is_h else CYAN).set_opacity(fi))
            return g
        self.add(always_redraw(liquid))

        # marker + readout
        def marker():
            tt = t.get_value(); f = self.k(6.0)
            ph = ph_at(tt)
            x = BX0 + (ph + 0.5) * UW
            tri = Triangle(color=WHITE, fill_opacity=1, stroke_width=0).scale(0.11).rotate(PI).move_to([x, BY + 0.78, 0])
            state = "acidic" if ph < 6.5 else ("basic" if ph > 7.5 else "neutral")
            col = PINK if ph < 6.5 else (CYAN if ph > 7.5 else GREEN)
            num = DecimalNumber(ph, num_decimal_places=1, font_size=40, color=col)
            lab = MathTex(r"\mathrm{pH} =", font_size=40, color=col)
            ro = VGroup(lab, num).arrange(RIGHT, buff=0.12)
            st = T(state, size=18, color=col, weight=MEDIUM)
            box = VGroup(ro, st).arrange(DOWN, buff=0.1).move_to([2.85, 1.75, 0])
            return VGroup(tri, box).set_opacity(f)
        self.add(always_redraw(marker))

        leg = VGroup(VGroup(Dot(radius=0.075, color=PINK), MathTex(r"\mathrm{H^+}", font_size=28, color=PINK)).arrange(RIGHT, buff=0.1),
                     VGroup(Dot(radius=0.09, color=CYAN), MathTex(r"\mathrm{OH^-}", font_size=28, color=CYAN)).arrange(RIGHT, buff=0.1)
                     ).arrange(DOWN, aligned_edge=LEFT, buff=0.18).move_to([-2.85, 1.75, 0])
        self.reveal(leg, 5.4)

        eq = MathTex(r"\mathrm{pH}", "=", r"-\log", r"[\mathrm{H^+}]", font_size=40, color=WHITE)
        eq[0].set_color(GREEN); eq[3].set_color(PINK)
        eq.move_to([-1.3, -2.95, 0])
        self.reveal(eq, 6.8)
        self.reveal(T("each step = 10× stronger", size=17, color=WHITE, opacity=0.7).move_to([1.95, -2.95, 0]), 7.3)
