"""Thumbnail (1080x1920): bicycle gears frame + hook text + @RPMPixels watermark. Usage: python3 make_thumb.py out.png"""
import sys
from PIL import Image
import world
from ui import draw_text, text_width, panel, watermark
from engine import W

rgb, s, v = world.world_frame(8.4, 7)
img = rgb.copy()
panel(img, 8, 40, W - 8, 112, bw=3)
draw_text(img, (W - text_width("HOW FAR DOES ONE", 2)) // 2, 50, "HOW DOES A WASHER", 2)
draw_text(img, (W - text_width("*PEDAL TURN* GO?", 3)) // 2, 72, "*SPIN-DRY?*", 3)
panel(img, 8, 380, W - 8, 440, bw=3)
draw_text(img, (W - text_width("*GUESS THE DISTANCE*", 2)) // 2, 402, "*GUESS THE DISTANCE*", 2)
watermark(img)
Image.fromarray(img).resize((1080, 1920), Image.NEAREST).save(sys.argv[1])
