"""Render the vertical Short: blueprint-style animated diagrams + word-by-word captions.

usage: python render.py <work_dir>   (reads narration.wav + timings.json, writes short.mp4)
"""
import json
import math
import random
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H, FPS = 1080, 1920, 30
work = sys.argv[1]
T = json.load(open(f"{work}/timings.json"))
LINES = T["lines"]
TOTAL = T["total"]

F = "/usr/share/fonts/opentype/inter/"
def font(name, size): return ImageFont.truetype(F + name, size)
CAP = font("InterDisplay-Black.otf", 92)
BIG = font("InterDisplay-Black.otf", 150)
MID = font("InterDisplay-ExtraBold.otf", 64)
LBL = font("Inter-Bold.otf", 34)
SML = font("Inter-Bold.otf", 30)

NAVY = (9, 24, 42)
GRID = (22, 48, 76)
LINE = (120, 200, 255)
WHITE = (245, 248, 252)
CONC = (138, 152, 166)
HOT = (255, 112, 40)
ICE = (150, 225, 255)
RIVER = (60, 150, 230)
YELLOW = (255, 214, 64)
GROUT = (95, 104, 115)
WATER = (28, 86, 150)
GROUND = (64, 52, 42)

def lerp(a, b, t): return a + (b - a) * t
def mix(c1, c2, t): return tuple(int(lerp(x, y, max(0, min(1, t)))) for x, y in zip(c1, c2))
def ease(t): t = max(0, min(1, t)); return 1 - (1 - t) ** 3
def clamp(t): return max(0.0, min(1.0, t))

# ---------- static background ----------
BG = Image.new("RGB", (W, H), NAVY)
d = ImageDraw.Draw(BG)
for x in range(0, W, 54): d.line([(x, 0), (x, H)], fill=GRID, width=1)
for y in range(0, H, 54): d.line([(0, y), (W, y)], fill=GRID, width=1)
vign = Image.new("L", (W, H), 0)
ImageDraw.Draw(vign).ellipse([-300, -200, W + 300, H + 200], fill=255)
vign = vign.filter(ImageFilter.GaussianBlur(220))
BG = Image.composite(BG, Image.new("RGB", (W, H), (4, 10, 20)), vign)

# ---------- dam geometry (cross-section, water on the left) ----------
BASE_Y, TOP_Y = 1110, 430
DAM = [(330, TOP_Y), (410, TOP_Y), (425, 520), (462, 650), (530, 800), (630, 950),
       (760, 1070), (850, BASE_Y), (285, BASE_Y)]
DAM_MASK = Image.new("L", (W, H), 0)
ImageDraw.Draw(DAM_MASK).polygon(DAM, fill=255)
DAM_NP = np.array(DAM_MASK) > 0

BLOCK_W, BLOCK_H = 64, 40
ROWS = list(range(BASE_Y - BLOCK_H, TOP_Y - 1, -BLOCK_H))   # top y of each row, bottom first

def row_span(y):
    """x-extent of the dam at height y (mid-row)."""
    xs = np.where(DAM_NP[min(H - 1, int(y))])[0]
    return (xs[0], xs[-1]) if len(xs) else (0, 0)

