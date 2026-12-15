"""Charts and diagrams for the Canada film (approximate figures, own work)."""
import math
from PIL import Image, ImageDraw, ImageFont
W, H = 1920, 1080
BG, FG, GOLD, BLUE, RED, GREY = (14, 16, 24), (236, 232, 222), (214, 170, 80), (60, 110, 220), (205, 55, 45), (120, 118, 130)
CIN = '/home/user/usa-news-automation/.claude/skills/complete-history-studio/assets/fonts/Cinzel-Variable.ttf'
BLK = '/usr/share/fonts/opentype/inter/InterDisplay-Black.otf'
BLD = '/usr/share/fonts/opentype/inter/Inter-Bold.otf'
MED = '/usr/share/fonts/opentype/inter/InterDisplay-Medium.otf'
F = lambda p, s: ImageFont.truetype(p, s)
OUT = '/home/user/usa-news-automation/projects/why-isnt-canada-part-of-the-usa/film/media/'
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



def hbars(name, title, sub, labels, vals, texts, cols, vmax, note):
    im, d = base(title, sub, note)
    x0, x1, y0 = 640, W - 260, 330; n = len(vals); gap = (H - 200 - y0) / n
    for i, (l, v, t, c) in enumerate(zip(labels, vals, texts, cols)):
        y = y0 + gap * i; w = (x1 - x0) * v / vmax
        d.text((x0 - 30, y + 40), l, font=F(BLD, 42), fill=FG, anchor='rm')
        d.rectangle([x0, y + 5, x0 + w, y + 75], fill=c)
        d.text((x0 + w + 20, y + 40), t, font=F(BLK, 48), fill=FG, anchor='lm')
    save(im, name)
hbars('chart_border.png', "The longest border on Earth", "land and sea borders between two countries", ["Canada – USA", "Kazakhstan – Russia", "Argentina – Chile"],
      [8891, 7644, 6691], ["8,891 km", "~7,600 km", "~6,700 km"], [RED, GREY, GREY], 10500, "About 5,525 miles. Figures: International Boundary Commission; CIA World Factbook.")
vbars('chart_arnold.png', "Arnold's march to Quebec", "autumn 1775, through the wilderness of Maine", ["Set out", "Reached Quebec"],
      [1100, 600], ["~1,100", "~600"], [GOLD, RED], 1250, "Approximate figures.")
hbars('chart_loyalists.png', "Where the Loyalists went", "after the American Revolution", ["Nova Scotia & New Brunswick", "Quebec & future Ontario", "Britain & elsewhere"],
      [35000, 10000, 15000], ["~35,000", "~10,000", "~15,000"], [RED, GOLD, GREY], 45000, "Rough estimates (Jasanoff, Liberty's Exiles). Historians' figures vary.")
# Article XI
im, d = base("Article XI", "Articles of Confederation, 1777", "")
txt = ["\u201cCanada acceding to this confederation,", "and adjoining in the measures of the United States,", "shall be admitted into, and entitled to all", "the advantages of this Union; but no other colony", "shall be admitted into the same, unless such", "admission be agreed to by nine States.\u201d"]
for i, t in enumerate(txt):
    d.text((W // 2, 330 + i * 78), t, font=F(MED, 50), fill=FG if i < 3 else GREY, anchor='mm')
save(im, 'chart_article11.png')
# the two secret plans
im, d = base("Two secret plans", "neither was ever used", "")
for cx, head_, yr, lines, c in [(560, "War Plan Red", "United States · 1930", ["Seize Halifax", "Take the Great Lakes", "Cut Canada off", "from the Empire"], BLUE),
                               (1360, "Defence Scheme No. 1", "Canada · 1921", ["Strike first", "Take Seattle, Spokane,", "Albany...", "then retreat and", "blow up the bridges"], RED)]:
    d.rounded_rectangle([cx - 360, 270, cx + 360, 900], 26, outline=c, width=8)
    d.text((cx, 340), head_, font=F(BLK, 58), fill=FG, anchor='mm')
    d.text((cx, 410), yr, font=F(MED, 38), fill=GOLD, anchor='mm')
    for i, l in enumerate(lines):
        d.text((cx, 510 + i * 72), l, font=F(BLD, 44), fill=FG, anchor='mm')
save(im, 'chart_plans.png')
# timeline
im, d = base("Why Canada stayed Canadian", "1774 – 1930", "")
ev = [(1774, "Quebec Act"), (1775, "Invasion of Canada"), (1783, "Loyalists go north"), (1791, "Upper Canada"), (1812, "War of 1812"),
      (1814, "Treaty of Ghent"), (1846, "Oregon Treaty"), (1867, "Confederation"), (1930, "War Plan Red")]
x0, x1, y = 200, W - 200, 600
d.line([(x0, y), (x1, y)], fill=GREY, width=6)
for i, (yr, t) in enumerate(ev):
    x = x0 + (x1 - x0) * i / (len(ev) - 1); up = i % 2 == 0
    c = RED if yr in (1775, 1812, 1867) else GOLD
    d.ellipse([x - 16, y - 16, x + 16, y + 16], fill=c)
    yy = y - 70 if up else y + 70
    d.text((x, yy), str(yr), font=F(BLK, 50), fill=c, anchor='mm')
    words = t.split(); half = (len(words) + 1) // 2
    lines = [" ".join(words[:half]), " ".join(words[half:])] if len(t) > 14 else [t]
    for k, ln in enumerate(lines):
        d.text((x, (yy - 60 - 40 * (len(lines) - 1 - k)) if up else (yy + 55 + 40 * k)), ln, font=F(MED, 36), fill=FG, anchor='mm')
save(im, 'chart_timeline.png')
