"""Three thumbnails for YouTube Test & Compare (all promise the same thing as the title: 13 broke states -> a continent).

A  film/thumbnail.jpg    dark US map: the 13 states of 1783 in red, everything gained by 1861 glowing gold, 'HALF A CONTINENT?'
B  film/thumbnail_b.jpg  the Louisiana Purchase glowing gold with a price tag, '3¢ AN ACRE'
C  film/thumbnail_c.jpg  John Gast, American Progress (1872), warm grade, '13 BROKE STATES'
Maps are north-up, east-right (Mercator), shapes from assets/geo/custom_borders.geojson.
"""
import json, math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageEnhance

W, H, S = 1280, 720, 2
P2 = '/home/user/usa-news-automation/projects/usa-history-part-2/'
GEO = '/home/user/usa-news-automation/.claude/skills/complete-history-studio/assets/geo/custom_borders.geojson'
B = '/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf'
LON0, LON1, LAT0, LAT1 = -127, -63, 21, 52
X0, XW = 330, 920          # map sits on the right; text on the left
merc = lambda lat: math.log(math.tan(math.pi / 4 + math.radians(max(-85, min(85, lat))) / 2))
def P(lon, lat):
    x = (lon - LON0) / (LON1 - LON0)
    y = (merc(lat) - merc(LAT0)) / (merc(LAT1) - merc(LAT0))
    return (X0 + x * XW) * S, (H - 20 - y * 600) * S
CB = {f['properties']['NAME']: f['geometry'] for f in json.load(open(GEO))['features']}
land_gj = json.load(open('/root/.hds/borders/world_2010.geojson'))
def rings(geom):
    ps = geom['coordinates'] if geom['type'] == 'MultiPolygon' else [geom['coordinates']]
    return [p[0] for p in ps]
def mask(geoms):
    im = Image.new('L', (W * S, H * S), 0); d = ImageDraw.Draw(im)
    for g in geoms:
        for r in rings(g): d.polygon([P(*c) for c in r], fill=255)
    return im.resize((W, H), Image.LANCZOS)
def outline(img, geoms, col, w=2):
    d = ImageDraw.Draw(img)
    for g in geoms:
        for r in rings(g): d.line([(x / S, y / S) for x, y in (P(*c) for c in r)], fill=col, width=w)
def base():
    yy = np.linspace(0, 1, H)[:, None] + 0 * np.linspace(0, 1, W)[None, :]
    img = Image.fromarray(np.stack([8 + 12 * yy, 14 + 20 * yy, 26 + 28 * yy], -1).astype(np.uint8))
    land = mask([f['geometry'] for f in land_gj['features'] if f['geometry']])
    img.paste(Image.new('RGB', (W, H), (48, 52, 58)), (0, 0), land)
    return img
def glow(img, m, col, k=.8, r=26):
    g = m.filter(ImageFilter.GaussianBlur(r)).point(lambda v: int(min(255, v * 1.6) * k))
    return Image.composite(Image.new('RGB', (W, H), col), img, g)
def vignette(img):
    vg = Image.new('L', (W, H), 0); ImageDraw.Draw(vg).ellipse((-300, -220, W + 300, H + 240), fill=255)
    return Image.composite(img, Image.new('RGB', (W, H), (0, 0, 0)), vg.filter(ImageFilter.GaussianBlur(120)))
def st(d, xy, text, size, fill, sw=9, anchor='la'):
    d.text(xy, text, font=ImageFont.truetype(B, size), fill=fill, stroke_width=sw, stroke_fill=(0, 0, 0), anchor=anchor)
def badge(d, text='PART 2'):
    d.rounded_rectangle((36, 34, 236, 98), 12, fill=(214, 28, 18)); st(d, (136, 66), text, 40, (255, 255, 255), 0, 'mm')

# ---------------------------------------------------------------- A
img = base()
new = mask([CB['@US1861']]); old = mask([CB['@US1783']])
img = glow(img, new, (255, 190, 40), .55, 30)
img.paste(Image.new('RGB', (W, H), (226, 168, 40)), (0, 0), new)
img = glow(img, old, (255, 40, 20), .5, 14)
img.paste(Image.new('RGB', (W, H), (205, 30, 22)), (0, 0), old)
outline(img, [CB['@US1861']], (255, 236, 190), 2); outline(img, [CB['@US1783']], (255, 225, 215), 2)
img = vignette(img); d = ImageDraw.Draw(img)
st(d, (P(-79.5, 37.5)[0] / S, P(-79.5, 37.5)[1] / S), '1783', 46, (255, 255, 255), 6, 'mm')
st(d, (P(-106, 41)[0] / S, P(-106, 41)[1] / S), '1861', 64, (255, 255, 255), 7, 'mm')
badge(d)
st(d, (36, 430), 'HALF A', 118, (255, 255, 255), 10)
st(d, (36, 548), 'CONTINENT?', 118, (255, 214, 0), 10)
img.save(P2 + 'film/thumbnail.jpg', quality=93)

