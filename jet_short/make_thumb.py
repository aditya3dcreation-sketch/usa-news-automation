"""Thumbnail (1080x1920): hero combustor frame + big hook text + @RPMPixels watermark. Usage: python3 make_thumb.py out.png"""
import sys
import numpy as np
from PIL import Image
import world, scene, ui_jet
from ui import draw_text, text_width, panel, watermark, YELLOW, WHITE
from engine import W

rgb, s, v = world.world_frame(1.0, 7)
img = rgb.copy()
for i, (txt, sc, col) in enumerate((("WHY IT", 5, WHITE), ("DOESN'T", 5, WHITE), ("*MELT?*", 7, YELLOW))):
    pass
panel(img, 8, 40, W - 8, 112, bw=3)
draw_text(img, (W - text_width("FIRE IS HOTTER THAN", 2)) // 2, 50, "FIRE IS HOTTER THAN", 2)
draw_text(img, (W - text_width("THE *METAL*", 3)) // 2, 72, "THE *METAL*", 3)
panel(img, 8, 380, W - 8, 440, bw=3)
draw_text(img, (W - text_width("*WHY NO MELT?*", 3)) // 2, 398, "*WHY NO MELT?*", 3)
watermark(img)
Image.fromarray(img).resize((1080, 1920), Image.NEAREST).save(sys.argv[1])
