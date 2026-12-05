import json, numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance, ImageFont
W, H = 1280, 720
X0, X1, Y0, Y1 = -7.051, 42.388, 29.142, 47.976          # fitted equirectangular bounds of med.png
src = Image.open('med.png').convert('RGB'); sw, sh = src.size
# 16:9 crop: lon -4.0 .. 40.0 at full height -> scale to 1280 wide
cx0 = int((-3.2 - X0) / (X1 - X0) * sw); cw = int(sh * 16 / 9); cx0 = min(cx0, sw - cw)
base = src.crop((cx0, 0, cx0 + cw, sh)).resize((W, H), Image.LANCZOS)
base = ImageEnhance.Color(base).enhance(1.55); base = ImageEnhance.Contrast(base).enhance(1.12)
lon0 = X0 + cx0 / sw * (X1 - X0); lon1 = X0 + (cx0 + cw) / sw * (X1 - X0)
def P(lon, lat): return ((lon - lon0) / (lon1 - lon0) * W, (Y1 - lat) / (Y1 - Y0) * H)
gj = json.load(open('/root/.hds/borders/world_600.geojson'))
mask = Image.new('L', (W, H), 0); d = ImageDraw.Draw(mask)
for f in gj['features']:
    if (f['properties'].get('NAME') or '') != 'Eastern Roman Empire': continue
    g = f['geometry']; polys = g['coordinates'] if g['type'] == 'MultiPolygon' else [g['coordinates']]
    for poly in polys:
        d.polygon([P(*c) for c in poly[0]], fill=255)
        for hole in poly[1:]: d.polygon([P(*c) for c in hole], fill=0)
# only colour land: water in the relief map is blue
a = np.asarray(base).astype(int); land = ~((a[..., 2] > a[..., 0] + 30) & (a[..., 2] > a[..., 1] + 5))
m = np.asarray(mask) * land
m = Image.fromarray(m.astype(np.uint8)).filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(.8))
red = Image.new('RGB', (W, H), (214, 26, 22))
shade = ImageEnhance.Brightness(base.convert('L').convert('RGB')).enhance(1.0)
redtex = Image.blend(red, Image.composite(red, shade, Image.new('L', (W, H), 200)), .25)   # keep a hint of relief
out = Image.composite(redtex, base, m.point(lambda v: int(v * .93)))
edge = m.filter(ImageFilter.FIND_EDGES).point(lambda v: 255 if v > 40 else 0).filter(ImageFilter.GaussianBlur(.6))
out = Image.composite(Image.new('RGB', (W, H), (120, 8, 6)), out, edge)
# vignette on the right so the portrait pops
vg = Image.new('L', (W, H), 0); vd = ImageDraw.Draw(vg)
for i in range(120): vd.rectangle((W - 520 + i * 4, 0, W, H), fill=int(i * 1.1))
out = Image.composite(Image.new('RGB', (W, H), (10, 10, 12)), out, vg.filter(ImageFilter.GaussianBlur(40)))
# portrait
head = Image.open('const_cut.png'); hw, hh = head.size
head = head.crop((0, 0, hw, int(hh * .87)))
sc = 690 / head.size[1]; head = head.resize((int(head.size[0] * sc), 690), Image.LANCZOS)
hx, hy = W - head.size[0] + 75, H - head.size[1] + 95
sh_ = Image.new('L', (W, H), 0); sh_.paste(head.getchannel('A'), (hx - 14, hy + 6))
out = Image.composite(Image.new('RGB', (W, H), (0, 0, 0)), out, sh_.filter(ImageFilter.GaussianBlur(18)).point(lambda v: int(v * .8)))
glow = Image.new('L', (W, H), 0); glow.paste(head.getchannel('A'), (hx, hy))
out = Image.composite(Image.new('RGB', (W, H), (255, 236, 200)), out, glow.filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(6)).point(lambda v: int(v * .55)))
head = ImageEnhance.Contrast(head).enhance(1.15)
out.paste(head, (hx, hy), head)
# labels: black boxes, white text
d = ImageDraw.Draw(out)
F1 = ImageFont.truetype('/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf', 74)
F2 = ImageFont.truetype('/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf', 34)
def box(x, y, text, font, padx, pady):
    l, t, r, b = d.textbbox((0, 0), text, font=font)
    d.rectangle((x, y, x + (r - l) + 2 * padx, y + (b - t) + 2 * pady), fill=(8, 8, 8), outline=(255, 255, 255), width=3)
    d.text((x + padx - l, y + pady - t), text, font=font, fill=(255, 255, 255))
    return y + (b - t) + 2 * pady
y = box(28, 26, 'BYZANTINE EMPIRE', F1, 18, 12)
box(28, y + 8, '330 - 1453', F2, 12, 8)
out.save('/home/user/usa-news-automation/projects/the-entire-history-of-the-byzantine-empire/film/thumbnail_v2.jpg', quality=93)
