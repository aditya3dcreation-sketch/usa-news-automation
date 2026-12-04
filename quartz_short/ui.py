"""Pixel-font UI drawn at base resolution (270x480) so it stays on the same chunky pixel grid."""
import math
import numpy as np
from engine import W, H, hexrgb

G = {}
_FONT = """
A .###. #...# #...# ##### #...# #...# #...#
B ####. #...# #...# ####. #...# #...# ####.
C .###. #...# #.... #.... #.... #...# .###.
D ####. #...# #...# #...# #...# #...# ####.
E ##### #.... #.... ####. #.... #.... #####
F ##### #.... #.... ####. #.... #.... #....
G .###. #...# #.... #.### #...# #...# .####
H #...# #...# #...# ##### #...# #...# #...#
I .###. ..#.. ..#.. ..#.. ..#.. ..#.. .###.
J ..### ...#. ...#. ...#. ...#. #..#. .##..
K #...# #..#. #.#.. ##... #.#.. #..#. #...#
L #.... #.... #.... #.... #.... #.... #####
M #...# ##.## #.#.# #.#.# #...# #...# #...#
N #...# #...# ##..# #.#.# #..## #...# #...#
O .###. #...# #...# #...# #...# #...# .###.
P ####. #...# #...# ####. #.... #.... #....
Q .###. #...# #...# #...# #.#.# #..#. .##.#
R ####. #...# #...# ####. #.#.. #..#. #...#
S .#### #.... #.... .###. ....# ....# ####.
T ##### ..#.. ..#.. ..#.. ..#.. ..#.. ..#..
U #...# #...# #...# #...# #...# #...# .###.
V #...# #...# #...# #...# #...# .#.#. ..#..
W #...# #...# #...# #.#.# #.#.# #.#.# .#.#.
X #...# #...# .#.#. ..#.. .#.#. #...# #...#
Y #...# #...# .#.#. ..#.. ..#.. ..#.. ..#..
Z ##### ....# ...#. ..#.. .#... #.... #####
0 .###. #...# #..## #.#.# ##..# #...# .###.
1 ..#.. .##.. ..#.. ..#.. ..#.. ..#.. .###.
2 .###. #...# ....# ...#. ..#.. .#... #####
3 ##### ...#. ..#.. ...#. ....# #...# .###.
4 ...#. ..##. .#.#. #..#. ##### ...#. ...#.
5 ##### #.... ####. ....# ....# #...# .###.
6 ..##. .#... #.... ####. #...# #...# .###.
7 ##### ....# ...#. ..#.. .#... .#... .#...
8 .###. #...# #...# .###. #...# #...# .###.
9 .###. #...# #...# .#### ....# ...#. .##..
, ..... ..... ..... ..... ..... ..#.. .#...
. ..... ..... ..... ..... ..... ..... ..#..
? .###. #...# ....# ...#. ..#.. ..... ..#..
! ..#.. ..#.. ..#.. ..#.. ..#.. ..... ..#..
: ..... ..#.. ..... ..... ..... ..#.. .....
/ ....# ....# ...#. ..#.. .#... #.... #....
= ..... ..... ##### ..... ##### ..... .....
- ..... ..... ..... ##### ..... ..... .....
~ ..... ..... .#... #.#.# ...#. ..... .....
' ..#.. ..#.. .#... ..... ..... ..... .....
x ..... ..... #...# .#.#. ..#.. .#.#. #...#
& .##.. #..#. #.#.. .#... #.#.# #..#. .##.#
+ ..... ..#.. ..#.. ##### ..#.. ..#.. .....
@ .###. #...# #.### #.#.# #.### #.... .####
"""
for line in _FONT.strip().splitlines():
    ch, *rows = line.split()
    G[ch] = np.array([[c == '#' for c in r] for r in rows], bool)
G[' '] = np.zeros((7, 5), bool)

WHITE = np.array(hexrgb('#ffffff'), np.uint8)
YELLOW = np.array(hexrgb('#ffd23f'), np.uint8)
BLACK = np.array(hexrgb('#000000'), np.uint8)
GREEN = np.array(hexrgb('#5cff7a'), np.uint8)
REDC = np.array(hexrgb('#ff4a5a'), np.uint8)
GREY = np.array(hexrgb('#8a93a8'), np.uint8)
NAVY = np.array(hexrgb('#0c1430'), np.uint8)

