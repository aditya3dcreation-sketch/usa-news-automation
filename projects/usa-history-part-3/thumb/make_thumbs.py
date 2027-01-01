"""Three thumbnails for USA History Part 3 (YouTube Test & Compare). Maps north-up, east-right.
A: Part 1/2 house style: Thulstrup's Battle of Gettysburg full frame, 'AMERICA / VS AMERICA', red PART 3 box, inset split map.
B: the split map large: the Union in the Stars and Stripes, the Confederacy grey, 'BROTHER VS BROTHER'.
C: Lincoln's portrait on the right, dark grade, '620,000 DEAD'."""
import json, math, numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
W, H = 1280, 720
P = '/home/user/usa-news-automation/projects/usa-history-part-3/'
GEO = '/home/user/usa-news-automation/.claude/skills/complete-history-studio/assets/geo/'
B = '/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf'
CB = {f['properties']['NAME']: f['geometry'] for f in json.load(open(GEO + 'custom_borders.geojson'))['features']}
LAND = json.load(open(GEO + 'land.geojson'))
def polys(geo):
    for p in (geo['coordinates'] if geo['type'] == 'MultiPolygon' else [geo['coordinates']]): yield p
def grade(img, warm=(1.08, 1.0, .88), con=1.25):
    a = np.asarray(img).astype(float) / 255; a = np.clip((a - .5) * con + .5, 0, 1) * np.array(warm)
    return Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))
def box(d, x, y, text, font, padx, pady, fill=(8, 8, 8)):
    l, t, r, b = d.textbbox((0, 0), text, font=font)
    d.rectangle((x, y, x + (r - l) + 2 * padx, y + (b - t) + 2 * pady), fill=fill, outline=(255, 255, 255), width=3)
    d.text((x + padx - l, y + pady - t), text, font=font, fill=(255, 255, 255))
    return y + (b - t) + 2 * pady
def split_map(MW, MH, LON0, LON1, LAT0, LAT1, union_flag=False, sea=(24, 44, 62)):
    kx = math.cos(math.radians((LAT0 + LAT1) / 2)); sx = MW / ((LON1 - LON0) * kx)
    P_ = lambda lon, lat: ((lon - LON0) * kx * sx, (LAT1 - lat) * sx)
    m = Image.new('RGB', (MW, MH), sea); md = ImageDraw.Draw(m)
    for f in LAND['features']:
        if f['geometry']:
            for p in polys(f['geometry']): md.polygon([P_(*c) for c in p[0]], fill=(150, 136, 104))
    um = Image.new('L', (MW, MH), 0); ud = ImageDraw.Draw(um)
    for p in polys(CB['@UNION1861B']): ud.polygon([P_(*c) for c in p[0]], fill=255)
    if union_flag:   # Stars and Stripes clipped to the Union
        fl = Image.new('RGB', (MW, MH), (255, 255, 255)); fd = ImageDraw.Draw(fl); sh = MH / 13
        for i in range(0, 13, 2): fd.rectangle((0, i * sh, MW, (i + 1) * sh), fill=(178, 34, 52))
        x0u, y0u = P_(-125, 49.5); cw, ch = MW * .26, 7 * sh
        fd.rectangle((x0u, 0, x0u + cw, ch), fill=(60, 59, 110))
        def star(cx, cy, r):
            pts = [(cx + (r if k % 2 == 0 else r * .4) * math.sin(math.pi * k / 5), cy - (r if k % 2 == 0 else r * .4) * math.cos(math.pi * k / 5)) for k in range(10)]
            fd.polygon(pts, fill=(255, 255, 255))
        for r in range(5):
            for c in range(6 if r % 2 == 0 else 5):
                star(x0u + cw * (c + (.5 if r % 2 == 0 else 1)) / 6, ch * (r + .6) / 5.2, sh * .32)
        m.paste(fl, (0, 0), um)
    else:
        m.paste(Image.new('RGB', (MW, MH), (40, 82, 190)), (0, 0), um)
    for p in polys(CB['@CSA11']): md.polygon([P_(*c) for c in p[0]], fill=(128, 128, 134), outline=(60, 60, 66))
    for p in polys(CB['@UNION1861B']): md.line([P_(*c) for c in p[0]], fill=(20, 20, 40), width=2)
    return m, P_

