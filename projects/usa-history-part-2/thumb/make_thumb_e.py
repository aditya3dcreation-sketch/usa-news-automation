"""Thumbnail E in the Part 1 house style: painting full frame, white serif text in black boxes, red PART box,
small inset map bottom-right. Painting: John Gast, American Progress (1872). Map north-up, east-right."""
import json, math, numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
W, H = 1280, 720
F = '/home/user/usa-news-automation/projects/usa-history-part-2/'
GEO = '/home/user/usa-news-automation/.claude/skills/complete-history-studio/assets/geo/'
ph = Image.open(F + 'film/media/g_progress.jpg').convert('RGB')
cw = 985; ch = int(cw * 9 / 16); left, top = 0, 40
ph = ph.crop((left, top, left + cw, top + ch)).resize((W, H), Image.LANCZOS)
a = np.asarray(ph).astype(float) / 255
a = np.clip((a - .5) * 1.25 + .5, 0, 1); a = a * np.array([1.08, 1.0, .88])
img = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))
vg = Image.new('L', (W, H), 0); ImageDraw.Draw(vg).ellipse((-300, -220, W + 300, H + 260), fill=255)
img = Image.composite(img, Image.new('RGB', (W, H), (0, 0, 0)), vg.filter(ImageFilter.GaussianBlur(110)))
g = np.clip(1 - np.linspace(0, 1, W)[None, :] / .55, 0, 1) ** 1.5
img = Image.composite(Image.new('RGB', (W, H), (6, 6, 10)), img, Image.fromarray((np.repeat(g, H, 0) * 170).astype(np.uint8)))
# inset map: USA 1783 (red) and everything added by 1861 (gold)
MW, MH = 330, 200; LON0, LON1, LAT0, LAT1 = -126, -65, 23, 50
kx = math.cos(math.radians(38)); sx = MW / ((LON1 - LON0) * kx)
def P(lon, lat): return ((lon - LON0) * kx * sx, (LAT1 - lat) * sx)
m = Image.new('RGB', (MW, MH), (24, 44, 62)); md = ImageDraw.Draw(m)
def polys(geo):
    for p in (geo['coordinates'] if geo['type'] == 'MultiPolygon' else [geo['coordinates']]): yield p
land = json.load(open(GEO + 'land.geojson'))
for f in land['features']:
    if f['geometry']:
        for p in polys(f['geometry']): md.polygon([P(*c) for c in p[0]], fill=(150, 136, 104))
CB = {f['properties']['NAME']: f['geometry'] for f in json.load(open(GEO + 'custom_borders.geojson'))['features']}
for p in polys(CB['@US1861']): md.polygon([P(*c) for c in p[0]], fill=(226, 168, 40), outline=(120, 80, 10))
for p in polys(CB['@US1783']): md.polygon([P(*c) for c in p[0]], fill=(196, 26, 20), outline=(110, 6, 4))
mx, my = W - MW - 30, H - MH - 30
d = ImageDraw.Draw(img)
d.rectangle((mx - 5, my - 5, mx + MW + 5, my + MH + 5), fill=(255, 255, 255)); img.paste(m, (mx, my))
B = '/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf'
F1, F2, F3 = ImageFont.truetype(B, 92), ImageFont.truetype(B, 84), ImageFont.truetype(B, 30)
def box(x, y, text, font, padx, pady, fill=(8, 8, 8)):
    l, t, r, b = d.textbbox((0, 0), text, font=font)
    d.rectangle((x, y, x + (r - l) + 2 * padx, y + (b - t) + 2 * pady), fill=fill, outline=(255, 255, 255), width=3)
    d.text((x + padx - l, y + pady - t), text, font=font, fill=(255, 255, 255))
    return y + (b - t) + 2 * pady
y = box(34, 40, 'HALF A', F1, 20, 14)
y = box(34, y + 10, 'CONTINENT?', F1, 20, 14)
box(34, y + 14, 'PART 2', F2, 18, 10, fill=(176, 18, 14))
box(mx, my - 52, '1783 – 1861', F3, 10, 6)
img.save(F + 'film/thumbnail_e.jpg', quality=93); print('saved')
