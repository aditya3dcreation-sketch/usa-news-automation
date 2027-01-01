"""Thumbnails F and G: the two countries are named by their flags, so the topic is clear at a glance.
F: USA in the Stars and Stripes, Canada in the Maple Leaf flag, label CANADA, text 'WHY NOT USA?'.
G: Canada painted in the Stars and Stripes, a big '?', text '51ST STATE?'."""
import json, math
from PIL import Image, ImageDraw, ImageFilter, ImageFont
W, H, S = 1280, 720, 2
F = '/home/user/usa-news-automation/projects/why-isnt-canada-part-of-the-usa/'
LON0, LON1, LAT0, LAT1 = -178, -46, 14, 78
K = 110 / 132  # zoomed out a little so the words sit beside the USA, not on it
B = '/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf'
EMOJI = '/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf'
US_RED, US_BLUE, CA_RED = (178, 34, 52), (40, 59, 110), (216, 6, 33)


def merc(lat):
    return math.log(math.tan(math.pi / 4 + math.radians(max(-80, min(lat, 80))) / 2))


def P(lon, lat):  # Mercator: north up, east right
    x = (lon - LON0) / (LON1 - LON0)
    y = (merc(lat) - merc(LAT0)) / (merc(LAT1) - merc(LAT0))
    return (60 + x * 1180) * S, (H - 10 - y * 820 * K * (merc(78) - merc(14)) / (merc(78) - merc(18))) * S


g = json.load(open('/root/.hds/borders/world_2010.geojson'))
nm = lambda f: f['properties'].get('NAME')


def layer(keep):
    im = Image.new('L', (W * S, H * S), 0); d = ImageDraw.Draw(im)
    for f in g['features']:
        if not keep(f) or not f['geometry']: continue
        geo = f['geometry']; ps = geo['coordinates'] if geo['type'] == 'MultiPolygon' else [geo['coordinates']]
        for p in ps: d.polygon([P(*c) for c in p[0]], fill=255)
    return im.resize((W, H), Image.LANCZOS)


land, usa, can = layer(lambda f: True), layer(lambda f: nm(f) == 'United States'), layer(lambda f: nm(f) == 'Canada')
pt = lambda lon, lat: tuple(v / S for v in P(lon, lat))


def star(d, cx, cy, r, fill):
    pts = []
    for i in range(10):
        a = -math.pi / 2 + i * math.pi / 5; rr = r if i % 2 == 0 else r * 0.4
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    d.polygon(pts, fill=fill)


def us_flag(x0, y0, x1, y1, stripe):
    """Stars and Stripes over the box; canton at its top-left."""
    im = Image.new('RGB', (W, H), (255, 255, 255)); d = ImageDraw.Draw(im)
    for i in range(int((H) / stripe) + 2):
        if i % 2 == 0: d.rectangle((0, y0 + i * stripe, W, y0 + (i + 1) * stripe - 1), fill=US_RED)
    for i in range(1, int(y0 / stripe) + 2):  # stripes above the box too
        if i % 2 == 1: d.rectangle((0, y0 - i * stripe, W, y0 - (i - 1) * stripe - 1), fill=US_RED)
    cw, ch = (x1 - x0) * 0.42, stripe * 7
    d.rectangle((0, 0, x0 + cw, y0 + ch), fill=US_BLUE)
    for r in range(5):
        for c in range(6):
            star(d, x0 + cw * (c + .5) / 6, y0 + ch * (r + .5) / 5, stripe * .42, (255, 255, 255))
    return im


def maple(size):
    """Red maple-leaf silhouette from the emoji glyph's shape."""
    fnt = ImageFont.truetype(EMOJI, 109)
    im = Image.new('RGBA', (136, 128), (0, 0, 0, 0)); ImageDraw.Draw(im).text((0, 0), '\U0001F341', font=fnt, embedded_color=True)
    a = im.getchannel('A').crop(im.getbbox()).resize((size, size), Image.LANCZOS)
    return a.point(lambda v: 255 if v > 110 else 0).filter(ImageFilter.GaussianBlur(1.2))


