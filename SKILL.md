---
name: maths-in-motion
description: Explain one maths or science idea as a seamless 1:1 loop on true black — built step by step from a single time value, six fixed colours, quiet type and a hook that makes people stop.
---

# Maths in Motion

Each piece explains a single idea — why a Fourier series squares off, where the Sierpinski triangle hides in randomness, how one particle interferes with itself — as a loop someone can watch three times without noticing where it starts. It is made for a phone feed and for iBeWonder: calm, exact and beautiful enough to stop a scroll, with no narrator needed.

## The rule that makes it

**Everything on screen is a pure function of one time value, `t`.** A single `ValueTracker` runs from 0 to `DURATION`. Every position, opacity and reveal is computed from it, and the state at `t = DURATION` equals the state at `t = 0`. That is what makes the loop seamless, makes any frame reproducible, and keeps a post to one file.

## The look

- **Canvas:** 1080 × 1080 on true OLED black, `#000000`. The frame is 8 × 8 units with the centre at the origin.
- **Six colours, fixed forever:**

  | Role | Colour |
  |---|---|
  | Background, always | black `#000000` |
  | The hero line or the result | brand green `#53E225` |
  | Text and guides, often dimmed | white `#F4F4F5` |
  | Parts of the idea | cyan `#22D3EE`, amber `#FFB020`, pink `#FF4D8D` |

  Colour means something. A part keeps its colour from start to finish, and the legend says what each colour is.
- **Glow, sparingly:** the hero line gets a soft underglow — the same path drawn wider, at 13 px and 18% opacity, beneath the real stroke. Nothing else glows.
- **Type:** Poppins for words, LaTeX for maths. Captions are at least 20 px at 1080, labels at least 17 px and facts at least 19 px. A small header sits top centre at 50% opacity: `ibewonder · Subject · Topic`.
- **Point clouds:** for thousands of dots, rasterise them into one image (`raster()`) instead of drawing thousands of shapes.

## Composition

There is one idea per post and one visual that carries it. Keep the visual between y = −3.0 and 2.65. Captions go at the top (y = 3.0) and the formula or fact line at the bottom (y = −3.5). Labels say only what a coloured thing is, never extra commentary. Leave black space: if the frame feels busy, the idea isn't clear yet.

## Motion

- **Build in steps.** `stage(t, start, dur)` gives a 0 → 1 smoothstep reveal. `draw()` traces a stroke on, and `reveal()` fades a part in. Introduce one part per beat, roughly every second, in the order you would explain it aloud.
- **Two formats:**
  - **WonderLoop** (`template.py`): build, hold the full scene, then everything fades to black over the last second, so the loop restarts from black.
  - **WonderLoop2** (`template2.py`, for new work): build the idea in about 14 seconds and never fade. Captions change at the top as the idea builds. Once the scene is complete, two or three facts rotate on the bottom line until the end, so something new is always on screen. Finals open and end on the full scene.
- **Physical honesty:** motions follow the real maths — periods divide the loop length exactly, zooms are exponential so speed feels constant, and simulated hits follow the true distribution.
- **Pace:** a trickle, then a flood. Show the first few events slowly enough to follow, then accelerate.

## The hook

Every post carries a `HOOK`: two or three plain sentences for the caption. Lead with something to do or see ("Put 240 dots on a circle…"), then the surprise, then one line about why it matters in the real world. Avoid jargon before the payoff.

## Build it

The source is the WonderLoop studio in [source/](source/README.md):

| File | What it does |
|---|---|
| `brand.py` | The fixed canvas, colours, font and handle. Never edit it per post. |
| `template.py` | `WonderLoop`, plus `T()` text, `legend()`, `stage()`, `outro()`, `draw()`, `reveal()` and `raster()` |
| `template2.py` | `WonderLoop2`, with cached text, `CAPS` and `FACTS`, and `fast_redraw()` for parts that change every frame |
| `space.py` | Shared drawings for the space series: rocket, plume and star streaks |
| `make.py` | Renders with Manim at 60 fps (15 fps with `--draft`), adds music, and writes the cover and caption |
| `posts/` | 210 posts across maths, physics, chemistry, biology, space and engineering |

You need Manim Community with LaTeX, NumPy and FFmpeg. Run `python3 make.py posts/<post>.py --draft` while working.

## Before you ship

- Frame 0 and the last frame match. Play it twice and watch the join.
- No colour beyond the six, and every colour is named in a legend or caption.
- No text smaller than 17 px at 1080.
- The idea reads with the sound off, from the visual and the captions alone.
- The hook makes sense to someone who skipped school maths.

## Prompts

Deliver each post as branded JSON with brand, author, flavour, title and prompt fields. Keep the flavour set to "Maths in Motion" and give each new post its own title. See [Fibonacci Spiral](examples/fibonacci-spiral/fibonacci-spiral.json) and, for the newer format, [Double-Slit Experiment](examples/double-slit/double-slit.json).
