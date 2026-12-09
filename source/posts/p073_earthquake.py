import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template import *

EC = np.array([0, 0.45, 0]); RE = 2.2; RC = 1.2
FOC = EC + UP * (RE - 0.12)
VP, VS = 0.8, 0.5
T_Q = 3.0
D = 19.0
STA = [np.deg2rad(a) for a in (50, 15, -30, -90, 210, 165, 130)]


def crosses_core(p):
    """does the straight path focus->p pass through the core?"""
    a = FOC[:2] - EC[:2]; b = p[:2] - EC[:2]; d = b - a
    tt = np.clip(-np.dot(a, d) / (np.dot(d, d) + 1e-9), 0, 1)
    return np.linalg.norm(a + tt * d) < RC


def front(r, is_s):
    pts = []; runs = []
    for th in np.linspace(0, TAU, 360):
        p = FOC + r * np.array([np.cos(th), np.sin(th), 0])
        ok = np.linalg.norm(p - EC) < RE
        if is_s and ok: ok = not crosses_core(p)
        if ok: pts.append(p)
        elif pts: runs.append(pts); pts = []
    if pts: runs.append(pts)
    return runs


class P073Earthquake(WonderLoop):
    SUBJECT = "Earth Science"
    TOPIC = "Earthquake Waves"
    DURATION = D
    HOOK = ("Every earthquake sends two kinds of waves through the planet. The fast P-waves pass through "
            "everything; the slower S-waves can't cross liquid. That shadow is how we discovered Earth's liquid core.")

    def build(self):
        t = self.t
        self.reveal(Circle(radius=RE, stroke_color=WHITE, stroke_width=3, fill_color=WHITE, fill_opacity=0.04).move_to(EC), 0.3)
        self.reveal(Circle(radius=RC, stroke_color=AMBER, stroke_width=2.5, fill_color=AMBER, fill_opacity=0.12).move_to(EC), 0.8)
        self.reveal(T("liquid outer core", size=15, color=AMBER).move_to(EC), 1.1)
        self.reveal(T("mantle", size=14, opacity=0.5).move_to(EC + DOWN * 1.7), 1.1)

        def quake():
            tt = t.get_value(); fk = self.k(T_Q - 0.8)
            pulse = 1 + 0.4 * np.sin(12 * tt) * stage(tt, T_Q, 0.2) * (1 - stage(tt, T_Q + 1.0, 0.5))
            return VGroup(Dot(FOC, radius=0.2 * pulse, color=GREEN).set_opacity(0.25 * fk), Dot(FOC, radius=0.09, color=GREEN).set_opacity(fk))
        self.add(always_redraw(quake))
        self.reveal(T("earthquake", size=15, color=GREEN).move_to(FOC + UP * 0.4 + RIGHT * 0.9), T_Q - 0.6)

        def waves():
            tt = t.get_value(); fk = self.kf(); g = VGroup()
            if tt < T_Q: return g
            for v, col, is_s in ((VP, CYAN, False), (VS, PINK, True)):
                for k in range(3):
                    r = v * (tt - T_Q) - k * 0.22
                    if r <= 0.02 or r > 2 * RE: continue
                    op = (1 - k * 0.35) * fk * (1 - r / (2 * RE)) ** 0.5
                    for run in front(r, is_s):
                        if len(run) > 1: g.add(VMobject(stroke_color=col, stroke_width=5).set_points_as_corners(run).set_stroke(opacity=op))
            return g
        self.add(always_redraw(waves))

        def stations():
            tt = t.get_value(); fk = self.k(1.6); g = VGroup()
            for a in STA:
                p = EC + RE * np.array([np.cos(a), np.sin(a), 0])
                d = np.linalg.norm(p - FOC)
                gotp = tt > T_Q + d / VP; shadow = crosses_core(p); gots = (tt > T_Q + d / VS) and not shadow
                g.add(Square(0.16, stroke_color=WHITE, stroke_width=1.5, fill_color=PINK if gots else (CYAN if gotp else WHITE),
                             fill_opacity=0.95 if gotp else 0.2).move_to(p).set_opacity(fk))
            return g
        self.add(always_redraw(stations))
        self.reveal(legend((CYAN, "P-waves · fast · pass through liquid"), (PINK, "S-waves · slow · blocked by liquid"), size=14).arrange(DOWN, aligned_edge=LEFT, buff=0.12).move_to([0, -2.35, 0]), T_Q + 0.5)
        self.reveal(T("no S-waves on the far side → the core must be liquid", size=16, color=GREEN).move_to([0, -3.3, 0]), T_Q + 7.0)
