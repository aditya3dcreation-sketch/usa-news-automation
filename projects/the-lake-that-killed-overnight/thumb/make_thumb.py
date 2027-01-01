"""Thumbnail: Lake Nyos in dark rust tones, white ground fog creeping in, Cameroon in red on a small map, black label boxes."""
import json, math, numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance, ImageFont
W, H = 1280, 720
F = '/home/user/usa-news-automation/projects/the-lake-that-killed-overnight/'
# 1. the lake photo, cropped to 16:9, darkened and pushed toward rust
ph = Image.open(F + 'film/media/nyos_0.jpg').convert('RGB')
w, h = ph.size; ch = int(w * 9 / 16); top = max(0, (h - ch) // 2 + 30)
ph = ph.crop((0, top, w, top + ch)).resize((W, H), Image.LANCZOS)
a = np.asarray(ph).astype(float) / 255
lum = a.mean(2, keepdims=True)
rust = np.array([.62, .30, .16])
a = lum * rust * 1.9 * .7 + a * .3
a = np.clip((a - .5) * 1.35 + .45, 0, 1)
img = Image.fromarray((a * 255).astype(np.uint8))
# darker sky at the top, vignette
g = np.linspace(1, 0, H)[:, None] ** 2
dark = Image.fromarray((g * 200).astype(np.uint8)).resize((W, H))
img = Image.composite(Image.new('RGB', (W, H), (12, 8, 6)), img, dark)
vg = Image.new('L', (W, H), 0); vd = ImageDraw.Draw(vg); vd.ellipse((-260, -200, W + 260, H + 260), fill=255)
img = Image.composite(img, Image.new('RGB', (W, H), (0, 0, 0)), vg.filter(ImageFilter.GaussianBlur(120)))
# 2. white ground fog rolling in from the bottom
rng = np.random.default_rng(7)
n = rng.normal(0, 1, (H // 16, W // 16)); n = Image.fromarray(((n * 40) + 128).clip(0, 255).astype(np.uint8)).resize((W, H), Image.BICUBIC).filter(ImageFilter.GaussianBlur(18))
yy = np.linspace(0, 1, H)[:, None]
fogmask = np.clip((yy - .55) / .35, 0, 1) * (np.asarray(n) / 255 * 1.4)
fog = Image.fromarray((np.clip(fogmask, 0, .85) * 255).astype(np.uint8))
img = Image.composite(Image.new('RGB', (W, H), (232, 236, 238)), img, fog)
# 3. small map: Cameroon in red, inset bottom-right
MW, MH = 300, 300; LON0, LON1, LAT0, LAT1 = 2, 20, -1, 14
kx = math.cos(math.radians(6)); sx = MW / ((LON1 - LON0) * kx)
def P(lon, lat): return ((lon - LON0) * kx * sx, MH / 2 - (lat - 6.5) * sx)
m = Image.new('RGB', (MW, MH), (20, 40, 56)); md = ImageDraw.Draw(m)
def polys(gj, keep):
    for f in gj['features']:
        if not keep(f): continue
        geo = f['geometry']; ps = geo['coordinates'] if geo['type'] == 'MultiPolygon' else [geo['coordinates']]
        for p in ps: yield p
land = json.load(open('/home/user/usa-news-automation/.claude/skills/complete-history-studio/assets/geo/land.geojson'))
for p in polys(land, lambda f: True): md.polygon([P(*c) for c in p[0]], fill=(84, 92, 70))
bord = json.load(open('/root/.hds/borders/world_2010.geojson'))
for p in polys(bord, lambda f: f['properties'].get('NAME') == 'Cameroon'): md.polygon([P(*c) for c in p[0]], fill=(200, 24, 18), outline=(110, 6, 4))
x, y = P(10.30, 6.44); md.ellipse((x - 9, y - 9, x + 9, y + 9), fill=(255, 255, 255), outline=(0, 0, 0), width=3)
m = m.resize((MW, MH))
mx, my = W - MW - 34, 34
d = ImageDraw.Draw(img)
d.rectangle((mx - 5, my - 5, mx + MW + 5, my + MH + 5), fill=(255, 255, 255))
img.paste(m, (mx, my))
F1 = ImageFont.truetype('/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf', 112)
F2 = ImageFont.truetype('/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf', 64)
F3 = ImageFont.truetype('/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf', 34)
def box(x, y, text, font, padx, pady, fill=(8, 8, 8)):
    l, t, r, b = d.textbbox((0, 0), text, font=font)
    d.rectangle((x, y, x + (r - l) + 2 * padx, y + (b - t) + 2 * pady), fill=fill, outline=(255, 255, 255), width=3)
    d.text((x + padx - l, y + pady - t), text, font=font, fill=(255, 255, 255))
    return y + (b - t) + 2 * pady
y = box(34, 34, '1,746 GONE', F1, 22, 16)
y = box(34, y + 12, 'OVERNIGHT', F2, 16, 10, fill=(170, 14, 10))
box(mx, my + MH + 16, 'LAKE NYOS, 1986', F3, 10, 7)
img.save(F + 'film/thumbnail.jpg', quality=93)
print('saved')