ADV = 6


def parse(markup):
    """'*word*' -> yellow. returns list of (char, yellow?)"""
    out = []; y = False
    for c in markup:
        if c == '*':
            y = not y; continue
        out.append((c, y))
    return out


def text_width(s, scale):
    n = len([c for c in s if c != '*'])
    return max(0, n * ADV * scale - scale)


def draw_text(img, x, y, markup, scale=1, color=WHITE, hi=YELLOW, nchars=None, shadow=True):
    chars = parse(markup)
    if nchars is not None:
        chars = chars[:nchars]
    mask = np.zeros(img.shape[:2], bool); cols = np.zeros(img.shape, np.uint8)
    cx = x
    for c, yel in chars:
        g = G.get(c, G[' '])
        gg = np.kron(g, np.ones((scale, scale), bool))
        h, w = gg.shape
        y0, x0 = y, cx
        ys = slice(max(y0, 0), min(y0 + h, H)); xs = slice(max(x0, 0), min(x0 + w, W))
        sub = gg[ys.start - y0:ys.stop - y0, xs.start - x0:xs.stop - x0]
        mask[ys, xs] |= sub
        cols[ys, xs][sub] = hi if yel else color
        cx += ADV * scale
    if shadow:
        sh = np.zeros_like(mask)
        for dy in (-1, 0, 1, 2):
            for dx in (-1, 0, 1, 2):
                sh |= np.roll(np.roll(mask, dy, 0), dx, 1)
        img[sh & ~mask] = BLACK
    img[mask] = cols[mask]
    return img


def panel(img, x0, y0, x1, y1, border=WHITE, fill=BLACK, bw=2):
    img[y0:y1, x0:x1] = border
    img[y0 + bw:y1 - bw, x0 + bw:x1 - bw] = fill
    # 1px dark outline outside for pop
    img[max(y0 - 1, 0), x0:x1] = BLACK; img[min(y1, H - 1), x0:x1] = BLACK
    img[y0:y1, max(x0 - 1, 0)] = BLACK; img[y0:y1, min(x1, W - 1)] = BLACK


def wrap(markup, maxc):
    words = markup.split(' '); lines = []; cur = ''
    for w in words:
        cand = (cur + ' ' + w).strip()
        if len(cand.replace('*', '')) <= maxc:
            cur = cand
        else:
            lines.append(cur); cur = w
    lines.append(cur)
    # carry highlight state across lines
    fixed = []; open_ = False
    for ln in lines:
        s = ('*' if open_ else '') + ln
        if s.count('*') % 2 == 1:
            s += '*'; open_ = True
        else:
            open_ = False
        fixed.append(s)
    return fixed