BLOCKS = []   # (row_index, x0, y0, x1, y1)
for ri, y0 in enumerate(ROWS):
    a, b = row_span(y0 + BLOCK_H / 2)
    off = (BLOCK_W // 2) * (ri % 2)
    x = 250 - off
    while x < b:
        BLOCKS.append((ri, x, y0, x + BLOCK_W, y0 + BLOCK_H))
        x += BLOCK_W

random.seed(7)
CRACKS = []
for sx in (360, 430, 520, 610, 700):
    pts, x, y = [], sx, BASE_Y - 10
    while y > TOP_Y + 60 and len(pts) < 14:
        pts.append((x, y)); x += random.randint(-28, 28); y -= random.randint(35, 60)
    CRACKS.append(pts)

def dam_layer(fill, inner=None):
    """Return RGBA image of the dam filled with `fill` (colour) and an optional
    callback inner(draw) drawn clipped to the dam."""
    lay = Image.new("RGBA", (W, H), fill + (255,))
    if inner:
        inner(ImageDraw.Draw(lay))
    out = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    out.paste(lay, (0, 0), DAM_MASK)
    return out

def scenery(img, water=True):
    dr = ImageDraw.Draw(img)
    if water:
        dr.rectangle([60, 500, 300, BASE_Y], fill=WATER)
        for i in range(4):
            y = 500 + i * 7
            dr.line([(60, y), (300, y)], fill=mix(WATER, ICE, 0.5 - i * 0.1), width=2)
    dr.rectangle([0, BASE_Y, W, BASE_Y + 70], fill=GROUND)
    dr.line([(0, BASE_Y), (W, BASE_Y)], fill=(110, 92, 76), width=3)

def outline(img):
    ImageDraw.Draw(img).line(DAM + [DAM[0]], fill=LINE, width=5, joint="curve")

def draw_pipes(dr, t, colour, flow=True, filled=False, rows=None):
    """Serpentine cooling pipes through each row, with moving dots for flow."""
    n = len(ROWS) if rows is None else rows
    for ri in range(n):
        y = ROWS[ri] + BLOCK_H / 2
        a, b = row_span(y)
        if b - a < 20: continue
        dr.line([(a + 8, y), (b - 8, y)], fill=GROUT if filled else (40, 60, 80), width=7)
        if filled:
            dr.line([(a + 8, y), (b - 8, y)], fill=(150, 158, 168), width=3)
        elif flow:
            dirn = 1 if ri % 2 == 0 else -1
            span = b - a - 16
            for k in range(0, span, 34):
                x = a + 8 + ((k + dirn * t * 260) % span)
                dr.ellipse([x - 5, y - 5, x + 5, y + 5], fill=colour)

def text_c(dr, xy, s, f, fill, stroke=0, sfill=(0, 0, 0)):
    dr.text(xy, s, font=f, fill=fill, anchor="mm", stroke_width=stroke, stroke_fill=sfill)

def thermo(dr, level, colour):
    x0, y0, x1, y1 = 940, 470, 990, 960
    dr.rounded_rectangle([x0, y0, x1, y1], 25, outline=WHITE, width=4)
    dr.ellipse([x0 - 20, y1 - 30, x1 + 20, y1 + 40], outline=WHITE, width=4, fill=colour)
    top = lerp(y1 - 10, y0 + 12, level)
    dr.rounded_rectangle([x0 + 10, top, x1 - 10, y1], 15, fill=colour)

def snowflake(dr, cx, cy, r, rot):
    for k in range(6):
        a = rot + k * math.pi / 3
        ex, ey = cx + r * math.cos(a), cy + r * math.sin(a)
        dr.line([(cx, cy), (ex, ey)], fill=ICE, width=6)
        for f in (0.55,):
            mx, my = cx + r * f * math.cos(a), cy + r * f * math.sin(a)
            for s in (-1, 1):
                b = a + s * 0.7
                dr.line([(mx, my), (mx + r * 0.3 * math.cos(b), my + r * 0.3 * math.sin(b))], fill=ICE, width=5)

def counter(dr, value, label, y=330, colour=YELLOW):
    text_c(dr, (W // 2, y), value, BIG, colour, stroke=6, sfill=NAVY)
    text_c(dr, (W // 2, y + 105), label, MID, WHITE, stroke=4, sfill=NAVY)

# ---------- scenes ----------
def sc_hook(img, p, t, loop=False):
    scenery(img)
    img.alpha_composite(dam_layer(CONC, lambda dr: draw_pipes(dr, t, ICE, rows=max(1, int(len(ROWS) * ease(p * 1.6))))))
    outline(img)
    dr = ImageDraw.Draw(img)
    miles = int(582 * ease(0.25 + p * 2.2)) if not loop else 582
    counter(dr, f"{miles} MILES", "OF PIPE INSIDE", y=230)

def sc_filled(img, p, t):
    scenery(img)
    n = int(len(ROWS) * ease(p * 1.2))
    def inner(dr):
        draw_pipes(dr, t, ICE)
        for ri in range(n):
            y = ROWS[ri] + BLOCK_H / 2; a, b = row_span(y)
            dr.line([(a + 8, y), (b - 8, y)], fill=GROUT, width=9)
            dr.line([(a + 8, y), (b - 8, y)], fill=(150, 158, 168), width=3)
    img.alpha_composite(dam_layer(CONC, inner)); outline(img)
    counter(ImageDraw.Draw(img), "FILLED", "WITH SOLID CEMENT", y=230, colour=WHITE)

def sc_pour(img, p, t):
    scenery(img, water=False)
    lvl = lerp(BASE_Y, TOP_Y, ease(p))
    def inner(dr):
        dr.rectangle([0, 0, W, lvl], fill=NAVY)
    img.alpha_composite(dam_layer(CONC, inner))
    dr = ImageDraw.Draw(img)
    dr.line(DAM + [DAM[0]], fill=LINE, width=3)   # planned outline
    vol = int(3_250_000 * ease(p))
    counter(dr, f"{vol:,}", "CUBIC YARDS OF CONCRETE", y=230)

def sc_heat(img, p, t):
    scenery(img)
    heat = ease(p)
    img.alpha_composite(dam_layer(mix(CONC, HOT, heat))); outline(img)
    dr = ImageDraw.Draw(img)
    for k in range(5):   # heat shimmer
        x = 560 + k * 70; ph = t * 4 + k
        pts = [(x + 12 * math.sin(ph + j * 0.8), 680 - k * 25 - j * 22) for j in range(7)]
        dr.line(pts, fill=mix(NAVY, HOT, heat), width=5)
    thermo(dr, 0.2 + 0.75 * heat, mix(ICE, HOT, heat))
    text_c(dr, (W // 2, 200), "CEMENT + WATER", MID, WHITE, 4, NAVY)
    text_c(dr, (W // 2, 310), "= HEAT", BIG, HOT, 6, NAVY)

def sc_years(img, p, t):
    scenery(img)
    img.alpha_composite(dam_layer(mix(HOT, CONC, ease(p) * 0.3))); outline(img)
    dr = ImageDraw.Draw(img)
    thermo(dr, 0.95 - 0.15 * ease(p), HOT)
    counter(dr, f"{int(125 * ease(p * 1.3))} YEARS", "TO COOL DOWN", y=230, colour=HOT)

def sc_crack(img, p, t):
    scenery(img)
    img.alpha_composite(dam_layer(mix(HOT, CONC, 0.5))); outline(img)
    dr = ImageDraw.Draw(img)
    g = ease(p * 1.1)
    for c in CRACKS:
        k = max(2, int(len(c) * g))
        dr.line(c[:k], fill=(10, 10, 14), width=9, joint="curve")
        dr.line(c[:k], fill=(255, 80, 70), width=3, joint="curve")
    shake = int(6 * math.sin(t * 50) * g)
    text_c(dr, (W // 2 + shake, 260), "CRACK!", BIG, (255, 80, 70), 6, NAVY)

def sc_blocks(img, p, t):
    scenery(img)
    n = int(len(BLOCKS) * ease(p * 1.1))
    def inner(dr):
        dr.rectangle([0, 0, W, H], fill=NAVY)
        for (ri, x0, y0, x1, y1) in BLOCKS[:n]:
            dr.rectangle([x0 + 3, y0 + 3, x1 - 3, y1 - 3], fill=CONC, outline=(70, 80, 92), width=2)
    img.alpha_composite(dam_layer(NAVY, inner)); outline(img)
    dr = ImageDraw.Draw(img)
    counter(dr, "5-FOOT", "BLOCKS, ONE LIFT AT A TIME", y=230, colour=WHITE)

def blocks_inner(colour, flow_col, t, filled=False, gaps=True):
    def inner(dr):
        for (ri, x0, y0, x1, y1) in BLOCKS:
            dr.rectangle([x0 + 3, y0 + 3, x1 - 3, y1 - 3], fill=colour,
                         outline=(70, 80, 92) if gaps else colour, width=2)
        draw_pipes(dr, t, flow_col, filled=filled)
    return inner

def sc_river(img, p, t):
    scenery(img)
    img.alpha_composite(dam_layer(NAVY, blocks_inner(mix(HOT, CONC, 0.4 + 0.2 * p), RIVER, t))); outline(img)
    dr = ImageDraw.Draw(img)
    text_c(dr, (W // 2, 230), "STAGE 1", MID, LINE, 4, NAVY)
    text_c(dr, (W // 2, 320), "RIVER WATER", BIG, RIVER, 6, NAVY)
    thermo(dr, 0.75 - 0.2 * ease(p), mix(HOT, RIVER, ease(p)))

def sc_ice(img, p, t):
    scenery(img)
    img.alpha_composite(dam_layer(NAVY, blocks_inner(mix(HOT, CONC, 0.6 + 0.3 * p), ICE, t * 1.4))); outline(img)
    dr = ImageDraw.Draw(img)
    snowflake(dr, 900, 560, 70 + 6 * math.sin(t * 3), t * 0.6)
    text_c(dr, (W // 2, 230), f"{int(1000 * ease(p * 1.4)):,} TONS", BIG, ICE, 6, NAVY)
    text_c(dr, (W // 2, 335), "OF ICE A DAY", MID, WHITE, 4, NAVY)

def sc_cooled(img, p, t):
    scenery(img)
    img.alpha_composite(dam_layer(NAVY, blocks_inner(mix(mix(HOT, CONC, 0.9), CONC, p), ICE, t * 1.4))); outline(img)
    dr = ImageDraw.Draw(img)
    thermo(dr, 0.55 - 0.4 * ease(p), mix(HOT, ICE, ease(p)))
    text_c(dr, (W // 2, 260), "COOLED AS", MID, WHITE, 4, NAVY)
    text_c(dr, (W // 2, 350), "THEY BUILT", BIG, ICE, 6, NAVY)

def sc_grout(img, p, t):
    scenery(img)
    g = ease(p * 1.2)
    img.alpha_composite(dam_layer(NAVY, blocks_inner(CONC, ICE, t, filled=g > 0.5, gaps=g < 0.85))); outline(img)
    dr = ImageDraw.Draw(img)
    if g >= 0.85:
        dr.line(DAM + [DAM[0]], fill=YELLOW, width=7)
    text_c(dr, (W // 2, 260), "ONE SOLID", MID, WHITE, 4, NAVY)
    text_c(dr, (W // 2, 350), "WALL", BIG, YELLOW, 6, NAVY)

def sc_loop(img, p, t):
    sc_hook(img, p, t, loop=True)

SCENES = dict(hook=sc_hook, filled=sc_filled, pour=sc_pour, heat=sc_heat, years=sc_years,
              crack=sc_crack, blocks=sc_blocks, river=sc_river, ice=sc_ice, cooled=sc_cooled,
              grout=sc_grout, loop=sc_loop)

# ---------- captions ----------
WORDS = []   # (start, end, word, line_index)
for li, L in enumerate(LINES):
    ws = L["cap"].split()
    weights = [len(w.strip(",.")) + 2 for w in ws]
    tot = sum(weights); t0 = L["start"]; dur = L["end"] - L["start"]
    for w, wt in zip(ws, weights):
        t1 = t0 + dur * wt / tot
        WORDS.append((t0, t1, w, li)); t0 = t1
CHUNKS = []   # groups of <=3 words, broken at punctuation
cur = []
for w in WORDS:
    cur.append(w)
    if len(cur) == 3 or w[2][-1] in ",.?!" or (len(cur) and WORDS.index(w) + 1 < len(WORDS) and WORDS[WORDS.index(w) + 1][3] != w[3]):
        CHUNKS.append(cur); cur = []
if cur: CHUNKS.append(cur)

def draw_caption(img, t):
    ch = next((c for c in CHUNKS if c[0][0] <= t < c[-1][1] + 0.12), None)
    if not ch: return
    dr = ImageDraw.Draw(img)
    words = [w[2].upper() for w in ch]
    widths = [dr.textlength(w, font=CAP) for w in words]
    space = 26
    total = sum(widths) + space * (len(words) - 1)
    lines = [list(range(len(words)))]
    if total > W - 140 and len(words) > 1:
        lines = [list(range(len(words) - 1)), [len(words) - 1]]
    y = 1360 - (len(lines) - 1) * 55
    pop = ease((t - ch[0][0]) / 0.12)
    for ln in lines:
        lw = sum(widths[i] for i in ln) + space * (len(ln) - 1)
        x = (W - lw) / 2
        for i in ln:
            active = ch[i][0] <= t < ch[i][1] + 0.05
            col = YELLOW if active else WHITE
            dy = -6 if active else 0
            dr.text((x, y + dy + (1 - pop) * 20), words[i], font=CAP, fill=col,
                    stroke_width=8, stroke_fill=(0, 0, 0), anchor="ls")
            x += widths[i] + space
        y += 110

# ---------- main loop ----------
import os
def frame(t):
    i, L, nxt = line_at(t)
    p = clamp((t - L["start"]) / max(0.5, nxt - L["start"]))
    img = BG.convert("RGBA")
    SCENES[L["scene"]](img, p, t)
    dr = ImageDraw.Draw(img)
    dr.rectangle([0, 0, int(W * t / TOTAL), 10], fill=YELLOW)   # progress bar
    dr.text((60, 1180), "HOOVER DAM · 1931–1936", font=SML, fill=(150, 180, 210))
    draw_caption(img, t)
    return img.convert("RGB")

def line_at(t):
    for i, L in enumerate(LINES):
        nxt = LINES[i + 1]["start"] if i + 1 < len(LINES) else TOTAL + 1
        if t < nxt: return i, L, nxt
    return len(LINES) - 1, LINES[-1], TOTAL + 1

if os.environ.get("STILLS"):
    for ts in os.environ["STILLS"].split(","):
        frame(float(ts)).resize((540, 960)).save(f"{work}/still_{ts}.png")
    sys.exit()

nframes = int(TOTAL * FPS)
ff = subprocess.Popen([
    "ffmpeg", "-y", "-loglevel", "error",
    "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
    "-i", f"{work}/narration.wav", "-i", f"{work}/music.wav",
    "-filter_complex", "[2:a]volume=0.16[m];[1:a][m]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11[a]",
    "-map", "0:v", "-map", "[a]",
    "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p",
    "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", "-shortest",
    f"{work}/short.mp4"], stdin=subprocess.PIPE)

for f in range(nframes):
    ff.stdin.write(frame(f / FPS).tobytes())
    if f % 300 == 0: print(f"frame {f}/{nframes}", flush=True)
ff.stdin.close(); ff.wait()
print("done", ff.returncode)
