"""Charts and diagrams for the USA history part 1 film (approximate figures, own work)."""
import math
from PIL import Image, ImageDraw, ImageFont
W, H = 1920, 1080
BG, FG, GOLD, BLUE, RED, GREY = (14, 16, 24), (236, 232, 222), (214, 170, 80), (60, 110, 220), (205, 55, 45), (120, 118, 130)
CIN = '/home/user/usa-news-automation/.claude/skills/complete-history-studio/assets/fonts/Cinzel-Variable.ttf'
BLK = '/usr/share/fonts/opentype/inter/InterDisplay-Black.otf'
BLD = '/usr/share/fonts/opentype/inter/Inter-Bold.otf'
MED = '/usr/share/fonts/opentype/inter/InterDisplay-Medium.otf'
F = lambda p, s: ImageFont.truetype(p, s)
OUT = '/home/user/usa-news-automation/projects/the-entire-history-of-the-usa-part-1/film/media/'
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


vbars('chart_starving.png', "The Starving Time", "colonists at Jamestown", ["Autumn 1609", "Spring 1610"],
      [500, 60], ["~500", "~60"], [GOLD, RED], 560, "Approximate figures. Historians' estimates vary.")
vbars('chart_debt.png', "The price of victory", "British national debt, in millions of pounds", ["1754", "1763"],
      [75, 133], ["~£75m", "~£133m"], [BLUE, RED], 150, "Approximate figures.")
vbars('chart_population.png', "The colonies grow", "people in the British mainland colonies", ["1650", "1700", "1750", "1775"],
      [50, 250, 1170, 2500], ["~50,000", "~250,000", "~1.2 million", "~2.5 million"], [GREY, BLUE, GOLD, RED], 2700,
      "Approximate estimates, including enslaved people. Native Americans are not counted.")
# range of estimates for the population north of Mexico before 1492
im, d = base("How many people?", "estimates of the population north of Mexico before 1492", "Historians disagree. These are the range of published estimates.")
x0, x1, y = 260, W - 260, 560
d.line([(x0, y), (x1, y)], fill=GREY, width=4)
for v in range(0, 21, 2):
    x = x0 + (x1 - x0) * v / 20; d.line([(x, y - 14), (x, y + 14)], fill=GREY, width=3)
    d.text((x, y + 55), f"{v}m", font=F(MED, 34), fill=FG, anchor='mm')
a, b = x0 + (x1 - x0) * 2 / 20, x0 + (x1 - x0) * 18 / 20
d.rounded_rectangle([a, y - 70, b, y - 25], 20, fill=GOLD)
d.text(((a + b) / 2, y - 140), "from about 2 million to about 18 million", font=F(BLK, 56), fill=FG, anchor='mm')
d.text((W / 2, y + 170), "millions of people", font=F(BLD, 38), fill=GREY, anchor='mm')
save(im, 'chart_native.png')
# the thirteen colonies, north to south, with founding years
im, d = base("The thirteen colonies", "north to south, with the year each was founded", "Dates are the first lasting English settlement or charter.")
cols = [("New Hampshire", 1623), ("Massachusetts", 1620), ("Rhode Island", 1636), ("Connecticut", 1636), ("New York", 1664),
        ("New Jersey", 1664), ("Pennsylvania", 1681), ("Delaware", 1638), ("Maryland", 1634), ("Virginia", 1607),
        ("North Carolina", 1653), ("South Carolina", 1670), ("Georgia", 1732)]
for i, (n, yr) in enumerate(cols):
    cx = 560 if i < 7 else 1360; cy = 300 + (i if i < 7 else i - 7) * 95
    c = BLUE if i < 4 else (GOLD if i < 8 else RED)
    d.ellipse([cx - 230, cy - 14, cx - 202, cy + 14], fill=c)
    d.text((cx - 180, cy), n, font=F(BLD, 46), fill=FG, anchor='lm')
    d.text((cx + 330, cy), str(yr), font=F(BLK, 46), fill=GOLD, anchor='rm')
for j, (t, c) in enumerate([("New England", BLUE), ("Middle colonies", GOLD), ("Southern colonies", RED)]):
    x = 520 + j * 400; yy = 300 + 7 * 95 + 30
    d.rectangle([x - 34, yy - 12, x - 10, yy + 12], fill=c); d.text((x + 6, yy), t, font=F(MED, 36), fill=FG, anchor='lm')
save(im, 'chart_colonies.png')
# the road to independence
im, d = base("The road to independence", "1754 – 1783", "")
ev = [(1754, "War in the Ohio Valley"), (1763, "France loses North America"), (1765, "Stamp Act"), (1770, "Boston Massacre"),
      (1773, "Boston Tea Party"), (1775, "Lexington and Concord"), (1776, "Declaration of Independence"), (1777, "Saratoga"),
      (1781, "Yorktown"), (1783, "Treaty of Paris")]
x0, x1, y = 200, W - 200, 600
d.line([(x0, y), (x1, y)], fill=GREY, width=6)
for i, (yr, t) in enumerate(ev):
    x = x0 + (x1 - x0) * i / (len(ev) - 1); up = i % 2 == 0
    c = RED if yr in (1776, 1781, 1783) else GOLD
    d.ellipse([x - 16, y - 16, x + 16, y + 16], fill=c)
    yy = y - 70 if up else y + 70
    d.text((x, yy), str(yr), font=F(BLK, 50), fill=c, anchor='mm')
    words = t.split(); half = (len(words) + 1) // 2
    lines = [" ".join(words[:half]), " ".join(words[half:])] if len(t) > 14 else [t]
    for k, ln in enumerate(lines):
        d.text((x, (yy - 60 - 40 * (len(lines) - 1 - k)) if up else (yy + 55 + 40 * k)), ln, font=F(MED, 36), fill=FG, anchor='mm')
save(im, 'chart_timeline.png')
