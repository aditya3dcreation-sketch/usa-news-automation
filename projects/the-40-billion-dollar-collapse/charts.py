"""Charts and diagrams for the Do Kwon film (approximate figures, own work)."""
import math
from PIL import Image, ImageDraw, ImageFont
W, H = 1920, 1080
BG, FG, GOLD, BLUE, RED, GREY = (14, 16, 24), (236, 232, 222), (214, 170, 80), (60, 110, 220), (205, 55, 45), (120, 118, 130)
CIN = '/home/user/usa-news-automation/.claude/skills/complete-history-studio/assets/fonts/Cinzel-Variable.ttf'
BLK = '/usr/share/fonts/opentype/inter/InterDisplay-Black.otf'
BLD = '/usr/share/fonts/opentype/inter/Inter-Bold.otf'
MED = '/usr/share/fonts/opentype/inter/InterDisplay-Medium.otf'
F = lambda p, s: ImageFont.truetype(p, s)
OUT = '/home/user/usa-news-automation/projects/the-40-billion-dollar-collapse/film/media/'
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
vbars('chart_luna.png', "The price of one LUNA", "US dollars", ["Early April 2022", "May 13th, 2022"], [119, 0.0001],
      ["almost $120", "a fraction of a cent"], [BLUE, RED], 130, "Approximate, from exchange price data reported in the press.")
vbars('chart_interest.png', "What your savings could earn", "interest per year, 2021", ["A normal US savings account", "Anchor, on UST"], [0.5, 19.5],
      ["under 1%", "about 20%"], [GREY, GOLD], 22, "Approximate. Anchor advertised a yield of up to about 19.5%.")
vbars('chart_value.png', "Terra's coins, LUNA and UST", "total value, billions of US dollars", ["April 2022", "One week in May 2022"], [60, 0.5],
      ["~$60 bn", "almost nothing"], [BLUE, RED], 70, "Approximate. About $40 bn is the figure most often given for the losses.")
vbars('chart_sentence.png', "How many years?", "December 11th, 2025", ["Defence asked", "Prosecutors asked", "The judge gave"], [5, 12, 15],
      ["5", "12", "15 years"], [GREY, BLUE, RED], 17, "United States v. Kwon, Southern District of New York.")
# supply
im, d = base("How many LUNA coins existed?", None, "Approximate, from blockchain data reported in the press.")
for x, lab, num, c in [(W * .27, "Early May 2022", "~350 million", BLUE), (W * .73, "One week later", "6,500,000 million", RED)]:
    d.text((x, 470), num, font=F(BLK, 92 if c == BLUE else 80), fill=c, anchor='mm')
    d.text((x, 590), lab, font=F(BLD, 44), fill=FG, anchor='mm')
d.text((W // 2, 760), "more than six trillion", font=F(MED, 46), fill=GOLD, anchor='mm')
save(im, 'chart_supply.png')
# mechanism
def node(d, xy, r, text, sub, c):
    x, y = xy; d.ellipse([x - r, y - r, x + r, y + r], outline=c, width=10, fill=(24, 28, 40))
    d.text((x, y - (18 if sub else 0)), text, font=F(BLK, 72), fill=FG, anchor='mm')
    if sub: d.text((x, y + 55), sub, font=F(MED, 32), fill=GOLD, anchor='mm')
def arrow(d, a, b, c, w=12, head=34):
    d.line([a, b], fill=c, width=w); ang = math.atan2(b[1] - a[1], b[0] - a[0])
    d.polygon([b, (b[0] - head * math.cos(ang - .45), b[1] - head * math.sin(ang - .45)), (b[0] - head * math.cos(ang + .45), b[1] - head * math.sin(ang + .45))], fill=c)
im, d = base("Kwon's machine", "an 'algorithmic' stablecoin", "Simplified.")
node(d, (560, 560), 190, "1 UST", "meant to be $1", BLUE); node(d, (1360, 560), 190, "$1 of", "LUNA", GOLD)
arrow(d, (780, 500), (1140, 500), FG); arrow(d, (1140, 620), (780, 620), FG)
d.text((960, 455), "swap", font=F(BLD, 36), fill=FG, anchor='mm'); d.text((960, 665), "swap", font=F(BLD, 36), fill=FG, anchor='mm')
d.text((960, 860), "No real dollars in a vault. Only belief.", font=F(MED, 44), fill=GOLD, anchor='mm')
save(im, 'diagram_machine.png')
# death spiral
im, d = base("The death spiral", None, "Simplified.")
cx, cy, R = W // 2, 600, 300
labs = ["People sell UST", "More LUNA is created", "LUNA gets cheaper", "Fear grows"]
pts = [(cx + R * math.cos(a), cy + R * math.sin(a) * .85) for a in [-math.pi / 2, 0, math.pi / 2, math.pi]]
for i in range(4):
    a, b = pts[i], pts[(i + 1) % 4]
    m1 = (a[0] + (b[0] - a[0]) * .28, a[1] + (b[1] - a[1]) * .28); m2 = (a[0] + (b[0] - a[0]) * .72, a[1] + (b[1] - a[1]) * .72)
    arrow(d, m1, m2, RED, 12, 36)
for (x, y), t in zip(pts, labs):
    bb = d.textbbox((x, y), t, font=F(BLK, 50), anchor='mm')
    d.rounded_rectangle([bb[0] - 26, bb[1] - 20, bb[2] + 26, bb[3] + 20], 18, fill=(30, 20, 24), outline=RED, width=5)
    d.text((x, y), t, font=F(BLK, 50), fill=FG, anchor='mm')
save(im, 'diagram_spiral.png')
print('ok')
