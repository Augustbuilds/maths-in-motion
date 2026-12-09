# Maths in Motion

An [innocrafted codes](https://github.com/Augustian24/innocrafted-codes) design skill by [@Augustbuilds](https://x.com/Augustbuilds), made for [iBeWonder](https://innocrafted.com/products/ibewonder).

Maths and science explained as seamless 1:1 loops on true black. One idea per post, built step by step, in six fixed
colours. The studio behind it has made more than two hundred posts, from Fourier series to the double-slit experiment.

![Times tables on a circle](examples/times-tables/poster.webp)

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
cd skills/maths-in-motion/source
python3 make.py posts/p021_fibonacci_spiral.py --draft
```

## Contribute

To suggest a post, open an issue with the idea and its hook. For an example, include the branded JSON, a poster, a short
preview and the post's source file.

[MIT licence](LICENSE)
