"""Charts and diagrams for the Poland-Lithuania film (approximate figures, own work)."""
import math
from PIL import Image, ImageDraw, ImageFont
W, H = 1920, 1080
BG, FG, GOLD, BLUE, RED, GREY = (14, 16, 24), (236, 232, 222), (214, 170, 80), (60, 110, 220), (205, 55, 45), (120, 118, 130)
CIN = '/home/user/usa-news-automation/.claude/skills/complete-history-studio/assets/fonts/Cinzel-Variable.ttf'
BLK = '/usr/share/fonts/opentype/inter/InterDisplay-Black.otf'
BLD = '/usr/share/fonts/opentype/inter/Inter-Bold.otf'
MED = '/usr/share/fonts/opentype/inter/InterDisplay-Medium.otf'
F = lambda p, s: ImageFont.truetype(p, s)
OUT = '/home/user/usa-news-automation/projects/poland-lithuania/film/media/'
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

# size around 1619 (approximate, thousand km2)
vbars('chart_size.png', 'Bigger than its rivals', 'area around 1619, thousand km²',
      ['Commonwealth', 'Spain', 'France', 'England'], [990, 500, 460, 130], ['~990k', '~500k', '~460k', '~130k'],
      [RED, GREY, BLUE, GREY], 990, 'Approximate. Spain without Portugal; France and England without colonies. Russia, larger still, is left out.')
# armies
vbars('chart_armies.png', 'A giant without an army', 'soldiers allowed by law vs Prussia',
      ['Commonwealth (1717 limit)', 'Prussia (1786)'], [24, 190], ['24,000', '~190,000'], [RED, BLUE], 190,
      'Approximate. Prussia had about a third of the Commonwealth\'s land.')
# partitions
vbars('chart_partitions.png', 'Three bites', 'land left, thousand km²',
      ['before 1772', 'after 1772', 'after 1793', 'after 1795'], [733, 522, 215, 0], ['733k', '522k', '215k', '0'], [RED, RED, RED, GREY], 733,
      'Approximate (Lukowski, The Partitions of Poland).')
