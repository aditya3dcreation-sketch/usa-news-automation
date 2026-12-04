"""RPM Pixels logo: drawn on a strict low-res pixel grid, then nearest-neighbour upscaled."""
import math, sys, numpy as np
from PIL import Image
sys.path.insert(0, '../quartz_short')
from ui import G

def rgb(h): h = h.lstrip('#'); return np.array([int(h[i:i+2], 16) for i in (0, 2, 4)] + [255], np.uint8)
C = {k: rgb(v) for k, v in dict(
    ink='#06070f', navy0='#070b1c', navy1='#0c1430', navy2='#132044', navy3='#1c2d5a', bezel='#2c3348', bezel2='#46506a',
    rim='#ffd23f', rim2='#d9a637', g1='#2ecc40', g2='#5cff7a', y1='#ffb000', y2='#ffd23f', r1='#e0202c', r2='#ff5a5a',
    white='#ffffff', grey='#8a93a8', hub='#7a87a4', hub2='#c4cee2', yel='#ffd23f', yel2='#fff0a0', yel3='#d99a1a').items()}

def dil(m, r=1):
    o = m.copy()
    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1):
            if abs(dy) + abs(dx) <= r: o |= np.roll(np.roll(m, dy, 0), dx, 1)
    return o

def put(img, m, col, outline=True):
    if outline: img[dil(m) & ~m] = C['ink']
    img[m] = col

def gauge(img, cx, cy, R, needle_deg=32):
    h, w = img.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w]
    dx, dy = xx + 0.5 - cx, cy - (yy + 0.5)
    d = np.hypot(dx, dy); a = np.degrees(np.arctan2(dy, dx))
    upper = dy > -R * 0.42                           # gauge face is a 3/4 circle cut flat at the bottom
    face = (d < R) & upper
    put(img, face, C['rim'])                          # yellow outer rim
    img[face & (d >= R - 2) & (d < R - 1)] = C['rim2']
    img[face & (d < R - 2)] = C['bezel']
    img[face & (d < R - 4)] = C['navy1']
    img[dil(face) & ~face] = C['ink']
    # coloured arc segments: green 200..140, yellow 135..60, red 55..-20 (degrees)
    band = (d >= R * 0.62) & (d < R * 0.80) & face
    aa = np.where(a < -90, a + 360, a)
    for lo, hi, c1, c2 in ((143, 205, 'g1', 'g2'), (62, 137, 'y1', 'y2'), (-25, 56, 'r1', 'r2')):
        seg = band & (aa >= lo) & (aa <= hi)
        img[seg] = C[c1]
        img[seg & (d >= R * 0.72)] = C[c2]              # 2-tone highlight on the outer half
        img[dil(seg) & ~seg & face & ~band] = C['ink']
    # white ticks
    for t in (200, 140, 100, 60, -20):
        r0, r1 = R * 0.56, R * 0.84
        for rr in np.linspace(r0, r1, 40):
            for off in (-0.5, 0.5):
                x = cx + rr * math.cos(math.radians(t)) + off * math.sin(math.radians(t))
                y = cy - rr * math.sin(math.radians(t)) + off * math.cos(math.radians(t))
                img[int(y), int(x)] = C['white']
    # needle: white with dark outline, pointing into the red zone
    na = math.radians(needle_deg)
    nm = np.zeros((h, w), bool)
    for rr in np.linspace(0, R * 0.80, 200):
        x = cx + rr * math.cos(na); y = cy - rr * math.sin(na)
        wdt = max(1.0, R * 0.05 * (1 - rr / R))
        nm |= (np.hypot(xx + 0.5 - x, yy + 0.5 - y) <= wdt)
    put(img, nm, C['white'])
    tip = nm & (d > R * 0.62)
    img[tip] = C['r2']
    hubm = d < R * 0.13
    put(img, hubm, C['hub']); img[hubm & (dx < 0) & (dy > 0)] = C['hub2']
    img[d < R * 0.05] = C['ink']

BOLD_SRC = {
 'R': '#####. ##..## ##..## #####. ##.##. ##..## ##..##',
 'P': '#####. ##..## ##..## #####. ##.... ##.... ##....',
 'M': '##...## ###.### ####### ##.#.## ##...## ##...## ##...##',
 'I': '###### ..##.. ..##.. ..##.. ..##.. ..##.. ######',
 'X': '##..## ##..## .####. ..##.. .####. ##..## ##..##',
 'E': '###### ##.... ##.... #####. ##.... ##.... ######',
 'L': '##.... ##.... ##.... ##.... ##.... ##.... ######',
 'S': '.##### ##.... ##.... .####. ....## ....## #####.',
}
BOLD = {k: np.array([[c == '#' for c in r] for r in v.split()], bool) for k, v in BOLD_SRC.items()}

def glyphs(text, scale, bold=True):
    if bold and all(c in BOLD for c in text):
        m = np.concatenate([np.pad(BOLD[c], ((0, 0), (0, 1))) for c in text], 1)[:, :-1]
        return np.kron(m, np.ones((scale, scale), bool))
    rows = []
    for ch in text:
        g = G.get(ch, G[' '])
        if bold:
            g = np.pad(g, ((0, 0), (0, 1))); g = g | np.roll(g, 1, 1)
        rows.append(np.pad(g, ((0, 0), (0, 1))))
    m = np.concatenate(rows, 1)[:, :-1]
    return np.kron(m, np.ones((scale, scale), bool))

