"""WonderLoop2 — format for posts 114+ (after the X review).

Same brand/header as WonderLoop, plus the rules we fixed:
  * no fade-to-black at the end: the full scene stays up (finals open AND end on it, see device hook.py)
  * build the idea in ~14 s (raw), then 2-3 FACTS rotate in the bottom line until the end,
    so something new is on screen until the music stops (~37 s after the 0.75x slow-down)
  * text sizes: captions 20, labels >= 17, facts 19 — readable on a phone, never smaller
  * one caption zone (top, y=3.0), one bottom zone (y=-3.5); visuals live between y=-3.0 and 2.65
Text is cached (Pango is slow), dynamic parts use fast_redraw (swap children, no `become`).
"""
from template import *

_TC = {}


def cached(fn):
    def wrap(*a, **k):
        key = (fn.__name__, a, tuple(sorted(k.items())))
        if key not in _TC:
            _TC[key] = fn(*a, **k)
        return _TC[key].copy()
    return wrap


@cached
def L(text, size=18, color=WHITE, weight=NORMAL):
    """cached brand text (copy is returned, safe to move / fade)."""
    return T(text, size=size, color=color, weight=weight)


@cached
def M(tex, size=36, color=WHITE):
    return MathTex(tex, font_size=size, color=color)


def fast_redraw(func):
    # start EMPTY: whatever is a child when play() starts gets frozen into the moving list
    # and keeps being drawn (ghost of the t=0 state)
    holder = Group()

    def upd(m):
        m.submobjects = [func()]
    holder.add_updater(upd)
    return holder


def fo(m, f):
    """fade a (copied) mobject by f, keeping empty fills empty."""
    return fade_group(m, f) if isinstance(m, VMobject) else m.set_opacity(f)


CAP_Y, BOT_Y = 3.0, -3.5


class WonderLoop2(WonderLoop):
    DURATION = 26.0
    FACT_START = 14.5
    CAPS = []      # build-phase captions: (text, colour, t_in, t_out) at the top
    FACTS = []     # (text, colour) rotating in the bottom line from FACT_START to the end
    CAP_SIZE, FACT_SIZE = 20, 19

    def k(self, start, dur=0.8):
        return stage(self.t.get_value(), start, dur)

    def kf(self):
        return 1.0

    def win(self, t_in, t_out, d=0.5):
        """fade in from t_in, fade out so it is fully gone AT t_out (no overlap with the next caption)"""
        tt = self.t.get_value()
        return stage(tt, t_in, d) * (1 - stage(tt, t_out - 0.4, 0.4))

    def _text_layer(self):
        tt = self.t.get_value(); g = VGroup()
        for s, c, a, b in self.CAPS:
            f = self.win(a, b)
            if f > 1e-3:
                g.add(fo(L(s, self.CAP_SIZE, c, MEDIUM).move_to([0, CAP_Y, 0]), f))
        n = len(self.FACTS)
        if n:
            span = (self.DURATION - self.FACT_START) / n
            for i, (s, c) in enumerate(self.FACTS):
                a = self.FACT_START + i * span
                b = a + span if i < n - 1 else 999
                f = self.win(a, b)
                if f > 1e-3:
                    g.add(fo(L(s, self.FACT_SIZE, c).move_to([0, BOT_Y, 0]), f))
        return g

    def construct(self):
        self.t = ValueTracker(0)
        hd = self.header()
        self.build()
        self.add(fast_redraw(self._text_layer))
        self.add(hd)
        self.play(self.t.animate.set_value(self.DURATION), run_time=self.DURATION, rate_func=linear)
