import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template2 import *

PY = -0.6                         # pivot height (top of the fulcrum)
BL, BR = -3.3, 3.55                # beam ends


def layout(t):
    """pivot x, left mass (kg), left x, right x"""
    m1 = smooth01((t - 4.8) / 1.6)                 # rock + move pivot
    px = 0.0 + (-1.2 - 0.0) * m1
    lm = 1 + 3 * m1
    lx = -1.8 + (-2.1 + 1.8) * m1
    rx = 1.8 + (2.4 - 1.8) * m1
    m2 = smooth01((t - 9.8) / 1.2)                 # slide the small weight out
    rx += 0.5 * m2
    if t > 12.5:                                   # keep it rocking gently
        rx += 0.25 * (1 - np.cos(0.9 * (t - 12.5))) * 0.5
    return px, lm, lx, rx


def tilt(px, lm, lx, rx):
    tq = 1.0 * (rx - px) - lm * (px - lx)        # >0: right side heavier -> right end goes down
    return -float(np.clip(0.35 * tq, -0.22, 0.22))


def rotp(p, c, a):
    d = np.array(p) - c; ca, sa = np.cos(a), np.sin(a)
    return c + np.array([ca * d[0] - sa * d[1], sa * d[0] + ca * d[1]])


class P133Levers(WonderLoop2):
    SUBJECT = "Physics"
    TOPIC = "Levers"
    HOOK = ("A lever trades distance for force. Put a 4 kg rock close to the pivot and a 1 kg weight four times farther "
            "away, and they balance. Push a little farther out and the heavy rock lifts. That's how a crowbar, a "
            "seesaw and your own arm work.")
    CAPS = [("equal weights, equal distances: balance", WHITE, 0.3, 4.7),
            ("4× the weight balances at ¼ the distance", AMBER, 4.8, 9.6),
            ("go a bit farther out and the heavy rock lifts", GREEN, 9.7, 99)]
    FACTS = [("your arm is a lever: the elbow is the pivot", WHITE),
             ("scissors, bottle openers and wheelbarrows are levers", CYAN),
             ("Archimedes: 'give me a place to stand and I'll move the Earth'", AMBER)]

    def build(self):
        t = self.t
        self.reveal(Line([-3.8, -1.75, 0], [3.8, -1.75, 0], stroke_color=WHITE, stroke_width=3, stroke_opacity=0.5), 0.1)

        def scene():
            tt = t.get_value(); g = VGroup(); a = stage(tt, 0.1, 0.6)
            px, lm, lx, rx = layout(tt)
            ang = tilt(px, lm, lx, rx) * (1 - stage(tt, 4.5, 0.3) * (1 - stage(tt, 6.4, 0.4)))   # stay level while the rock is placed
            c = np.array([px, PY])
            g.add(Polygon([px, PY, 0], [px - 0.45, -1.75, 0], [px + 0.45, -1.75, 0], stroke_width=0).set_fill(WHITE, 0.55 * a))
            e1, e2 = rotp([BL, PY + 0.06], c, ang), rotp([BR, PY + 0.06], c, ang)
            g.add(Line([*e1, 0], [*e2, 0], stroke_color=WHITE, stroke_width=10, stroke_opacity=a))
            # left: block that grows into the 4 kg rock
            s = 0.5 * np.sqrt(lm)
            pl = rotp([lx, PY + 0.12 + s / 2], c, ang)
            g.add(Square(s, stroke_width=0).set_fill(AMBER, 0.9 * a).rotate(ang).move_to([*pl, 0]))
            g.add(fo(L(f"{lm:.0f} kg", 20 if lm < 2 else 24, BLACK, BOLD).move_to([*pl, 0]), a))
            pr = rotp([rx, PY + 0.12 + 0.25], c, ang)
            g.add(Square(0.5, stroke_width=0).set_fill(CYAN, 0.9 * a).rotate(ang).move_to([*pr, 0]))
            g.add(fo(L("1 kg", 18, BLACK, BOLD).move_to([*pr, 0]), a))
            # distances to the pivot, measured along the floor
            kd = stage(tt, 6.6, 0.6)
            if kd > 1e-3:
                for x0, x1, col, txt in ((lx, px, AMBER, f"{px - lx:.1f} m"), (px, rx, CYAN, f"{rx - px:.1f} m")):
                    g.add(DoubleArrow([x0, -2.1, 0], [x1, -2.1, 0], buff=0, stroke_width=3, color=col, tip_length=0.14).set_opacity(kd))
                    g.add(fo(L(txt, 19, col, BOLD).move_to([(x0 + x1) / 2, -2.4, 0]), kd))
            return g
        self.add(fast_redraw(scene))

        def law():
            tt = t.get_value(); k = stage(tt, 7.6, 0.6)
            if k < 1e-3:
                return VGroup()
            px, lm, lx, rx = layout(tt)
            l, r = lm * (px - lx), 1 * (rx - px)
            sym = "=" if abs(l - r) < 0.05 else ("<" if l < r else ">")
            return fo(VGroup(L(f"4 × {px - lx:.1f} = {l:.1f}", 20, AMBER, BOLD), L(sym, 24, WHITE, BOLD),
                             L(f"1 × {rx - px:.1f} = {r:.1f}", 20, CYAN, BOLD)).arrange(RIGHT, buff=0.3).move_to([0, -2.9, 0]), k)
        self.add(fast_redraw(law))
        self.reveal(L("weight × distance from the pivot", 19, WHITE).move_to([0, 2.25, 0]), 8.0)