def text(img, s, x, y, scale, col, col_hi=None, shadow=True, bold=True):
    m = glyphs(s, scale, bold); h, w = m.shape
    full = np.zeros(img.shape[:2], bool); full[y:y + h, x:x + w] = m
    if shadow:
        sh = np.roll(np.roll(full, scale, 0), scale, 1)
        img[dil(sh) & ~full] = C['ink']
        img[dil(full) & ~full] = C['ink']
    img[full] = C[col]
    if col_hi:   # lighter top rows, darker bottom rows: chunky 3-tone pixel lettering
        top = np.zeros_like(full); top[y:y + 2 * scale] = True
        bot = np.zeros_like(full); bot[y + 5 * scale:y + h] = True
        img[full & top] = C[col_hi[0]]; img[full & bot] = C[col_hi[1]]
    return w, h

def text_w(s, scale, bold=True): return glyphs(s, scale, bold).shape[1]

def wall(h, w, seed=1):
    yy, xx = np.mgrid[0:h, 0:w]
    bayer = (np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) + .5) / 16
    B = np.tile(bayer, (h // 4 + 1, w // 4 + 1))[:h, :w]
    d = np.hypot((xx - w * 0.5) / w, (yy - h * 0.45) / h)
    I = np.clip(1.0 - d * 1.6, 0, 1)
    lvl = np.clip(np.floor(I * 3 + B), 0, 3).astype(int)
    pal = np.stack([C['navy0'], C['navy1'], C['navy2'], C['navy3']])
    img = pal[lvl]
    holes = ((xx % 8) == 4) & ((yy % 8) == 4)
    img[holes] = C['navy0']
    rng = np.random.default_rng(seed)
    for _ in range(int(h * w / 180)):
        x, y = rng.integers(0, w), rng.integers(0, h)
        img[y, x] = [C['navy3'], C['bezel2'], C['grey'], C['yel']][rng.integers(0, 4) if rng.random() < .9 else 3]
    return img

def gear_mask(h, w, cx, cy, r, n, rot=0):
    yy, xx = np.mgrid[0:h, 0:w]
    dx, dy = xx + .5 - cx, yy + .5 - cy
    d = np.hypot(dx, dy); a = np.arctan2(dy, dx) + rot
    teeth = (np.cos(a * n) > 0.1)
    outer = np.where(teeth, r, r * 0.82)
    m = (d < outer) & (d > r * 0.35)
    spokes = (np.abs(np.sin((a) * 2)) < 0.25) & (d < r * 0.7)
    hole = (d < r * 0.68) & ~spokes & (d > r * 0.2)
    return (m & ~hole) | (d < r * 0.2) & (d > r * 0.08)

def save(img, scale, path):
    Image.fromarray(img).resize((img.shape[1] * scale, img.shape[0] * scale), Image.NEAREST).save(path)

# ---------------- avatar: 100x100 grid -> 800x800 (content kept inside the circle crop)
A = wall(100, 100, 2)
gauge(A, 50, 47, 37)
w = text_w('RPM', 3); text(A, 'RPM', (100 - w) // 2, 60, 3, 'yel', ('yel2', 'yel3'))
save(A, 8, 'rpm_pixels_avatar_800.png')
prev = Image.open('rpm_pixels_avatar_800.png').convert('RGBA')
mask = Image.new('L', prev.size, 0)
from PIL import ImageDraw
ImageDraw.Draw(mask).ellipse((0, 0, 799, 799), fill=255)
circ = Image.new('RGBA', prev.size, (0, 0, 0, 0)); circ.paste(prev, (0, 0), mask); circ.save('preview_avatar_circle.png')

# ---------------- wide logo (transparent): 200x112 grid -> 1600x896
L = np.zeros((112, 200, 4), np.uint8)
gauge(L, 100, 52, 46)
w = text_w('RPM', 4); text(L, 'RPM', (200 - w) // 2, 60, 4, 'yel', ('yel2', 'yel3'))
w = text_w('PIXELS', 2); x0 = (200 - w) // 2; text(L, 'PIXELS', x0, 93, 2, 'white')
for x in (x0 - 18, x0 + w + 6):
    L[99:101, x:x + 12] = C['grey']
save(L, 8, 'rpm_pixels_logo_wide_1600.png')

# ---------------- banner: 320x180 grid -> 2560x1440 (all text inside the 1546x423 safe area)
Bn = wall(180, 320, 5)
for cx, cy, r, n, col in ((18, 30, 26, 12, 'navy3'), (300, 150, 34, 14, 'navy3'), (40, 160, 18, 9, 'navy2'),
                          (290, 26, 16, 8, 'navy2'), (262, 58, 9, 6, 'bezel'), (60, 120, 8, 6, 'bezel')):
    gm = gear_mask(180, 320, cx, cy, r, n, rot=cx * 0.1)
    Bn[gm] = C[col]; Bn[dil(gm) & ~gm] = C['navy0']
gauge(Bn, 116, 90, 26)
text(Bn, 'RPM', 150, 64, 4, 'yel', ('yel2', 'yel3'))
w4 = text_w('RPM', 4); w2 = text_w('PIXELS', 2)
text(Bn, 'PIXELS', 150 + (w4 - w2) // 2, 97, 2, 'white')
save(Bn, 8, 'rpm_pixels_banner_2560x1440.png')
# safe-area check overlay (not for upload)
chk = Bn.copy(); x0, y0 = (320 - 193) // 2, (180 - 53) // 2
chk[y0, x0:x0 + 193] = chk[y0 + 53, x0:x0 + 193] = C['r2']; chk[y0:y0 + 53, x0] = chk[y0:y0 + 53, x0 + 193] = C['r2']
save(chk, 4, 'preview_banner_safearea.png')