def caption(img, markup, age):
    lines = wrap(markup, 20)
    scale = 2; lh = 7 * scale + 5
    total = len(markup.replace('*', ''))
    n = int(age * 70) + 1
    h = len(lines) * lh + 10
    panel(img, 4, 26, W - 4, 26 + h)
    y = 26 + 8; shown = 0
    for ln in lines:
        L = len(ln.replace('*', ''))
        k = max(0, min(L, n - shown))
        tw = text_width(ln, scale)
        draw_text(img, (W - tw) // 2, y, ln, scale, nchars=k, shadow=False)
        shown += L + 1; y += lh
    return img


def nice_ratio(v):
    r = 1.0 / v
    if r < 1.05:
        return None
    mag = 10 ** math.floor(math.log10(r)); r = round(r / mag * 10) / 10 * mag
    r = int(round(r))
    return r


def fmt_int(n):
    return f"{n:,}"


def speed_tag(img, v, t):
    r = nice_ratio(v)
    if r is None:
        txt, col = 'REAL SPEED', GREEN
    else:
        txt, col = f'SLOW-MO 1/{fmt_int(r)}', REDC
    w = text_width(txt, 1) + 14
    panel(img, 4, 6, 4 + w, 20, border=col, bw=1)
    blink = (int(t * 2) % 2 == 0) or r is None
    if blink:
        img[11:15, 8:12] = col
    draw_text(img, 15, 10, txt, 1, color=col, shadow=False)


STEP_WORD = {1: 'ZAP', 2: 'COUNT', 3: 'TICK'}


def step_label(img, n, age):
    x0, y0, x1, y1 = 6, 392, 76, 458
    panel(img, x0, y0, x1, y1)
    draw_text(img, x0 + 7, y0 + 6, 'STEP', 1, color=GREY, shadow=False)
    # pips
    for i in range(3):
        px = x0 + 40 + i * 9
        img[y0 + 6:y0 + 13, px:px + 6] = YELLOW if i + 1 == n else (WHITE if i + 1 < n else np.array(hexrgb('#2c3348'), np.uint8))
    pop = 1 if age > 0.12 else 0
    s = 4
    dg = str(n); tw = text_width(dg, s)
    draw_text(img, x0 + 8, y0 + 18 - (1 - pop) * 3, dg, s, color=YELLOW, shadow=False)
    draw_text(img, x0 + 34, y0 + 30, STEP_WORD[n], 1, shadow=False) if len(STEP_WORD[n]) <= 5 else None


def gauge(img, hz):
    x0, y0, x1, y1 = 170, 384, 264, 458
    panel(img, x0, y0, x1, y1)
    draw_text(img, x0 + 8, y0 + 6, 'CRYSTAL', 1, color=GREY, shadow=False)
    cx, cy, R = (x0 + x1) // 2, y0 + 50, 30
    # dial arc + decade ticks (log scale 1 Hz .. 100 kHz)
    yy, xx = np.mgrid[y0 + 14:cy + 1, x0 + 4:x1 - 4]
    d = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2)
    ang = np.arctan2(cy - yy, xx - cx)
    zone = np.clip(1 - ang / math.pi, 0, 1)  # 0 at left ->1 at right
    ring = (d >= R - 4) & (d < R) & (yy <= cy)
    cols = np.where((zone < 0.4)[..., None], np.array(hexrgb('#3a6ae0'), np.uint8),
                    np.where((zone < 0.75)[..., None], np.array(hexrgb('#ffd23f'), np.uint8), np.array(hexrgb('#ff4a5a'), np.uint8)))
    sub = img[y0 + 14:cy + 1, x0 + 4:x1 - 4]
    sub[ring] = cols[ring]
    for dec in range(6):
        a = math.pi * (1 - dec / 5)
        for rr in range(R - 8, R - 4):
            px = int(round(cx + rr * math.cos(a))); py = int(round(cy - rr * math.sin(a)))
            img[py, px] = WHITE
    lv = min(max(math.log10(max(hz, 1)) / 5.0, 0), 1)
    a = math.pi * (1 - lv)
    for rr in np.linspace(0, R - 6, 40):
        px = int(round(cx + rr * math.cos(a))); py = int(round(cy - rr * math.sin(a)))
        img[py:py + 2, px:px + 2] = WHITE
    img[cy - 2:cy + 2, cx - 2:cx + 2] = REDC
    if hz >= 100:
        txt = fmt_int(int(round(hz)))
    elif hz >= 10:
        txt = f'{hz:.0f}'
    else:
        txt = f'{hz:.1f}'
    txt += ' HZ'
    tw = text_width(txt, 1)
    draw_text(img, cx - tw // 2, cy + 6, txt, 1, color=YELLOW, shadow=False)
    draw_text(img, x0 + 8, cy - 2, '1', 1, color=GREY, shadow=False)
    draw_text(img, x1 - 26, cy - 2, '100K', 1, color=GREY, shadow=False) if False else None


def title_card(img, age):
    x0, y0, x1, y1 = 4, 30, W - 4, 172
    if age < 0.0:
        return
    panel(img, x0, y0, x1, y1, bw=3)
    lines = [('HOW DOES A', 3, WHITE), ('QUARTZ WATCH', 3, YELLOW), ('WORK?', 3, WHITE)]
    y = y0 + 10
    for i, (s, sc, col) in enumerate(lines):
        if age < 0.12 * i:
            break
        tw = text_width(s, sc)
        draw_text(img, (W - tw) // 2, y, s, sc, color=col)
        y += 7 * sc + 5
    if age > 0.6:
        img[y + 2:y + 4, 20:W - 20] = GREY
        y += 10
        for s in ('ITS CRYSTAL WIGGLES', '*32,768x* A SECOND'):
            tw = text_width(s, 2)
            draw_text(img, (W - tw) // 2, y, s, 2)
            y += 19


def final_card(img, age):
    x0, y0, x1, y1 = 4, 84, W - 4, 214
    panel(img, x0, y0, x1, y1, bw=3)
    y = y0 + 10
    s = '32,768'
    sc = 5 if age > 0.1 else 4
    tw = text_width(s, sc); draw_text(img, (W - tw) // 2, y, s, sc, color=YELLOW); y += 7 * 5 + 8
    if age > 0.35:
        for s in ('WIGGLES = 1 TICK', ):
            tw = text_width(s, 2); draw_text(img, (W - tw) // 2, y, s, 2); y += 20
    if age > 1.1:
        img[y + 1:y + 3, 20:W - 20] = GREY; y += 9
        for s in ('OFF BY ONLY *~15 SEC*', 'A MONTH!'):
            tw = text_width(s, 2); draw_text(img, (W - tw) // 2, y, s, 2); y += 19


# caption/step schedule: (t0, t1, markup, step)
CAPTIONS = [
    (3.5, 7.0, "LET'S *SLOW DOWN* TIME...", None),
    (7.0, 10.5, 'BATTERY POWER *ZAPS* THE QUARTZ', 1),
    (10.5, 14.0, 'QUARTZ *BENDS* AND RINGS LIKE A BELL', 1),
    (14.0, 17.5, 'THE CHIP *COUNTS* EVERY WIGGLE', 2),
    (17.5, 21.0, 'AT *32,768* IT ZAPS THE MOTOR', 3),
    (21.0, 25.0, 'MAGNET FLIPS: *1 TICK* EVERY SECOND', 3),
    (25.0, 30.0, 'BACK TO *REAL SPEED*', None),
]


def overlay(img, t, v):
    speed_tag(img, v, t)
    if t < 3.5:
        title_card(img, t - 0.1)
    for t0, t1, cap, step in CAPTIONS:
        if t0 <= t < t1:
            caption(img, cap, t - t0)
            if step:
                first = min(c[0] for c in CAPTIONS if c[3] == step)
                step_label(img, step, t - first)
    if t >= 25.6:
        final_card(img, t - 25.6)
    gauge(img, 32768.0 * v)
    watermark(img)
    return img


# ---------------------------------------------------------------- channel watermark (every Short)
WM_TEXT = '@RPM*PIXELS*'


def watermark(img):
    """@RPMPixels mark top-right, on the same pixel grid: mini gauge icon + handle. Always drawn last."""
    tw = text_width(WM_TEXT, 1)
    x1 = W - 5; x0 = x1 - tw - 19; y0, y1 = 6, 20
    panel(img, x0, y0, x1, y1, border=np.array(hexrgb('#ffd23f'), np.uint8), bw=1)
    # mini gauge: 9px half-dial, green/yellow/red pixels + white needle into the red
    cx, cy = x0 + 7, y0 + 11
    for (dx, dy), col in (((-4, 0), '#5cff7a'), ((-4, -1), '#5cff7a'), ((-3, -2), '#5cff7a'), ((-2, -3), '#ffd23f'),
                          ((-1, -4), '#ffd23f'), ((0, -4), '#ffd23f'), ((1, -4), '#ffd23f'), ((2, -3), '#ff4a5a'),
                          ((3, -2), '#ff4a5a'), ((4, -1), '#ff4a5a'), ((4, 0), '#ff4a5a')):
        img[cy + dy, cx + dx] = hexrgb(col)
    for dx, dy in ((0, 0), (1, -1), (2, -1), (3, -2)):
        img[cy + dy, cx + dx] = WHITE
    # '@' and 'RPM' white, 'PIXELS' yellow (matches the logo)
    draw_text(img, x0 + 15, y0 + 4, WM_TEXT, 1, color=WHITE, hi=YELLOW, shadow=False)
