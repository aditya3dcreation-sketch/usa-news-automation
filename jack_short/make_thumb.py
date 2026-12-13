"""Thumbnail (1080x1920): hydraulic jack wide frame + hook text + @RPMPixels watermark. Usage: python3 make_thumb.py out.png"""
import sys
from PIL import Image
import world
from ui import draw_text, text_width, panel, watermark
from engine import W

rgb, s, v = world.world_frame(18.0, 7)
img = rgb.copy()
panel(img, 8, 40, W - 8, 112, bw=3)
draw_text(img, (W - text_width("HOW DOES A SMALL PUSH", 2)) // 2, 50, "HOW DOES A SMALL PUSH", 2)
draw_text(img, (W - text_width("LIFT A *CAR?*", 3)) // 2, 72, "LIFT A *CAR?*", 3)
panel(img, 8, 380, W - 8, 440, bw=3)
draw_text(img, (W - text_width("*GUESS THE BOOST*", 2)) // 2, 402, "*GUESS THE BOOST*", 2)
watermark(img)
Image.fromarray(img).resize((1080, 1920), Image.NEAREST).save(sys.argv[1])
