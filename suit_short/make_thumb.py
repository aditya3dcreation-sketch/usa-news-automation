"""Thumbnail (1080x1920): suit layers frame + hook text + @RPMPixels watermark. Usage: python3 make_thumb.py out.png"""
import sys
from PIL import Image
import world
from ui import draw_text, text_width, panel, watermark
from engine import W

rgb, s, v = world.world_frame(10.0, 7)
img = rgb.copy()
panel(img, 8, 40, W - 8, 112, bw=3)
draw_text(img, (W - text_width("WHAT STOPS A FLYING", 2)) // 2, 50, "WHAT STOPS A FLYING", 2)
draw_text(img, (W - text_width("*FRAGMENT?*", 3)) // 2, 72, "*FRAGMENT?*", 3)
panel(img, 8, 380, W - 8, 440, bw=3)
draw_text(img, (W - text_width("*BOMB SUIT* INSIDE", 2)) // 2, 402, "*BOMB SUIT* INSIDE", 2)
watermark(img)
Image.fromarray(img).resize((1080, 1920), Image.NEAREST).save(sys.argv[1])
