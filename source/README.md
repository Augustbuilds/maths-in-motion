# WonderLoop studio

The engine behind Maths in Motion: every post is one Python file that becomes a seamless 1:1 loop.

```
brand.py       the fixed brand: 1080 × 1080, true black, six colours, Poppins, the header handle
template.py    WonderLoop: build step by step, hold, fade to black so the loop restarts cleanly (posts 1–113)
template2.py   WonderLoop2: build in ~14 s, then rotate 2–3 facts on the bottom line; no fade (posts 114+)
space.py       shared drawings for the space and rocketry posts: rocket, plume, star streaks
make.py        renders a post with Manim, adds optional music, writes the caption and a cover frame
posts/         210 posts, one file each
```

## Set up

Python 3.10+, [Manim Community](https://docs.manim.community/) v0.18 or newer (with LaTeX for the formulas), NumPy and
FFmpeg. Put the Poppins `.ttf` files in `assets/fonts/` or install Poppins on your system.

## Render

```bash
python3 make.py posts/p021_fibonacci_spiral.py --draft          # fast 15 fps preview
python3 make.py posts/p021_fibonacci_spiral.py                  # 1080 × 1080, 60 fps
python3 make.py posts/p021_fibonacci_spiral.py --music music/track.mp3 --repeat 2
```

The video, its cover frame and the caption (the post's `HOOK`) are written to `out/`.

## Write a post

Subclass `WonderLoop2`, set `SUBJECT`, `TOPIC`, `HOOK`, `CAPS` and `FACTS`, and build everything in `build()` as a
function of `self.t`. The [skill](../SKILL.md) has the rules.
