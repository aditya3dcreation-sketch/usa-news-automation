"""Three thumbnails for YouTube Test & Compare (all promise the title: a huge country vanished from the map).

A  film/thumbnail.jpg    dark Europe map: the Commonwealth at its height in red, torn into three pieces, 'ERASED' 1795
B  film/thumbnail_b.jpg  Matejko's Rejtan (1866), the deputy on the floor, 'I DO NOT ALLOW'
C  film/thumbnail_c.jpg  four small maps 1771 / 1773 / 1793 / 1795, the red land shrinking to nothing, 'GONE IN 23 YEARS'
Maps are north-up, east-right (Mercator). Shapes: historical-basemaps snapshots and assets/geo/custom_borders.geojson.
"""
import json, math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageEnhance
from shapely.geometry import shape, box, mapping
from shapely.affinity import translate

W, H, S = 1280, 720, 2
PL = '/home/user/usa-news-automation/projects/poland-lithuania/'
GEO = '/home/user/usa-news-automation/.claude/skills/complete-history-studio/assets/geo/custom_borders.geojson'
B = '/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf'
merc = lambda lat: math.log(math.tan(math.pi / 4 + math.radians(max(-85, min(85, lat))) / 2))
def snap(year, name):
    for f in json.load(open(f'/root/.hds/borders/world_{year}.geojson'))['features']:
        if f['properties'].get('NAME') == name and f['geometry']: return shape(f['geometry'])
    raise KeyError(name)
CB = {f['properties']['NAME']: shape(f['geometry']) for f in json.load(open(GEO))['features']}
LAND = [shape(f['geometry']) for f in json.load(open('/root/.hds/borders/world_2010.geojson'))['features'] if f['geometry']]

class Frame:
    """a lon/lat box drawn into a pixel box (x, y, w, h) on the canvas"""
    def __init__(s, lon0, lon1, lat0, lat1, x, y, w, h):
        s.b = (lon0, lon1, lat0, lat1); s.r = (x, y, w, h)
    def P(s, lon, lat):
        lon0, lon1, lat0, lat1 = s.b; x, y, w, h = s.r
        return (x + (lon - lon0) / (lon1 - lon0) * w) * S, (y + h - (merc(lat) - merc(lat0)) / (merc(lat1) - merc(lat0)) * h) * S
def polys(g):
    if g.is_empty: return []
    return [g] if g.geom_type == 'Polygon' else [p for p in getattr(g, 'geoms', []) if p.geom_type == 'Polygon']
def mask(fr, geoms):
    im = Image.new('L', (W * S, H * S), 0); d = ImageDraw.Draw(im)
    for g in geoms:
        for p in polys(g): d.polygon([fr.P(*c) for c in p.exterior.coords], fill=255)
    return im.resize((W, H), Image.LANCZOS)
def outline(img, fr, geoms, col, w=2):
    d = ImageDraw.Draw(img)
    for g in geoms:
        for p in polys(g): d.line([(x / S, y / S) for x, y in (fr.P(*c) for c in p.exterior.coords)], fill=col, width=w)
def bg():
    yy = np.linspace(0, 1, H)[:, None] + 0 * np.linspace(0, 1, W)[None, :]
    return Image.fromarray(np.stack([8 + 12 * yy, 14 + 20 * yy, 26 + 28 * yy], -1).astype(np.uint8))
