"""Charts and diagrams for the USA history part 2 film (approximate figures, own work)."""
import math
from PIL import Image, ImageDraw, ImageFont
W, H = 1920, 1080
BG, FG, GOLD, BLUE, RED, GREY = (14, 16, 24), (236, 232, 222), (214, 170, 80), (60, 110, 220), (205, 55, 45), (120, 118, 130)
CIN = '/home/user/usa-news-automation/.claude/skills/complete-history-studio/assets/fonts/Cinzel-Variable.ttf'
BLK = '/usr/share/fonts/opentype/inter/InterDisplay-Black.otf'
BLD = '/usr/share/fonts/opentype/inter/Inter-Bold.otf'
MED = '/usr/share/fonts/opentype/inter/InterDisplay-Medium.otf'
F = lambda p, s: ImageFont.truetype(p, s)
OUT = '/home/user/usa-news-automation/projects/usa-history-part-2/film/media/'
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



vbars('chart_enslaved.png', "Cotton and slavery", "enslaved people in the United States", ["1790", "1820", "1840", "1860"],
      [0.70, 1.54, 2.49, 3.95], ["~0.7m", "~1.5m", "~2.5m", "~4m"], [GREY, GOLD, RED, RED], 4.3, "US Census, 1790 to 1860.")
vbars('chart_population.png', "A country that kept growing", "people in the United States", ["1790", "1820", "1840", "1860"],
      [3.9, 9.6, 17.1, 31.4], ["3.9m", "9.6m", "17m", "31m"], [GREY, BLUE, GOLD, RED], 34, "US Census, 1790 to 1860.")
vbars('chart_states.png', "Thirteen to thirty-four", "states in the Union", ["1783", "1803", "1821", "1848", "1861"],
      [13, 17, 24, 30, 34], ["13", "17", "24", "30", "34"], [GREY, BLUE, GOLD, GOLD, RED], 38, "Ohio 1803 · Missouri 1821 · Wisconsin 1848 · Kansas, January 1861")
vbars('chart_senate.png', "A Senate split in two", "states in 1819", ["Free states", "Slave states"],
      [11, 11], ["11", "11"], [BLUE, RED], 13, "Missouri would have broken the tie. Maine joined as a free state to keep it even.")
vbars('chart_mexico.png', "What Mexico lost", "Mexico's territory, before and after the war", ["1835", "1853"],
      [100, 45], ["100%", "~45%"], [GOLD, RED], 112, "Approximate. Includes Texas (1836–45), the 1848 cession and the 1853 Gadsden Purchase.")
vbars('chart_louisiana.png', "The deal nobody asked for", "land: what they came to buy, and what they got", ["Asked for", "Got"],
      [1, 828], ["One city · $10m", "828,000 sq mi · $15m"], [BLUE, RED], 900, "Around three cents an acre: the United States doubled in size.")
im, d = base("From sea to shining sea", "1783 – 1861", "")
ev = [(1787, "The Constitution"), (1789, "Washington president"), (1803, "Louisiana Purchase"), (1812, "War with Britain"),
      (1820, "Missouri Compromise"), (1830, "Indian Removal Act"), (1836, "Texas independent"), (1848, "Mexico cedes the West"),
      (1857, "Dred Scott"), (1861, "Fort Sumter")]
x0, x1, y = 200, W - 200, 600
d.line([(x0, y), (x1, y)], fill=GREY, width=6)
for i, (yr, t) in enumerate(ev):
    x = x0 + (x1 - x0) * i / (len(ev) - 1); up = i % 2 == 0
    c = RED if yr in (1803, 1848, 1861) else GOLD
    d.ellipse([x - 16, y - 16, x + 16, y + 16], fill=c)
    yy = y - 70 if up else y + 70
    d.text((x, yy), str(yr), font=F(BLK, 50), fill=c, anchor='mm')
    words = t.split(); half = (len(words) + 1) // 2
    lines = [" ".join(words[:half]), " ".join(words[half:])] if len(t) > 14 else [t]
    for k, ln in enumerate(lines):
        d.text((x, (yy - 60 - 40 * (len(lines) - 1 - k)) if up else (yy + 55 + 40 * k)), ln, font=F(MED, 36), fill=FG, anchor='mm')
save(im, 'chart_timeline.png')
