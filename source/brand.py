"""ibeWonder brand system — FIXED. Every post uses these; never override per post.

Poppins (SIL Open Font Licence) is loaded from assets/fonts/ if you put the .ttf files there;
otherwise install it system-wide from fonts.google.com/specimen/Poppins. Change HANDLE to your own name."""
import glob
import os

import manimpango
from manim import config

HERE = os.path.dirname(os.path.abspath(__file__))
for _f in glob.glob(os.path.join(HERE, "assets", "fonts", "*.ttf")):
    manimpango.register_font(_f)

# Canvas: 1:1, 1080x1080, true OLED black
config.pixel_width = 1080
config.pixel_height = 1080
config.frame_height = 8.0
config.frame_width = 8.0
config.background_color = "#000000"

# Colour — MAX 6, fixed forever
BLACK = "#000000"    # background, always
GREEN = "#53E225"    # brand (iBe logo) — the hero line / result
WHITE = "#F4F4F5"    # text, guides (use opacity for dim)
CYAN = "#22D3EE"
AMBER = "#FFB020"
PINK = "#FF4D8D"
PALETTE = [BLACK, GREEN, WHITE, CYAN, AMBER, PINK]
BG, INK = BLACK, WHITE

# Type
FONT = "Poppins"
HANDLE = "ibewonder"

# Layout (frame 8 x 8, centre 0,0)
HEADER_Y = 3.5
