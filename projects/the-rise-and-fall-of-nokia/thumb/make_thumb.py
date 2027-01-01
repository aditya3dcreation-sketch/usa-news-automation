"""Ziro-style thumbnail: Finland in red on a dark map, the Nokia 3310 on the right, black label boxes."""
import json, math, numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance, ImageFont
W, H = 1280, 720
F = '/home/user/usa-news-automation/projects/the-rise-and-fall-of-nokia/'
LON0, LON1, LAT0, LAT1 = 4.0, 44.0, 52.5, 71.5           # view
kx = math.cos(math.radians(62))
sx = W / ((LON1 - LON0) * kx); LATC = 62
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
for p in polys(bord, lambda f: f['properties'].get('NAME') == 'Finland'):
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
# phone cutout from a white-background photo
ph = Image.open(F + 'film/media/nokia3310_1.jpg').convert('RGB')
a = np.asarray(ph).astype(int); bg = (a.min(axis=2) > 232)
from scipy import ndimage
obj = ndimage.binary_fill_holes(~bg); lab, n = ndimage.label(obj); sizes = ndimage.sum(obj, lab, range(1, n + 1))
obj = lab == (1 + int(np.argmax(sizes))); obj = ndimage.binary_erosion(obj, iterations=3)
ys, xs = np.where(obj); ph = ph.crop((xs.min(), ys.min(), xs.max(), ys.max()))
alpha = Image.fromarray((obj[ys.min():ys.max(), xs.min():xs.max()] * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2))
ph.putalpha(alpha)
ph = ph.rotate(-9, resample=Image.BICUBIC, expand=True)
sc = 760 / ph.size[1]; ph = ph.resize((int(ph.size[0] * sc), 760), Image.LANCZOS)
ph = ImageEnhance.Contrast(ph).enhance(1.12)
hx, hy = W - ph.size[0] - 40, H - ph.size[1] + 120
sh = Image.new('L', (W, H), 0); sh.paste(ph.getchannel('A'), (hx - 18, hy + 10))
img = Image.composite(Image.new('RGB', (W, H), (0, 0, 0)), img, sh.filter(ImageFilter.GaussianBlur(20)).point(lambda v: int(v * .85)))
glow = Image.new('L', (W, H), 0); glow.paste(ph.getchannel('A'), (hx, hy))
img = Image.composite(Image.new('RGB', (W, H), (255, 236, 200)), img, glow.filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(7)).point(lambda v: int(v * .5)))
img.paste(ph, (hx, hy), ph)
# crack across the phone screen area + falling arrow
d = ImageDraw.Draw(img)
F1 = ImageFont.truetype('/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf', 80)
F2 = ImageFont.truetype('/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf', 40)
def box(x, y, text, font, padx, pady, fill=(8, 8, 8)):
    l, t, r, b = d.textbbox((0, 0), text, font=font)
    d.rectangle((x, y, x + (r - l) + 2 * padx, y + (b - t) + 2 * pady), fill=fill, outline=(255, 255, 255), width=3)
    d.text((x + padx - l, y + pady - t), text, font=font, fill=(255, 255, 255))
    return y + (b - t) + 2 * pady
y = box(30, 28, 'NOKIA', F1, 20, 14)
y = box(30, y + 10, '1865 - 2013', F2, 12, 8)
box(30, H - 120, 'WHAT HAPPENED?', F2, 14, 10, fill=(170, 14, 10))
# red arrow falling across Finland
pts = [(330, 250), (420, 330), (470, 300), (600, 520)]
d.line(pts, fill=(255, 255, 255), width=22, joint='curve'); d.line(pts, fill=(214, 26, 22), width=14, joint='curve')
x1, y1 = pts[-1]; ang = math.atan2(y1 - pts[-2][1], x1 - pts[-2][0])
tip = [(x1 + 34 * math.cos(ang), y1 + 34 * math.sin(ang)), (x1 + 30 * math.cos(ang + 2.3), y1 + 30 * math.sin(ang + 2.3)), (x1 + 30 * math.cos(ang - 2.3), y1 + 30 * math.sin(ang - 2.3))]
d.polygon(tip, fill=(214, 26, 22), outline=(255, 255, 255), width=4)
img.save(F + 'film/thumbnail.jpg', quality=93)
print('saved')