def land(img, fr, col=(48, 52, 58), clip=False):
    lb = box(fr.b[0] - 5, fr.b[2] - 5, fr.b[1] + 5, fr.b[3] + 5)
    m = mask(fr, [g.intersection(lb) for g in LAND if g.intersects(lb)])
    if clip:   # keep the land inside the panel
        r = Image.new('L', (W, H), 0); x, y, w, h = fr.r; ImageDraw.Draw(r).rectangle((x, y, x + w, y + h), fill=255)
        m = Image.fromarray((np.asarray(m, dtype=np.uint16) * np.asarray(r) // 255).astype(np.uint8))
    img.paste(Image.new('RGB', (W, H), col), (0, 0), m); return img
def glow(img, m, col, k=.8, r=26):
    g = m.filter(ImageFilter.GaussianBlur(r)).point(lambda v: int(min(255, v * 1.6) * k))
    return Image.composite(Image.new('RGB', (W, H), col), img, g)
def vignette(img):
    vg = Image.new('L', (W, H), 0); ImageDraw.Draw(vg).ellipse((-300, -220, W + 300, H + 240), fill=255)
    return Image.composite(img, Image.new('RGB', (W, H), (0, 0, 0)), vg.filter(ImageFilter.GaussianBlur(120)))
def st(d, xy, text, size, fill, sw=9, anchor='la'):
    d.text(xy, text, font=ImageFont.truetype(B, size), fill=fill, stroke_width=sw, stroke_fill=(0, 0, 0), anchor=anchor)

CW = snap(1650, 'Polish–Lithuanian Commonwealth').buffer(0)
# ---------------------------------------------------------------- A: torn into three
fr = Frame(4, 46, 40, 62, 380, 10, 900, 700)
img = land(bg(), fr)
# rough partition zones (north-up): Prussia takes the north-west, Austria the south-west, Russia the east
pru = CW.intersection(box(0, 51.6, 23.2, 60))
aus = CW.intersection(box(0, 40, 26.5, 51.6))
rus = CW.difference(pru).difference(aus)
pieces = [(translate(pru, -1.6, .9), (196, 32, 24)), (translate(aus, -.9, -1.0), (176, 26, 20)), (translate(rus, 1.4, .2), (214, 38, 26))]
allm = mask(fr, [p for p, _ in pieces])
img = glow(img, allm, (255, 50, 20), .55, 26)
for p, c in pieces: img.paste(Image.new('RGB', (W, H), c), (0, 0), mask(fr, [p]))
outline(img, fr, [p for p, _ in pieces], (255, 220, 205), 3)
img = vignette(img); d = ImageDraw.Draw(img)
st(d, (36, 400), 'ERASED', 150, (255, 255, 255), 11)
st(d, (40, 560), '1795', 96, (255, 214, 0), 9)
img.save(PL + 'film/thumbnail.jpg', quality=93)

# ---------------------------------------------------------------- B: Rejtan
src = Image.open(PL + 'film/media/' + json.load(open('/tmp/claude-0/s/605382618769/scratchpad/pl_art.json'))['rejtan']['file']).convert('RGB')
cw, ch = src.width * .62, src.width * .62 * 9 / 16      # crop on the right: Rejtan on the floor and the door
x0 = src.width - cw; y0 = min(src.height - ch, src.height * .30)
img = src.crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch))).resize((W, H), Image.LANCZOS)
img = ImageEnhance.Contrast(ImageEnhance.Color(img).enhance(1.2)).enhance(1.15)
shade = Image.linear_gradient('L').rotate(90).resize((W, H)).point(lambda v: int(v * .8))
img = Image.composite(Image.new('RGB', (W, H), (0, 0, 0)), img, shade.transpose(Image.FLIP_LEFT_RIGHT))
img = vignette(img); d = ImageDraw.Draw(img)
st(d, (36, 250), '"I DO', 132, (255, 255, 255), 10)
st(d, (36, 390), 'NOT', 132, (255, 255, 255), 10)
st(d, (36, 530), 'ALLOW"', 132, (255, 214, 0), 10)
img.save(PL + 'film/thumbnail_b.jpg', quality=93)

# ---------------------------------------------------------------- C: gone in 23 years
img = bg()
shapes = [('1771', CW), ('1773', snap(1783, 'Poland')), ('1793', CB['@PL_1793']), ('1795', None)]
for k, (yr, g) in enumerate(shapes):
    fr = Frame(12, 36, 44, 59, 20 + k * 312, 170, 300, 360)
    img = land(img, fr, (52, 56, 64), clip=True)
    if g is not None:
        m = mask(fr, [g]); img = glow(img, m, (255, 50, 20), .45, 14)
        img.paste(Image.new('RGB', (W, H), (210, 34, 24)), (0, 0), m); outline(img, fr, [g], (255, 220, 205), 2)
    d = ImageDraw.Draw(img)
    d.rectangle((20 + k * 312, 170, 320 + k * 312, 530), outline=(200, 200, 200), width=3)
    st(d, (170 + k * 312, 500), yr, 46, (255, 255, 255), 6, 'mm')
d = ImageDraw.Draw(img)
st(d, (W // 2, 92), 'GONE IN', 104, (255, 255, 255), 9, 'mm')
st(d, (W // 2, 640), '23 YEARS', 120, (255, 214, 0), 10, 'mm')
img.save(PL + 'film/thumbnail_c.jpg', quality=93)
print('saved 3 thumbnails')
