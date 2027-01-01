"""Thumbnail: dark North America map, USA in blue, Canada glowing red with a big '?', text 'WHY NOT?'."""
import json, math, numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
W, H, S = 1280, 720, 2
F = '/home/user/usa-news-automation/projects/why-isnt-canada-part-of-the-usa/'
LON0, LON1, LAT0, LAT1 = -150, -40, 18, 78
LAT_C = 50
def P(lon, lat):
    # simple equal-ish projection with cos-lat squeeze around 50N, shifted right to leave room for text
    x = (lon - LON0) / (LON1 - LON0)
    y = (math.log(math.tan(math.pi / 4 + math.radians(max(-80, min(lat, 80))) / 2)) - math.log(math.tan(math.pi / 4 + math.radians(LAT0) / 2)))
    ymax = math.log(math.tan(math.pi / 4 + math.radians(LAT1) / 2)) - math.log(math.tan(math.pi / 4 + math.radians(LAT0) / 2))
    return (60 + x * 1180) * S, (H - 10 - y / ymax * 820) * S
def polys(gj, keep):
    for f in gj['features']:
        if not keep(f) or not f['geometry']: continue
        geo = f['geometry']; ps = geo['coordinates'] if geo['type'] == 'MultiPolygon' else [geo['coordinates']]
        for p in ps: yield p
g = json.load(open('/root/.hds/borders/world_2010.geojson'))
nm = lambda f: f['properties'].get('NAME')
def layer(keep, fill):
    im = Image.new('L', (W * S, H * S), 0); d = ImageDraw.Draw(im)
    for p in polys(g, keep): d.polygon([P(*c) for c in p[0]], fill=fill)
    return im.resize((W, H), Image.LANCZOS)
land = layer(lambda f: True, 255)
usa = layer(lambda f: nm(f) == 'United States', 255)
can = layer(lambda f: nm(f) == 'Canada', 255)
# ocean gradient
yy = np.linspace(0, 1, H)[:, None]; xx = np.linspace(0, 1, W)[None, :]
ocean = np.stack([10 + 14 * yy + 0 * xx, 18 + 22 * yy + 0 * xx, 30 + 30 * yy + 0 * xx], -1)
img = Image.fromarray(ocean.astype(np.uint8))
img.paste(Image.new('RGB', (W, H), (52, 56, 62)), (0, 0), land)
img.paste(Image.new('RGB', (W, H), (34, 78, 150)), (0, 0), usa)
# red glow around Canada
glow = can.filter(ImageFilter.GaussianBlur(28)).point(lambda v: min(255, int(v * 1.6)))
img = Image.composite(Image.new('RGB', (W, H), (255, 40, 20)), img, glow.point(lambda v: int(v * .75)))
img.paste(Image.new('RGB', (W, H), (214, 28, 18)), (0, 0), can)
# light inner shading on Canada
d = ImageDraw.Draw(img)
for p in polys(g, lambda f: nm(f) in ('Canada', 'United States')):
    d.line([(x / S, y / S) for x, y in (P(*c) for c in p[0])], fill=(255, 235, 220), width=2)
# vignette
vg = Image.new('L', (W, H), 0); ImageDraw.Draw(vg).ellipse((-260, -200, W + 260, H + 220), fill=255)
img = Image.composite(img, Image.new('RGB', (W, H), (0, 0, 0)), vg.filter(ImageFilter.GaussianBlur(120)))
d = ImageDraw.Draw(img)
B = '/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf'
def stroke_text(xy, text, font, fill, sw=8, anchor='la'):
    d.text(xy, text, font=font, fill=fill, stroke_width=sw, stroke_fill=(0, 0, 0), anchor=anchor)
# big question mark on Canada
cx, cy = P(-100, 60); cx /= S; cy /= S
stroke_text((cx, cy), '?', ImageFont.truetype(B, 330), (255, 255, 255), 12, 'mm')
# labels
stroke_text((P(-99, 39)[0] / S, P(-99, 39)[1] / S), 'USA', ImageFont.truetype(B, 64), (235, 240, 255), 6, 'mm')
# headline
stroke_text((36, 455), 'WHY', ImageFont.truetype(B, 120), (255, 255, 255), 10)
stroke_text((36, 572), 'NOT?', ImageFont.truetype(B, 120), (255, 214, 0), 10)
img.save(F + 'film/thumbnail.jpg', quality=93); print('saved')
