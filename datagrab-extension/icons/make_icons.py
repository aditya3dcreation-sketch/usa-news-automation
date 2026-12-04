"""Generates the extension icons (run: python3 icons/make_icons.py)."""
from pathlib import Path
from PIL import Image, ImageDraw

OUT = Path(__file__).parent
BG = (109, 40, 217)
FG = (255, 255, 255)
for size in (16, 32, 48, 128):
    s = size * 4  # draw large, downscale for smooth edges
    img = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([0, 0, s - 1, s - 1], radius=s // 5, fill=BG)
    m = s // 5
    gap = s // 14
    rows, cols = 3, 2
    cw = (s - 2 * m - gap * (cols - 1)) / cols
    rh = (s - 2 * m - gap * (rows - 1)) / rows
    for r in range(rows):
        for c in range(cols):
            x0 = m + c * (cw + gap)
            y0 = m + r * (rh + gap)
            fill = FG if r > 0 else (196, 181, 253)
            d.rounded_rectangle([x0, y0, x0 + cw, y0 + rh], radius=max(1, s // 40), fill=fill)
    img.resize((size, size), Image.LANCZOS).save(OUT / f"icon-{size}.png")
print("icons written")
