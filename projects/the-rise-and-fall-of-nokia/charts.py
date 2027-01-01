from PIL import Image, ImageDraw, ImageFont
W, H = 1920, 1080
BG, FG, GOLD, BLUE, RED, GREY = (21,18,14), (239,230,210), (214,170,80), (47,111,208), (192,57,43), (120,110,96)
CIN = '/home/user/usa-news-automation/.claude/skills/complete-history-studio/assets/fonts/Cinzel-Variable.ttf'
BLK = '/usr/share/fonts/opentype/inter/InterDisplay-Black.otf'
BLD = '/usr/share/fonts/opentype/inter/Inter-Bold.otf'
MED = '/usr/share/fonts/opentype/inter/InterDisplay-Medium.otf'
F = lambda p, s: ImageFont.truetype(p, s)
def base(title, sub, note):
    im = Image.new('RGB', (W, H), BG); d = ImageDraw.Draw(im)
    f = F(CIN, 76)
    try: f.set_variation_by_axes([800])
    except Exception: pass
    d.text((W//2, 95), title, font=f, fill=FG, anchor='mm')
    if sub: d.text((W//2, 175), sub, font=F(MED, 38), fill=GOLD, anchor='mm')
    d.text((W//2, H-45), note, font=F(MED, 24), fill=GREY, anchor='mm')
    return im, d
def vbars(name, title, sub, labels, vals, texts, cols, vmax, note):
    im, d = base(title, sub, note)
    x0, x1, yb, top = 260, W-260, H-170, 300
    n = len(vals); slot = (x1-x0)/n; bw = slot*.5
    d.line([(x0-40, yb), (x1+40, yb)], fill=GREY, width=3)
    for i,(l,v,t,c) in enumerate(zip(labels, vals, texts, cols)):
        cx = x0 + slot*(i+.5); h = max(6, (yb-top)*v/vmax)
        d.rectangle([cx-bw/2, yb-h, cx+bw/2, yb], fill=c)
        d.text((cx, yb-h-50), t, font=F(BLK, 64), fill=FG, anchor='mm')
        d.text((cx, yb+50), l, font=F(BLD, 40), fill=FG, anchor='mm')
    im.save(name)
vbars('chart_value.png', "What Nokia was worth", "billions of US dollars", ["Peak market value, 2000", "Phone business sold, 2013"], [250, 7.2], ["~$250 bn", "~$7.2 bn"], [BLUE, RED], 260, "Approximate. Sale price EUR 5.44 bn (2013). Peak value from ETLA and press reports.")
vbars('chart_2007.png', "Phones sold in 2007", "millions", ["Nokia", "Apple iPhone"], [437, 1.4], ["more than 400 million", "about 1.4 million"], [BLUE, GREY], 450, "Nokia annual report 2007; Apple results 2007. Approximate.")
vbars('chart_microsoft.png', "Microsoft and Nokia's phones", "billions of US dollars", ["Paid, 2013-2014", "Written off, 2015"], [7.2, 7.6], ["~$7.2 bn", "~$7.6 bn"], [BLUE, RED], 8, "Microsoft filings and press reports. Approximate.")
# Finland horizontal
im, d = base("Finland and Nokia, 2000", "Nokia's share of...", "Approximate. Sources: ETLA (Ali-Yrkko 2010), press reports.")
rows = [("the whole economy (GDP)", 4, GOLD), ("Finland's exports", 20, BLUE), ("the Helsinki stock exchange", 70, BLUE)]
xl, xr = 720, 1700
for i,(l,v,c) in enumerate(rows):
    y = 360 + i*210
    d.text((xl-40, y), l, font=F(BLD, 44), fill=FG, anchor='rm')
    w = (xr-xl)*v/100; d.rectangle([xl, y-50, xl+max(w,8), y+50], fill=c)
    d.text((xl+max(w,8)+30, y), f"~{v}%", font=F(BLK, 72), fill=FG, anchor='lm')
im.save('chart_finland.png')
# share line
im, d = base("Nokia's share of world smartphone sales", "approximate", "Estimates from Gartner/IDC as reported in the press; trackers differ slightly.")
yrs, sh = [2007, 2010, 2013], [50, 33, 3]
X = lambda y: 300 + (y-2007)/6*(W-600); Y = lambda s: (H-200) - s/60*(H-470)
d.line([(240, Y(0)), (W-240, Y(0))], fill=GREY, width=3)
pts = [(X(a), Y(b)) for a,b in zip(yrs, sh)]
d.line(pts, fill=RED, width=14, joint='curve')
for (x,y),a,b in zip(pts, yrs, sh):
    d.ellipse([x-26,y-26,x+26,y+26], fill=FG, outline=RED, width=8)
    d.text((x, y-75), f"~{b}%", font=F(BLK, 68), fill=FG, anchor='mm')
    d.text((x, Y(0)+50), str(a), font=F(BLD, 46), fill=FG, anchor='mm')
im.save('chart_share.png')
print('ok')
