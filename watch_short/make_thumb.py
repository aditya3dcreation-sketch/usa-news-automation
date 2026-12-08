"""Thumbnail (1080x1920): hero escapement frame + hook text + @RPMPixels watermark. Usage: python3 make_thumb.py out.png"""
import sys
from PIL import Image
import world
from ui import draw_text, text_width, panel, watermark
from engine import W

rgb, s, v = world.world_frame(1.0, 7)
img = rgb.copy()
panel(img, 8, 40, W - 8, 112, bw=3)
draw_text(img, (W - text_width("HOW MANY TIMES", 2)) // 2, 50, "HOW MANY TIMES", 2)
draw_text(img, (W - text_width("DOES IT *TICK?*", 3)) // 2, 72, "DOES IT *TICK?*", 3)
panel(img, 8, 380, W - 8, 440, bw=3)
draw_text(img, (W - text_width("*IN ONE DAY*", 3)) // 2, 398, "*IN ONE DAY*", 3)
watermark(img)
Image.fromarray(img).resize((1080, 1920), Image.NEAREST).save(sys.argv[1])
