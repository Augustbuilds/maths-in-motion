"""WonderLoop — the fixed ibeWonder post format.

Post = caption HOOK (goes in the post text) + a seamless 1:1 loop video.
Video = fixed watermark  ibewonder · Subject · Topic
        + one live visual/simulation driven by time t (0 -> DURATION, then repeats exactly)
        + labels / formula / legend that only say what the coloured things are.
Mood (the "meditate" part) = background music added at render time.

A post subclasses WonderLoop, sets the fields, and implements build() using self.t
(a ValueTracker in seconds). Everything must be a pure function of t, and
state at t = DURATION must equal state at t = 0, so the loop is seamless.
"""
import numpy as np
from manim import *

from brand import *


def T(text, size=24, color=WHITE, weight=NORMAL, opacity=1.0, key=None):
    """Brand text. key = {substring: colour}."""
    t = Text(text, font=FONT, font_size=size, color=color, weight=weight, t2c=key or {})
    return t.set_opacity(opacity)


def legend(*items, size=20, buff=0.45):
    """Legend row: items = [(swatch_colour, 'label', dashed?)]."""
    row = VGroup()
    for item in items:
        col, label = item[0], item[1]
        dashed = len(item) > 2 and item[2]
        sw = Line(ORIGIN, RIGHT * 0.34, stroke_color=col, stroke_width=4)
        if dashed:
            sw = DashedLine(ORIGIN, RIGHT * 0.34, dash_length=0.07, stroke_color=col, stroke_width=3)
        row.add(VGroup(sw, T(label, size=size, opacity=0.85)).arrange(RIGHT, buff=0.14))
    return row.arrange(RIGHT, buff=buff)


def smooth01(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


def stage(t, start, dur=0.8):
    """Step-by-step reveal (0 -> 1) from `start` seconds. Use for opacity/draw progress.
    Rule for posts from 006 on: build the scene in steps, hold the full scene,
    then everything fades out together (see outro) so the loop restarts from black."""
    return smooth01((t - start) / dur)


def outro(t, total, fade=1.0):
    """Global fade: 1 while playing, -> 0 over the last `fade` seconds (loop restarts from black)."""
    return 1 - smooth01((t - (total - fade)) / fade)


class WonderLoop(Scene):
    SUBJECT = "Maths"     # Maths | Science | Objects ...
    TOPIC = "Topic"
    HOOK = ""             # post caption (written to out/<post>_caption.txt)
    DURATION = 20.0       # seconds for one seamless loop

    def header(self):
        """Watermark: ibewonder · Subject · Topic — small, quiet, top centre."""
        wm = T(f"{HANDLE}  ·  {self.SUBJECT}  ·  {self.TOPIC}", size=15, weight=MEDIUM, opacity=0.5,
               key={HANDLE: GREEN})
        wm[:len(HANDLE)].set_opacity(0.75)
        return wm.move_to([0, HEADER_Y + 0.05, 0])

    # ---------- step-by-step helpers (posts 006+) ----------
    FADE = 1.0            # seconds of fade-to-black at the end of the loop

    def k(self, start, dur=0.8):
        """visibility factor: step reveal x end fade"""
        tt = self.t.get_value()
        return stage(tt, start, dur) * outro(tt, self.DURATION, self.FADE)

    def kf(self):
        """end-fade only (for always_redraw content that manages its own reveal)"""
        return outro(self.t.get_value(), self.DURATION, self.FADE)

    @staticmethod
    def _base(mob):
        return [(m, m.get_stroke_opacity(), m.get_fill_opacity())
                for m in mob.get_family() if isinstance(m, VMobject)]

    def reveal(self, mob, start, dur=0.8):
        """fade a static mobject in at `start`; it fades out with the loop end."""
        base = self._base(mob)
        def upd(_):
            f = self.k(start, dur)
            for m, so, fo in base:
                m.set_stroke(opacity=so * f, family=False); m.set_fill(opacity=fo * f, family=False)
        mob.add_updater(upd); upd(mob); self.add(mob)
        return mob

    def draw(self, mob, start, dur=0.9):
        """draw a stroked mobject on (like Create) at `start`."""
        ref = mob.copy(); base = self._base(ref)
        pairs = list(zip([m for m in mob.get_family() if isinstance(m, VMobject)], base))
        def upd(_):
            a = max(stage(self.t.get_value(), start, dur), 1e-4)
            f = self.kf() * (1 if a > 1e-3 else 0)
            for m, (r, so, fo) in pairs:
                if len(r.points): m.pointwise_become_partial(r, 0, a)
                m.set_stroke(opacity=so * f, family=False); m.set_fill(opacity=fo * f, family=False)
        mob.add_updater(upd); upd(mob); self.add(mob)
        return mob

    def build(self):
        raise NotImplementedError

    def construct(self):
        self.t = ValueTracker(0)
        self.add(self.header())
        self.build()
        self.play(self.t.animate.set_value(self.DURATION), run_time=self.DURATION, rate_func=linear)


def raster(points, colors, x_range, y_range, px_per_unit=135, dot=2):
    """Fast point-cloud -> ImageMobject (for thousands of dots). points: (N,2) in scene units."""
    w = int((x_range[1] - x_range[0]) * px_per_unit); h = int((y_range[1] - y_range[0]) * px_per_unit)
    img = np.zeros((h, w, 4), dtype=np.uint8)
    if len(points):
        xs = ((points[:, 0] - x_range[0]) * px_per_unit).astype(int)
        ys = ((y_range[1] - points[:, 1]) * px_per_unit).astype(int)
        for dx in range(dot):
            for dy in range(dot):
                xx = np.clip(xs + dx, 0, w - 1); yy = np.clip(ys + dy, 0, h - 1)
                img[yy, xx] = colors
    im = ImageMobject(img)
    im.set_resampling_algorithm(RESAMPLING_ALGORITHMS["nearest"])
    im.stretch_to_fit_width(x_range[1] - x_range[0]).stretch_to_fit_height(y_range[1] - y_range[0])
    im.move_to([(x_range[0] + x_range[1]) / 2, (y_range[0] + y_range[1]) / 2, 0])
    return im


def rgba(hex_color, a=255):
    c = ManimColor(hex_color).to_rgb()
    return np.array([int(c[0] * 255), int(c[1] * 255), int(c[2] * 255), a], dtype=np.uint8)


def redraw_group(func):
    """always_redraw for Groups / ImageMobjects (which can't 'become')."""
    holder = Group(func())
    def upd(m):
        m.submobjects = [func()]
    holder.add_updater(upd)
    return holder


def fade_group(g, f):
    """multiply every part's stroke/fill opacity by f (unlike set_opacity, keeps empty fills empty)."""
    for m in g.get_family():
        if isinstance(m, VMobject):
            m.set_stroke(opacity=m.get_stroke_opacity() * f, family=False)
            m.set_fill(opacity=m.get_fill_opacity() * f, family=False)
    return g
