# Maths in Motion

A design by [innocrafted codes](https://codes.innocrafted.com) · [@Augustbuilds](https://x.com/Augustbuilds), made for [iBeWonder](https://innocrafted.com/products/ibewonder).

Maths and science explained as seamless 1:1 loops on true black. One idea per post, built step by step, in six fixed
colours. The studio behind it has made more than two hundred posts, from Fourier series to the double-slit experiment.

![Times tables on a circle](examples/times-tables/poster.webp)

## Features

- Maths and science explained as seamless 1:1 loops on true black, one idea per post.
- Each idea is built step by step, in the order you would explain it aloud.
- Six fixed colours, each with one meaning, and quiet Poppins type with LaTeX formulas.
- Two formats: WonderLoop (build, hold, fade to black) and WonderLoop2 (build, then rotate facts on the bottom line).
- A caption-ready hook for every post.
- A library of 210 posts across maths, physics, chemistry, biology, space and engineering.

## How it's made

- **Python** with **Manim Community**, NumPy and LaTeX. The source is in [source/](source/README.md).
- Every frame is computed from one time value, so the last frame matches the first and the loop never shows a join.
- `brand.py` fixes the canvas, colours and type. `template.py` and `template2.py` give each post the same helpers. `make.py` renders at 60 fps, adds optional music, and writes the cover frame and caption.

## Assets and licences

| Part | Source | Licence |
|---|---|---|
| Posts, templates and renderer | Original | MIT |
| Poppins font | Not bundled. Install it from Google Fonts or drop it into `source/assets/fonts/` | SIL OFL 1.1 |
| Manim Community | pip | MIT |
| Images, video, samples | None. Every visual is drawn by code | — |

## Controls

| Command (inside `source/`) | What it does |
|---|---|
| `python3 make.py posts/<post>.py --draft` | Fast 15 fps preview |
| `python3 make.py posts/<post>.py` | 1080 × 1080 at 60 fps, plus the cover frame and caption |
| `--music track.mp3 --music-vol 0.55` | Lay music under the loop |
| `--repeat 2` | Play the loop twice in one file |

To render any example to a video on your own machine, use [innocrafted-render](https://github.com/Augustbuilds/innocrafted-render): `node render.mjs ../maths-in-motion --list`.

## Use the skill

Give your coding assistant [SKILL.md](SKILL.md) when making an explainer. To use the flavour in a chat, copy an example's
JSON and change the title, scene and hook.

| Example | Watch | JSON prompt |
|---|---|---|
| Times Tables on a Circle | [preview](examples/times-tables/preview.mp4) | [times-tables.json](examples/times-tables/times-tables.json) |
| Fourier Series | [preview](examples/fourier-series/preview.mp4) | [fourier-series.json](examples/fourier-series/fourier-series.json) |
| Fibonacci Spiral | [preview](examples/fibonacci-spiral/preview.mp4) | [fibonacci-spiral.json](examples/fibonacci-spiral/fibonacci-spiral.json) |
| Chaos Game | [preview](examples/chaos-game/preview.mp4) | [chaos-game.json](examples/chaos-game/chaos-game.json) |
| Mandelbrot Set | [preview](examples/mandelbrot/preview.mp4) | [mandelbrot.json](examples/mandelbrot/mandelbrot.json) |
| Double-Slit Experiment | [preview](examples/double-slit/preview.mp4) | [double-slit.json](examples/double-slit/double-slit.json) |

## Render a post

The WonderLoop studio is in [source/](source/README.md): the brand, two templates, the renderer and 210 posts, one file
each. You need Python with Manim Community (and LaTeX), NumPy and FFmpeg.

```bash
cd source
python3 make.py posts/p021_fibonacci_spiral.py --draft
```

## Contribute

To suggest a post, open an issue with the idea and its hook. For an example, include the branded JSON, a poster, a short
preview and the post's source file.

[MIT licence](LICENSE)
