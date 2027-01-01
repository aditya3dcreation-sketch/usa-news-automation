"""Charts and diagrams for the USA history part 3 film (approximate figures, own work)."""
import math
from PIL import Image, ImageDraw, ImageFont
W, H = 1920, 1080
BG, FG, GOLD, BLUE, RED, GREY = (14, 16, 24), (236, 232, 222), (214, 170, 80), (60, 110, 220), (205, 55, 45), (120, 118, 130)
CIN = '/home/user/usa-news-automation/.claude/skills/complete-history-studio/assets/fonts/Cinzel-Variable.ttf'
BLK = '/usr/share/fonts/opentype/inter/InterDisplay-Black.otf'
BLD = '/usr/share/fonts/opentype/inter/Inter-Bold.otf'
MED = '/usr/share/fonts/opentype/inter/InterDisplay-Medium.otf'
F = lambda p, s: ImageFont.truetype(p, s)
OUT = '/home/user/usa-news-automation/projects/usa-history-part-3/film/media/'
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




def hbars(name, title, sub, rows, note):
    im, d = base(title, sub, note)
    y0, gap, x0, x1 = 330, 150, 620, W - 260
    vmax = max(v for _, v, _, _ in rows)
    for i, (l, v, t, c) in enumerate(rows):
        y = y0 + gap * i; w = max(8, (x1 - x0) * v / vmax)
        d.text((x0 - 40, y), l, font=F(BLD, 44), fill=FG, anchor='rm')
        d.rectangle([x0, y - 40, x0 + w, y + 40], fill=c)
        d.text((x0 + w + 30, y), t, font=F(BLK, 52), fill=FG, anchor='lm')
    save(im, name)
def grouped(name, title, sub, groups, note):
    im, d = base(title, sub, note)
    x0, x1, yb, top = 260, W - 260, H - 190, 400
    slot = (x1 - x0) / len(groups); bw = slot * .28
    d.line([(x0 - 40, yb), (x1 + 40, yb)], fill=GREY, width=3)
    for i, (l, a, b, ta, tb) in enumerate(groups):
        cx = x0 + slot * (i + .5); m = max(a, b)
        for k, (v, t, c) in enumerate(((a, ta, BLUE), (b, tb, GREY))):
            x = cx + (k - .5) * (bw + 24); h = (yb - top) * v / m
            d.rectangle([x - bw / 2, yb - h, x + bw / 2, yb], fill=c)
            d.text((x, yb - h - 42), t, font=F(BLK, 48), fill=FG, anchor='mm')
        d.text((cx, yb + 50), l, font=F(BLD, 40), fill=FG, anchor='mm')
    d.rectangle([W // 2 - 330, 228, W // 2 - 300, 258], fill=BLUE); d.text((W // 2 - 285, 243), "Union", font=F(BLD, 34), fill=FG, anchor='lm')
    d.rectangle([W // 2 + 60, 228, W // 2 + 90, 258], fill=GREY); d.text((W // 2 + 105, 243), "Confederacy", font=F(BLD, 34), fill=FG, anchor='lm')
    save(im, name)
grouped('chart_sides.png', "North against South", "1861, approximate",
        [("People", 22, 9, "22m", "9m"), ("Factories", 110, 18, "110,000", "18,000"), ("Railroads (miles)", 22, 9, "22,000", "9,000")],
        "The Confederacy's 9 million included about 3.5 million enslaved people. US Census 1860; approximate.")
vbars('chart_deaths.png', "America's deadliest war", "American military deaths, approximate", ["Civil War", "World War II", "World War I", "Vietnam"],
      [620, 405, 117, 58], ["620,000+", "405,000", "117,000", "58,000"], [RED, GREY, GREY, GREY], 700,
      "Civil War: about 620,000 in the traditional count; newer estimates reach 750,000 (Hacker, 2011).")
vbars('chart_usct.png', "They fought for their own freedom", "Black soldiers in the Union army", ["1862", "1863", "1864", "1865"],
      [3, 50, 110, 179], ["few", "~50,000", "~110,000", "~179,000"], [GREY, GOLD, GOLD, RED], 200,
      "About one in ten Union soldiers by 1865. Another 19,000 served in the navy. Approximate.")
vbars('chart_1876.png', "Decided by one vote", "the electoral count, 1877", ["Hayes", "Tilden"],
      [185, 184], ["185", "184"], [RED, BLUE], 200, "Twenty disputed votes, all given to Hayes by an 8 to 7 commission.")
im, d = base("Rebuilding a nation", "1861 – 1877", "")
ev = [(1861, "Fort Sumter"), (1862, "Antietam"), (1863, "Emancipation, Gettysburg"), (1864, "Atlanta falls"),
      (1865, "Appomattox, Lincoln killed"), (1866, "Civil Rights Act"), (1868, "14th Amendment"), (1870, "15th Amendment"),
      (1873, "Colfax, the Panic"), (1877, "Troops withdrawn")]
x0, x1, y = 200, W - 200, 600
d.line([(x0, y), (x1, y)], fill=GREY, width=6)
for i, (yr, t) in enumerate(ev):
    x = x0 + (x1 - x0) * i / (len(ev) - 1); up = i % 2 == 0
    c = RED if yr in (1861, 1865, 1877) else GOLD
    d.ellipse([x - 16, y - 16, x + 16, y + 16], fill=c)
    yy = y - 70 if up else y + 70
    d.text((x, yy), str(yr), font=F(BLK, 50), fill=c, anchor='mm')
    words = t.replace(",", "").split() if False else t.split(); half = (len(words) + 1) // 2
    lines = [" ".join(words[:half]), " ".join(words[half:])] if len(t) > 14 else [t]
    for k, ln in enumerate(lines):
        d.text((x, (yy - 60 - 40 * (len(lines) - 1 - k)) if up else (yy + 55 + 40 * k)), ln, font=F(MED, 36), fill=FG, anchor='mm')
save(im, 'chart_timeline.png')