# ---------------------------------------------------------------- B
img = base()
us83 = mask([CB['@US1783']]); lou = mask([CB['@LOUISIANA']])
img.paste(Image.new('RGB', (W, H), (34, 78, 150)), (0, 0), us83)
img = glow(img, lou, (255, 190, 40), .8, 30)
img.paste(Image.new('RGB', (W, H), (232, 170, 36)), (0, 0), lou)
outline(img, [CB['@LOUISIANA']], (255, 240, 200), 3)
img = vignette(img); d = ImageDraw.Draw(img)
cx, cy = P(-99, 42); cx /= S; cy /= S
d.rounded_rectangle((cx - 150, cy - 58, cx + 150, cy + 58), 14, fill=(255, 250, 235), outline=(0, 0, 0), width=5)
d.ellipse((cx - 136, cy - 10, cx - 116, cy + 10), fill=(0, 0, 0))
st(d, (cx + 14, cy), '$15M', 70, (20, 20, 20), 0, 'mm')
st(d, (P(-80, 37.5)[0] / S, P(-80, 37.5)[1] / S), 'USA 1803', 34, (235, 240, 255), 5, 'mm')
badge(d)
st(d, (36, 430), '3¢ AN', 128, (255, 255, 255), 10)
st(d, (36, 556), 'ACRE', 128, (255, 214, 0), 10)
img.save(P2 + 'film/thumbnail_b.jpg', quality=93)

# ---------------------------------------------------------------- C
src = Image.open(P2 + 'film/media/g_progress.jpg').convert('RGB')
r = max(W / src.width, H / src.height); src = src.resize((int(src.width * r) + 1, int(src.height * r) + 1), Image.LANCZOS)
img = src.crop(((src.width - W) // 2, (src.height - H) // 2, (src.width - W) // 2 + W, (src.height - H) // 2 + H))
img = ImageEnhance.Contrast(ImageEnhance.Color(img).enhance(1.25)).enhance(1.12)
warm = Image.new('RGB', (W, H), (255, 160, 60)); img = Image.blend(img, warm, .12)
shade = Image.linear_gradient('L').rotate(90).resize((W, H)).point(lambda v: int(v * .85))   # dark on the left for the text
img = Image.composite(Image.new('RGB', (W, H), (0, 0, 0)), img, shade.transpose(Image.FLIP_LEFT_RIGHT))
img = vignette(img); d = ImageDraw.Draw(img)
badge(d)
st(d, (36, 300), '13 BROKE', 124, (255, 255, 255), 10)
st(d, (36, 424), 'STATES', 124, (255, 214, 0), 10)
st(d, (40, 560), '→ A CONTINENT', 54, (255, 255, 255), 6)
img.save(P2 + 'film/thumbnail_c.jpg', quality=93)

# ---------------------------------------------------------------- D
# Washington (Gilbert Stuart, Lansdowne portrait, 1796) on the left, the 1861 USA glowing on a north-up map, 'BROKE -> GIANT'
X0, XW = 545, 720                       # map shifted right so Washington has the left side
img = base()
new = mask([CB['@US1861']]); old = mask([CB['@US1783']])
img = glow(img, new, (255, 190, 40), .6, 30)
img.paste(Image.new('RGB', (W, H), (226, 168, 40)), (0, 0), new)
img.paste(Image.new('RGB', (W, H), (205, 30, 22)), (0, 0), old)
outline(img, [CB['@US1861']], (255, 236, 190), 2); outline(img, [CB['@US1783']], (255, 225, 215), 2)
img = vignette(img)
w = Image.open(P2 + 'film/media/Gilbert_Stuart_George_Washington_Lansdowne_portrai.jpg').convert('RGB')
w = w.crop((700, 380, 1620, 1500)); w = w.resize((int(w.width * H / w.height), H), Image.LANCZOS)
w = ImageEnhance.Contrast(ImageEnhance.Brightness(w).enhance(1.15)).enhance(1.1)
fade = Image.linear_gradient("L").rotate(90).transpose(Image.FLIP_LEFT_RIGHT).resize((w.width, H))   # 255 left -> 0 right
fade = fade.point(lambda v: 255 if v > 150 else int((v / 150) ** 1.6 * 255))
img.paste(w, (-90, 0), fade)
d = ImageDraw.Draw(img)
st(d, (P(-79.5, 37.5)[0] / S, P(-79.5, 37.5)[1] / S), '1783', 40, (255, 255, 255), 6, 'mm')
st(d, (P(-106, 41)[0] / S, P(-106, 41)[1] / S), '1861', 60, (255, 255, 255), 7, 'mm')
badge(d)
st(d, (36, 448), 'BROKE', 130, (255, 255, 255), 11)
st(d, (36, 580), 'TO GIANT', 112, (255, 214, 0), 10)
img.save(P2 + 'film/thumbnail_d.jpg', quality=93)
print('saved 4 thumbnails')