# ---------------- A: house style
ph = Image.open(P + 'thumb/src_gettysburg.jpg').convert('RGB')
ph = ph.crop((300, 230, 300 + 900, 230 + 506)).resize((W, H), Image.LANCZOS)   # the charge, centre-right of the print
img = grade(ph)
vg = Image.new('L', (W, H), 0); ImageDraw.Draw(vg).ellipse((-300, -220, W + 300, H + 260), fill=255)
img = Image.composite(img, Image.new('RGB', (W, H), (0, 0, 0)), vg.filter(ImageFilter.GaussianBlur(110)))
g = np.clip(1 - np.linspace(0, 1, W)[None, :] / .55, 0, 1) ** 1.5
img = Image.composite(Image.new('RGB', (W, H), (6, 6, 10)), img, Image.fromarray((np.repeat(g, H, 0) * 170).astype(np.uint8)))
m, _ = split_map(330, 200, -126, -65, 23, 50)
mx, my = W - 330 - 30, H - 200 - 30
d = ImageDraw.Draw(img)
d.rectangle((mx - 5, my - 5, mx + 335, my + 205), fill=(255, 255, 255)); img.paste(m, (mx, my))
F1, F2, F3 = ImageFont.truetype(B, 96), ImageFont.truetype(B, 84), ImageFont.truetype(B, 30)
y = box(d, 34, 40, 'AMERICA', F1, 20, 14)
y = box(d, 34, y + 10, 'VS AMERICA', F1, 20, 14)
box(d, 34, y + 14, 'PART 3', F2, 18, 10, fill=(176, 18, 14))
box(d, mx, my - 52, '1861 – 1877', F3, 10, 6)
img.save(P + 'film/thumbnail.jpg', quality=93)

# ---------------- B: the split map
LON0, LON1, LAT0, LAT1 = -126, -64, 15, 50.5
m, PP = split_map(W, H, LON0, LON1, LAT0, LAT1, union_flag=True, sea=(16, 30, 46))
img = grade(m, (1, 1, 1), 1.05)
d = ImageDraw.Draw(img)
# a crack along the Union/Confederacy line
import random; random.seed(3)
crack = [(-106.6, 36.6), (-103, 36.5), (-100, 36.5), (-94.6, 36.5), (-89.5, 36.5), (-84, 36.6), (-81.7, 36.6), (-80.2, 37.4), (-78.4, 38.6), (-77.0, 38.9), (-75.6, 38.0)]
pts = [PP(*c) for c in crack]
pass
F1 = ImageFont.truetype(B, 104)
for (txt, yy) in (('BROTHER VS BROTHER', 585),):
    l, t, r, b = d.textbbox((0, 0), txt, font=F1); x = (W - (r - l)) // 2
    d.rectangle((x - 22, yy - 12, x + (r - l) + 22, yy + (b - t) + 14), fill=(8, 8, 8), outline=(255, 255, 255), width=3)
    d.text((x - l, yy - t), txt, font=F1, fill=(255, 255, 255))
F4 = ImageFont.truetype(B, 40)
for txt, lon, lat in (('UNION', -97, 45.5), ('CONFEDERACY', -89, 32.8)):
    x, y = PP(lon, lat); l, t, r, b = d.textbbox((0, 0), txt, font=F4)
    d.rectangle((x - (r - l) / 2 - 10, y - 30, x + (r - l) / 2 + 10, y + 26), fill=(8, 8, 8))
    d.text((x, y), txt, font=F4, fill=(255, 255, 255), anchor='mm')
img.save(P + 'film/thumbnail_b.jpg', quality=93)

# ---------------- C: Lincoln, 620,000 DEAD
li = Image.open(P + 'thumb/src_lincoln.jpg').convert('L').convert('RGB')
s = H / li.height * 1.05; li = li.resize((int(li.width * s), int(li.height * s)), Image.LANCZOS)
fm = np.clip(np.linspace(0, 1, li.width) / .35, 0, 1)[None, :] * np.clip(np.linspace(1, 0, li.width) / .08, 0, 1)[None, :]
img = Image.new('RGB', (W, H), (10, 10, 12)); img.paste(li, (W - li.width + 20, -20), Image.fromarray((np.repeat(fm, li.height, 0) * 255).astype(np.uint8)))
fade_ = np.clip((np.linspace(0, 1, W) - .25) / .3, 0, 1)[None, :]
img = Image.composite(img, Image.new('RGB', (W, H), (10, 10, 12)), Image.fromarray((np.repeat(fade_, H, 0) * 255).astype(np.uint8)))
img = grade(img, (1.06, 1.0, .92), 1.15)
d = ImageDraw.Draw(img)
F1 = ImageFont.truetype(B, 170); F2 = ImageFont.truetype(B, 150)
d.text((40, 140), '620,000', font=F1, fill=(230, 40, 30), stroke_width=4, stroke_fill=(0, 0, 0))
d.text((44, 330), 'DEAD', font=F2, fill=(255, 255, 255), stroke_width=4, stroke_fill=(0, 0, 0))
box(d, 44, 500, 'PART 3', ImageFont.truetype(B, 72), 16, 8, fill=(176, 18, 14))
img.save(P + 'film/thumbnail_c.jpg', quality=93)
print('saved A B C')
