import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template import *

SOMA = np.array([-2.75, 1.5, 0]); AX0 = SOMA + RIGHT * 0.5; AX1 = np.array([2.9, 1.5, 0])
NODES = np.linspace(AX0[0] + 0.35, AX1[0] - 0.2, 8)
FIRES = [3.6, 8.2, 12.0]
TRAVEL = 1.6
GY0, GH = -1.55, 1.4
D = 19.0


def spike_pos(t, t0):
    a = (t - t0) / TRAVEL
    if a < 0 or a > 1: return None
    k = a * (len(NODES) - 1)
    i = int(k); f = k - i
    f = smooth01(np.clip((f - 0.55) / 0.45, 0, 1))          # sits at a node, then jumps (saltatory)
    return NODES[i] + (NODES[min(i + 1, len(NODES) - 1)] - NODES[i]) * f


def vm(t):
    v = -70.0
    for t0 in FIRES:
        s = t - t0
        if 0 <= s < 1.2:
            v = -70 + 110 * np.exp(-((s - 0.12) / 0.07) ** 2) - 12 * np.exp(-((s - 0.35) / 0.15) ** 2)
    return v


class P069Neuron(WonderLoop):
    SUBJECT = "Biology"
    TOPIC = "Neuron Firing"
    DURATION = D
    HOOK = ("Every thought you have is an electrical spike racing down a nerve cell at up to 120 metres per "
            "second, jumping gap to gap along its insulated wire. Your brain has 86 billion of these.")

    def build(self):
        t = self.t
        dend = VGroup()
        for a in np.linspace(PI * 0.55, PI * 1.45, 5):
            p1 = SOMA + 0.45 * np.array([np.cos(a), np.sin(a), 0]); p2 = SOMA + 1.0 * np.array([np.cos(a), np.sin(a), 0])
            dend.add(Line(p1, p2), Line(p2, p2 + 0.35 * np.array([np.cos(a + 0.5), np.sin(a + 0.5), 0])), Line(p2, p2 + 0.35 * np.array([np.cos(a - 0.5), np.sin(a - 0.5), 0])))
        dend.set_stroke(CYAN, 3, opacity=0.8)
        self.draw(dend, 0.9, 1.0)
        self.reveal(Circle(radius=0.45, stroke_color=CYAN, stroke_width=3, fill_color=CYAN, fill_opacity=0.2).move_to(SOMA), 0.3)
        self.draw(Line(AX0, AX1, stroke_color=WHITE, stroke_width=3, stroke_opacity=0.6), 1.5, 1.0)
        myelin = VGroup(*[RoundedRectangle(corner_radius=0.08, width=(NODES[1] - NODES[0]) * 0.72, height=0.26, stroke_width=0, fill_color=WHITE, fill_opacity=0.25)
                          .move_to([(NODES[i] + NODES[i + 1]) / 2, AX0[1], 0]) for i in range(len(NODES) - 1)])
        self.reveal(myelin, 2.1)
        term = VGroup(*[Line(AX1, AX1 + 0.5 * np.array([np.cos(a), np.sin(a), 0])) for a in (-0.6, 0, 0.6)]).set_stroke(WHITE, 3, opacity=0.6)
        self.reveal(term, 2.4)
        for s, p, st in (("dendrites: receive", SOMA + UP * 1.35 + LEFT * 0.3, 1.0), ("axon: carries the signal", np.array([0.1, 2.05, 0]), 2.0),
                         ("myelin: insulation", np.array([0.1, 0.95, 0]), 2.4), ("pass it on", AX1 + UP * 0.7 + LEFT * 0.1, 2.6)):
            self.reveal(T(s, size=14, opacity=0.7).move_to(p), st)

        def spikes():
            tt = t.get_value(); fk = self.kf(); g = VGroup()
            for t0 in FIRES:
                x = spike_pos(tt, t0)
                if x is None: continue
                p = np.array([x, AX0[1], 0])
                g.add(Dot(p, radius=0.32, color=AMBER).set_opacity(0.2 * fk), Dot(p, radius=0.13, color=AMBER).set_opacity(fk))
            return g
        self.add(always_redraw(spikes))

        ax = Axes(x_range=[0, 6, 1], y_range=[-80, 50, 40], x_length=6.2, y_length=GH,
                  axis_config=dict(stroke_color=WHITE, stroke_width=1.5, stroke_opacity=0.45, include_tip=False, include_ticks=False)).move_to([0.2, GY0, 0])
        self.draw(ax.copy(), 3.0, 0.7)
        self.reveal(VGroup(T("+40 mV", size=12, opacity=0.5).next_to(ax.c2p(0, 40), LEFT, buff=0.08), T("−70 mV", size=12, opacity=0.5).next_to(ax.c2p(0, -70), LEFT, buff=0.08)), 3.0)

        def volt():
            tt = t.get_value(); fk = self.kf(); g = VGroup()
            if tt < 3.0: return g
            ts = np.linspace(max(3.0, tt - 6), tt, 240)
            pts = [ax.c2p(6 - (tt - x), vm(x)) for x in ts]
            c = VMobject(stroke_color=GREEN, stroke_width=3.5).set_points_as_corners(pts)
            return g.add(c.copy().set_stroke(GREEN, 10, opacity=0.15 * fk), c.set_stroke(opacity=fk))
        self.add(always_redraw(volt))
        self.reveal(T("voltage at the cell: a spike is all-or-nothing", size=15, color=GREEN).move_to([0, GY0 + GH / 2 + 0.3, 0]), 3.4)
        self.reveal(T("up to 120 m/s · 86 billion neurons in your brain", size=16, opacity=0.75).move_to([0, -3.2, 0]), 9.0)
