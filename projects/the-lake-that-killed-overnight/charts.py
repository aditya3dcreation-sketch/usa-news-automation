"""Charts and diagrams for the Lake Nyos film (approximate figures, own work)."""
import math
from PIL import Image, ImageDraw, ImageFont
W, H = 1920, 1080
BG, FG, GOLD, BLUE, RED, GREY = (14, 16, 24), (236, 232, 222), (214, 170, 80), (60, 110, 220), (205, 55, 45), (120, 118, 130)
CIN = '/home/user/usa-news-automation/.claude/skills/complete-history-studio/assets/fonts/Cinzel-Variable.ttf'
BLK = '/usr/share/fonts/opentype/inter/InterDisplay-Black.otf'
BLD = '/usr/share/fonts/opentype/inter/Inter-Bold.otf'
MED = '/usr/share/fonts/opentype/inter/InterDisplay-Medium.otf'
F = lambda p, s: ImageFont.truetype(p, s)
OUT = '/home/user/usa-news-automation/projects/the-lake-that-killed-overnight/film/media/'
def base(title, sub, note):
    im = Image.new('RGB', (W, H), BG); d = ImageDraw.Draw(im)
    d.text((W // 2, 95), title, font=F(CIN, 76), fill=FG, anchor='mm')
    if sub: d.text((W // 2, 175), sub, font=F(MED, 38), fill=GOLD, anchor='mm')
    if note: d.text((W // 2, H - 45), note, font=F(MED, 24), fill=GREY, anchor='mm')
    return im, d
def save(im, name):
    bg = Image.new('RGB', im.size, BG); s = im.resize((int(W * .8), int(H * .8)), Image.LANCZOS)
    bg.paste(s, ((W - s.width) // 2, 70)); bg.save(OUT + name)
def vbars(name, title, sub, labels, vals, texts, cols, vmax, note):
    im, d = base(title, sub, note)
    x0, x1, yb, top = 260, W - 260, H - 170, 300
    n = len(vals); slot = (x1 - x0) / n; bw = slot * .5
    d.line([(x0 - 40, yb), (x1 + 40, yb)], fill=GREY, width=3)
    for i, (l, v, t, c) in enumerate(zip(labels, vals, texts, cols)):
        cx = x0 + slot * (i + .5); h = max(6, (yb - top) * v / vmax)
        d.rectangle([cx - bw / 2, yb - h, cx + bw / 2, yb], fill=c)
        d.text((cx, yb - h - 50), t, font=F(BLK, 60), fill=FG, anchor='mm')
        d.text((cx, yb + 50), l, font=F(BLD, 38), fill=FG, anchor='mm')
    save(im, name)
# mechanism
def node(d, xy, r, text, sub, c):
    x, y = xy; d.ellipse([x - r, y - r, x + r, y + r], outline=c, width=10, fill=(24, 28, 40))
    d.text((x, y - (18 if sub else 0)), text, font=F(BLK, 72), fill=FG, anchor='mm')
    if sub: d.text((x, y + 55), sub, font=F(MED, 32), fill=GOLD, anchor='mm')
def arrow(d, a, b, c, w=12, head=34):
    d.line([a, b], fill=c, width=w); ang = math.atan2(b[1] - a[1], b[0] - a[0])
    d.polygon([b, (b[0] - head * math.cos(ang - .45), b[1] - head * math.sin(ang - .45)), (b[0] - head * math.cos(ang + .45), b[1] - head * math.sin(ang + .45))], fill=c)

SKY, WARM, DEEP, ROCK, GAS = (30, 36, 52), (70, 140, 190), (22, 50, 82), (92, 74, 58), (210, 210, 200)
vbars('chart_toll.png', "One night in August 1986", "the toll around Lake Nyos", ["People killed", "Cattle killed", "Treated in hospital"],
      [1746, 3500, 850], ["1,746", "~3,500", "~850"], [RED, GOLD, BLUE], 4000, "Approximate figures for cattle and the injured.")
vbars('chart_two_lakes.png', "Two exploding lakes", "people killed", ["Lake Monoun, August 1984", "Lake Nyos, August 1986"],
      [37, 1746], ["37", "1,746"], [GOLD, RED], 1900, "Both lakes are in western Cameroon, about 100 km apart.")
vbars('chart_density.png', "Why the gas stayed low", "weight of the same volume, compared with air", ["Air", "Carbon dioxide"],
      [1.0, 1.52], ["1", "~1.5"], [BLUE, RED], 1.8, "Carbon dioxide is about one and a half times as dense as air.")

# the lake as a pressure cooker: warm light layer, cold heavy layer full of gas, volcanic pipe below
im, d = base("Inside Lake Nyos", "why the gas stayed trapped", "Simplified. Not to scale.")
L, R_, top, mid, bot = 330, 1590, 330, 520, 820
d.polygon([(L - 80, top), (R_ + 80, top), (R_, bot), (L, bot)], fill=DEEP)
d.polygon([(L - 80, top), (R_ + 80, top), (R_ + 50, mid), (L - 50, mid)], fill=WARM)
d.polygon([(L - 200, top - 20), (L - 80, top), (L, bot), (L - 20, bot + 60), (R_ + 20, bot + 60), (R_, bot), (R_ + 80, top), (R_ + 200, top - 20), (R_ + 200, H - 100), (L - 200, H - 100)], fill=ROCK)
d.rectangle([900, bot + 55, 1020, H - 100], fill=(140, 60, 40))
for y in (930, 880):
    arrow(d, (960, y + 40), (960, y - 20), GAS, 8, 24)
import random; r = random.Random(3)
for _ in range(110):
    x, y = r.uniform(L + 20, R_ - 20), r.uniform(mid + 25, bot - 20); s = r.uniform(4, 9)
    if 560 < x < 1360 and mid + 50 < y < mid + 185: continue
    d.ellipse([x - s, y - s, x + s, y + s], outline=GAS, width=2)
d.text((960, (top + mid) // 2), "warm, light water", font=F(BLD, 44), fill=FG, anchor='mm')
d.text((960, mid + 90), "cold, heavy water", font=F(BLD, 44), fill=FG, anchor='mm')
d.text((960, mid + 150), "full of dissolved carbon dioxide", font=F(MED, 36), fill=GOLD, anchor='mm')
d.text((1240, 950), "volcanic gas seeping up", font=F(MED, 34), fill=FG, anchor='mm')
save(im, 'diagram_layers.png')

# the gas river: the crater lake, then a valley falling away, gas filling the valley floor, a house high on a cliff
im, d = base("A river of gas", "why the man on the cliff survived", "Simplified. Not to scale.")
def gy(x):  # valley floor
    pts = [(150, 430), (330, 420), (420, 560), (560, 580), (640, 470), (760, 560), (1100, 690), (1400, 760), (1770, 800)]
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        if x0 <= x <= x1: return y0 + (y1 - y0) * (x - x0) / (x1 - x0)
    return pts[-1][1]
xs = list(range(150, 1771, 10))
d.polygon([(x, gy(x)) for x in xs] + [(1770, H - 110), (150, H - 110)], fill=ROCK)
d.polygon([(330, 420)] + [(x, gy(x)) for x in range(340, 640, 10)] + [(640, 470)], fill=DEEP)
gx = list(range(640, 1771, 10))
d.polygon([(x, gy(x) - 2) for x in gx] + [(x, gy(x) - 75) for x in gx[::-1]], fill=(175, 190, 185))
# the cliff with the house, standing above the gas
d.polygon([(880, gy(880)), (900, 430), (1010, 410), (1040, gy(1040))], fill=(120, 98, 76))
hx, hy = 955, 410
d.polygon([(hx - 34, hy - 45), (hx + 34, hy - 45), (hx, hy - 85)], fill=GOLD); d.rectangle([hx - 27, hy - 45, hx + 27, hy - 4], fill=GOLD)
d.text((hx, hy - 125), "Upper Nyos, on the cliff: survived", font=F(BLD, 34), fill=GOLD, anchor='mm')
for x, name in [(1230, "Lower Nyos"), (1600, "Cha, Subum, Fang")]:
    y = gy(x); d.rectangle([x - 22, y - 34, x + 22, y - 2], fill=RED)
    d.text((x, y + 60), name, font=F(BLD, 34), fill=FG, anchor='mm')
d.text((470, 650), "Lake Nyos", font=F(BLD, 36), fill=FG, anchor='mm')
arrow(d, (660, gy(660) - 38), (820, gy(820) - 38), (40, 50, 60), 8, 26)
d.text((1480, gy(1480) - 150), "invisible gas, ~50 m deep", font=F(BLD, 38), fill=(200, 215, 210), anchor='mm')
save(im, 'diagram_valley.png')

# the runaway chain reaction
im, d = base("A runaway chain reaction", None, "Simplified.")
cx, cy, R = W // 2, 600, 300
labs = ["Deep water rises", "Pressure drops", "Gas turns to bubbles", "Bubbles drag up more water"]
pts = [(cx + R * math.cos(a), cy + R * math.sin(a) * .85) for a in [-math.pi / 2, 0, math.pi / 2, math.pi]]
for i in range(4):
    a, b = pts[i], pts[(i + 1) % 4]
    m1 = (a[0] + (b[0] - a[0]) * .3, a[1] + (b[1] - a[1]) * .3); m2 = (a[0] + (b[0] - a[0]) * .7, a[1] + (b[1] - a[1]) * .7)
    arrow(d, m1, m2, RED, 12, 36)
for (x, y), t in zip(pts, labs):
    bb = d.textbbox((x, y), t, font=F(BLK, 46), anchor='mm')
    d.rounded_rectangle([bb[0] - 24, bb[1] - 18, bb[2] + 24, bb[3] + 18], 18, fill=(24, 28, 40), outline=BLUE, width=5)
    d.text((x, y), t, font=F(BLK, 46), fill=FG, anchor='mm')
save(im, 'diagram_runaway.png')

# the degassing pipe
im, d = base("Letting the gas out slowly", "the degassing pipe", "Simplified. Not to scale.")
L, R_, top, bot = 330, 1590, 500, 930
d.polygon([(L - 80, top), (R_ + 80, top), (R_, bot), (L, bot)], fill=DEEP)
d.polygon([(L - 80, top), (R_ + 80, top), (R_ + 60, top + 110), (L - 60, top + 110)], fill=WARM)
d.rectangle([1000, 475, 1040, 490], fill=(200, 200, 200))
d.rectangle([1008, 380, 1032, bot - 40], fill=(225, 225, 225))
for i in range(26):
    a = -math.pi / 2 + (i - 12.5) * .07; l = 90 + (i % 3) * 18
    d.line([(1020, 380), (1020 + l * math.cos(a) * 1.8, 380 + l * math.sin(a))], fill=(235, 240, 245), width=4)
for y in range(bot - 80, 420, -55):
    s = 6 + (bot - y) / 60; d.ellipse([1020 - s, y - s, 1020 + s, y + s], outline=GOLD, width=3)
d.text((1480, 360), "a fountain that powers itself", font=F(BLD, 38), fill=FG, anchor='mm')
d.text((640, 700), "gas-rich deep water", font=F(BLD, 40), fill=FG, anchor='mm')
d.text((1330, bot - 60), "intake ~200 m down", font=F(MED, 34), fill=GOLD, anchor='mm')
save(im, 'diagram_pipe.png')

# timeline of the fix
im, d = base("Defusing the lake", None, "Dates as reported by the scientific teams.")
ev = [(1984, "Lake Monoun", "37 dead"), (1986, "Lake Nyos", "1,746 dead"), (1995, "First test pipe", "at Nyos"),
      (2001, "First permanent pipe", "~200 m deep"), (2005, "UN warning", "the weak natural dam"), (2011, "Two more pipes", ""), (2019, "Backlog of gas", "largely removed")]
x0, x1, y = 170, 1750, 600
d.line([(x0, y), (x1, y)], fill=GREY, width=6)
for i, (yr, a, b) in enumerate(ev):
    x = x0 + (x1 - x0) * (yr - 1982) / (2021 - 1982)
    c = RED if yr in (1984, 1986) else (GOLD if yr == 2005 else BLUE)
    d.ellipse([x - 16, y - 16, x + 16, y + 16], fill=c)
    up = i % 2 == 0; ty = y - 90 if up else y + 90
    d.text((x, ty), str(yr), font=F(BLK, 50), fill=c, anchor='mm')
    d.text((x, ty + (-70 if up else 60)), a, font=F(BLD, 32), fill=FG, anchor='mm')
    if b: d.text((x, ty + (-115 if up else 102)), b, font=F(MED, 28), fill=GREY, anchor='mm')
save(im, 'chart_timeline.png')
print('ok')
