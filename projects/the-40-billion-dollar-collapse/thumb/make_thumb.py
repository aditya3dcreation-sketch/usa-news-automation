"""Ziro-style thumbnail: South Korea in red on a dark map, a cracked moon (Luna) on the right, black label boxes."""
import json, math, numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance, ImageFont
W, H = 1280, 720
F = '/home/user/usa-news-automation/projects/the-40-billion-dollar-collapse/'
LON0, LON1, LAT0, LAT1 = 117.0, 147.0, 27.0, 46.0           # view
kx = math.cos(math.radians(37))
sx = W / ((LON1 - LON0) * kx); LATC = 37.5
def P(lon, lat): return ((lon - LON0) * kx * sx, H / 2 - (lat - LATC) * sx + 40)
img = Image.new('RGB', (W, H), (24, 52, 74))
# soft sea gradient
g = np.linspace(0, 1, H)[:, None, None]
sea = (np.array([30, 70, 98]) * (1 - g) + np.array([12, 30, 46]) * g) * np.ones((H, W, 3))
img = Image.fromarray(sea.astype(np.uint8))
def polys(gj, keep):
    for f in gj['features']:
        if not keep(f): continue
        geo = f['geometry']; ps = geo['coordinates'] if geo['type'] == 'MultiPolygon' else [geo['coordinates']]
        for p in ps: yield p
land = json.load(open('/home/user/usa-news-automation/.claude/skills/complete-history-studio/assets/geo/land.geojson'))
lm = Image.new('L', (W, H), 0); d = ImageDraw.Draw(lm)
for p in polys(land, lambda f: True):
    d.polygon([P(*c) for c in p[0]], fill=255)
bord = json.load(open('/root/.hds/borders/world_2010.geojson'))
fm = Image.new('L', (W, H), 0); d = ImageDraw.Draw(fm)
for p in polys(bord, lambda f: f['properties'].get('NAME') == 'Korea, Republic of'):
    d.polygon([P(*c) for c in p[0]], fill=255)