def base():
    img = Image.new('RGB', (W, H), (14, 22, 36))
    for y in range(H):
        ImageDraw.Draw(img).line((0, y, W, y), fill=(12 + y * 12 // H, 20 + y * 20 // H, 34 + y * 26 // H))
    img.paste(Image.new('RGB', (W, H), (54, 58, 64)), (0, 0), land)
    return img


def borders(img, names, col=(255, 255, 255), w=3):
    d = ImageDraw.Draw(img)
    for f in g['features']:
        if nm(f) not in names or not f['geometry']: continue
        geo = f['geometry']; ps = geo['coordinates'] if geo['type'] == 'MultiPolygon' else [geo['coordinates']]
        for p in ps:
            if len(p[0]) > 30: d.line([pt(*c) for c in p[0]], fill=col, width=w)


def glow(img, mask, col, k=26, s=0.8):
    gl = mask.filter(ImageFilter.GaussianBlur(k)).point(lambda v: min(255, int(v * 1.5 * s)))
    return Image.composite(Image.new('RGB', (W, H), col), img, gl)


def text(img, xy, t, size, fill, sw=10, anchor='la', box=False):
    d = ImageDraw.Draw(img)
    if box:  # solid black plate so the words stay readable over the flag
        x0, y0, x1, y1 = d.textbbox(xy, t, font=ImageFont.truetype(B, size), anchor=anchor)
        d.rounded_rectangle((x0 - 18, y0 - 14, x1 + 18, y1 + 14), 10, fill=(8, 8, 10))
    d.text(xy, t, font=ImageFont.truetype(B, size), fill=fill, stroke_width=sw, stroke_fill=(0, 0, 0), anchor=anchor)


def vignette(img):
    vg = Image.new('L', (W, H), 0); ImageDraw.Draw(vg).ellipse((-260, -200, W + 260, H + 220), fill=255)
    return Image.composite(img, Image.new('RGB', (W, H), (0, 0, 0)), vg.filter(ImageFilter.GaussianBlur(120)))


# contiguous USA box and Canada box in pixels
ux0, uy0 = pt(-125, 49.4); ux1, uy1 = pt(-67, 25)
cx0, cy0 = pt(-141, 72); cx1, cy1 = pt(-52, 42)

# ---------- F: both flags ----------
img = base()
img = glow(img, can, (255, 60, 40), s=.6)
img.paste(us_flag(ux0, uy0, ux1, uy1, (uy1 - uy0) / 13), (0, 0), usa)
ca = Image.new('RGB', (W, H), (255, 255, 255)); dc = ImageDraw.Draw(ca)
band = (cx1 - cx0) * 0.25
dc.rectangle((0, 0, cx0 + band, H), fill=CA_RED); dc.rectangle((cx1 - band, 0, W, H), fill=CA_RED)
lx, ly = pt(-98, 61)
ml = maple(250); ca.paste(Image.new('RGB', ml.size, CA_RED), (int(lx - 125), int(ly - 125)), ml)
img.paste(ca, (0, 0), can)
borders(img, ('Canada', 'United States'), (20, 20, 20), 4)
img = vignette(img)
text(img, pt(-98, 52.2), 'CANADA', 62, (255, 255, 255), 7, 'mm')
text(img, (34, 452), 'WHY NOT', 112, (255, 255, 255), box=True)
text(img, (34, 566), 'USA?', 128, (255, 214, 0), box=True)
img.save(F + 'film/thumbnail_f.jpg', quality=93)

# ---------- G: Canada in the Stars and Stripes ----------
img = base()
img.paste(Image.new('RGB', (W, H), (34, 78, 150)), (0, 0), usa)
img = glow(img, can, (255, 255, 255), s=.5)
img.paste(us_flag(cx0, cy0, cx1, cy1, (cy1 - cy0) / 13), (0, 0), can)
borders(img, ('Canada',), (255, 255, 255), 3)
img = vignette(img)
text(img, pt(-93, 59), '?', 300, (255, 214, 0), 12, 'mm')
text(img, pt(-99, 39), 'USA', 58, (235, 240, 255), 6, 'mm')
text(img, pt(-122, 64), 'CANADA', 56, (255, 255, 255), 7, 'mm')
text(img, (34, 452), '51ST', 128, (255, 255, 255), box=True)
text(img, (34, 572), 'STATE?', 116, (255, 214, 0), box=True)
img.save(F + 'film/thumbnail_g.jpg', quality=93)
print('saved F, G')