fm = Image.fromarray((np.asarray(fm) * (np.asarray(lm) > 0)).astype(np.uint8))
# land: muted relief-ish texture
rng = np.random.default_rng(3)
noise = Image.fromarray((rng.normal(0, 1, (H // 4, W // 4)) * 40 + 128).clip(0, 255).astype(np.uint8)).resize((W, H), Image.BICUBIC).filter(ImageFilter.GaussianBlur(3))
landc = Image.merge('RGB', [noise.point(lambda v: int(70 + v * .25)), noise.point(lambda v: int(82 + v * .25)), noise.point(lambda v: int(60 + v * .2))])
img = Image.composite(landc, img, lm.filter(ImageFilter.GaussianBlur(.7)))
red = Image.merge('RGB', [noise.point(lambda v: int(190 + v * .12)), noise.point(lambda v: int(18 + v * .05)), noise.point(lambda v: int(16 + v * .05))])
img = Image.composite(red, img, fm.filter(ImageFilter.GaussianBlur(.7)))
edge = fm.filter(ImageFilter.FIND_EDGES).point(lambda v: 255 if v > 40 else 0).filter(ImageFilter.GaussianBlur(.8))
img = Image.composite(Image.new('RGB', (W, H), (110, 6, 4)), img, edge)
coast = lm.filter(ImageFilter.FIND_EDGES).point(lambda v: 160 if v > 40 else 0).filter(ImageFilter.GaussianBlur(.6))
img = Image.composite(Image.new('RGB', (W, H), (15, 20, 18)), img, coast)
# vignette right
vg = Image.new('L', (W, H), 0); vd = ImageDraw.Draw(vg)
for i in range(120): vd.rectangle((W - 560 + i * 4, 0, W, H), fill=int(i * 1.2))
img = Image.composite(Image.new('RGB', (W, H), (8, 8, 10)), img, vg.filter(ImageFilter.GaussianBlur(40)))
# moon cutout from a black-background photo, cracked
ph = Image.open(F + 'film/media/moon_0.jpg').convert('RGB')
a = np.asarray(ph).astype(int); obj = a.max(axis=2) > 30
from scipy import ndimage
obj = ndimage.binary_fill_holes(obj); lab, n = ndimage.label(obj); sizes = ndimage.sum(obj, lab, range(1, n + 1))
obj = lab == (1 + int(np.argmax(sizes)))
ys, xs = np.where(obj); ph = ph.crop((xs.min(), ys.min(), xs.max(), ys.max()))
alpha = Image.fromarray((obj[ys.min():ys.max(), xs.min():xs.max()] * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.5))
ph = ImageEnhance.Contrast(ImageEnhance.Brightness(ph).enhance(1.1)).enhance(1.25)
S = 540; ph = ph.resize((S, S), Image.LANCZOS); alpha = alpha.resize((S, S), Image.LANCZOS)
# a crack: dark jagged line with a red glow, the right part slightly shifted down
cr = Image.new('L', (S, S), 0); cd = ImageDraw.Draw(cr)
crack = [(297, 0), (270, 81), (310, 153), (256, 234), (297, 306), (243, 387), (279, 468), (252, S)]
cd.line(crack, fill=255, width=10, joint='curve')
right = Image.new('L', (S, S), 0); rd = ImageDraw.Draw(right); rd.polygon(crack + [(S, S), (S, 0)], fill=255)
left_a = Image.fromarray((np.asarray(alpha) * (1 - np.asarray(right) / 255)).astype(np.uint8))
right_a = Image.fromarray((np.asarray(alpha) * (np.asarray(right) / 255)).astype(np.uint8))
hx, hy = W - S - 50, 80
glow = Image.new('L', (W, H), 0); glow.paste(alpha, (hx, hy))
img = Image.composite(Image.new('RGB', (W, H), (255, 240, 215)), img, glow.filter(ImageFilter.MaxFilter(15)).filter(ImageFilter.GaussianBlur(22)).point(lambda v: int(v * .55)))
redg = Image.new('L', (W, H), 0); redg.paste(cr, (hx + 9, hy + 15))
lp = ph.copy(); lp.putalpha(left_a); img.paste(lp, (hx, hy), lp)
img = Image.composite(Image.new('RGB', (W, H), (230, 30, 20)), img, redg.filter(ImageFilter.GaussianBlur(9)).point(lambda v: int(v * .9)))
rp = ph.copy(); rp.putalpha(right_a); img.paste(rp, (hx + 18, hy + 30), rp)
# crack across the phone screen area + falling arrow
d = ImageDraw.Draw(img)
F1 = ImageFont.truetype('/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf', 80)
F2 = ImageFont.truetype('/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf', 40)
def box(x, y, text, font, padx, pady, fill=(8, 8, 8)):
    l, t, r, b = d.textbbox((0, 0), text, font=font)
    d.rectangle((x, y, x + (r - l) + 2 * padx, y + (b - t) + 2 * pady), fill=fill, outline=(255, 255, 255), width=3)
    d.text((x + padx - l, y + pady - t), text, font=font, fill=(255, 255, 255))
    return y + (b - t) + 2 * pady
F0 = ImageFont.truetype('/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf', 96)
F3 = ImageFont.truetype('/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf', 26)
# crash line: a price chart falling hard across the map, May 7th to May 13th
pts = [(40, 330), (110, 318), (165, 345), (215, 330), (265, 395), (300, 380), (350, 480), (385, 465), (440, 590), (520, 650)]
d.line(pts, fill=(255, 255, 255), width=20, joint='curve'); d.line(pts, fill=(214, 26, 22), width=12, joint='curve')
x1, y1 = pts[-1]; ang = math.atan2(y1 - pts[-2][1], x1 - pts[-2][0])
tip = [(x1 + 40 * math.cos(ang), y1 + 40 * math.sin(ang)), (x1 + 34 * math.cos(ang + 2.3), y1 + 34 * math.sin(ang + 2.3)), (x1 + 34 * math.cos(ang - 2.3), y1 + 34 * math.sin(ang - 2.3))]
d.polygon(tip, fill=(214, 26, 22), outline=(255, 255, 255), width=4)
def tag(x, y, text):
    l, t, r, b = d.textbbox((0, 0), text, font=F3)
    d.rectangle((x, y, x + r - l + 16, y + b - t + 12), fill=(8, 8, 8)); d.text((x + 8 - l, y + 6 - t), text, font=F3, fill=(255, 255, 255))
tag(40, 360, 'DAY 1'); tag(470, 560, 'DAY 7')
# text: the number, the time, the man
y = box(30, 26, '$40 BILLION', F0, 20, 14)
y = box(30, y + 10, 'IN 7 DAYS', F1, 16, 10, fill=(170, 14, 10))
F4 = ImageFont.truetype('/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf', 44)
box(W - 300, H - 96, 'ONE MAN', F4, 16, 10)
img.save(F + 'film/thumbnail.jpg', quality=93)
print('saved')
