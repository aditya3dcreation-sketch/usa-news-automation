"""Frame renderer for explainer videos: 1920x1080 motion graphics drawn with Pillow.

Each scene type is a function (spec, t, dur, data) -> PIL.Image, where t is seconds
into the scene. Animations finish early in the scene and the frame then holds,
with a slow push-in so the picture never sits completely still.
"""
from __future__ import annotations

import math
from datetime import date
from functools import lru_cache

from PIL import Image, ImageDraw, ImageFont

W, H = 1920, 1080
FPS = 30

BG = (14, 17, 22)
PANEL = (24, 29, 37)
GRID = (40, 46, 56)
TEXT = (240, 242, 245)
MUTED = (139, 148, 158)
RED = (248, 81, 73)
GREEN = (63, 185, 80)
AMBER = (242, 204, 96)
BLUE = (88, 166, 255)
PAPER = (250, 249, 245)
INK = (30, 30, 30)
COLORS = {"white": TEXT, "red": RED, "green": GREEN, "amber": AMBER, "blue": BLUE, "muted": MUTED}

FONT_DIR = "/usr/share/fonts/opentype/inter/"
WEIGHTS = {"regular": "Inter-Regular.otf", "medium": "Inter-Medium.otf", "semibold": "Inter-SemiBold.otf",
           "bold": "Inter-Bold.otf", "extrabold": "Inter-ExtraBold.otf", "black": "Inter-Black.otf"}


@lru_cache(maxsize=256)
def font(weight: str, size: int) -> ImageFont.FreeTypeFont:
    try:
        return ImageFont.truetype(FONT_DIR + WEIGHTS[weight], size)
    except OSError:
        return ImageFont.truetype("DejaVuSans-Bold.ttf" if weight != "regular" else "DejaVuSans.ttf", size)


# ---------------------------------------------------------------- helpers
def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def ease(x):  # ease-out cubic
    x = clamp(x)
    return 1 - (1 - x) ** 3


def mix(c1, c2, a):
    a = clamp(a)
    return tuple(int(c1[i] + (c2[i] - c1[i]) * a) for i in range(3))


def col(name_or_rgb):
    return COLORS.get(name_or_rgb, TEXT) if isinstance(name_or_rgb, str) else name_or_rgb


def wrap(d: ImageDraw.ImageDraw, text: str, f, maxw: int) -> list[str]:
    words, lines, cur = text.split(), [], ""
    for w in words:
        trial = f"{cur} {w}".strip()
        if d.textlength(trial, font=f) <= maxw or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def text_fade(d, xy, s, f, color, a, bg=BG, anchor="la"):
    d.text(xy, s, font=f, fill=mix(bg, color, a), anchor=anchor)


def base(spec: dict, t: float) -> tuple[Image.Image, ImageDraw.ImageDraw]:
    im = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(im)
    a = ease(t / 0.6)
    if spec.get("chapter"):
        text_fade(d, (96, 64), spec["chapter"].upper(), font("bold", 26), AMBER, a)
    if spec.get("source"):
        text_fade(d, (96, H - 56), "Source: " + spec["source"], font("regular", 22), MUTED, a)
    return im, d


def fmt_money_b(v: float) -> str:
    return f"${v:,.1f}B"


# ---------------------------------------------------------------- scene types
def scene_title(spec, t, dur, data):
    """Big statement lines, one after another."""
    im, d = base(spec, t)
    lines = spec["lines"]
    sizes = [ln.get("size", 84) for ln in lines]
    gap = 26
    total = sum(sizes) + gap * (len(lines) - 1)
    y = (H - total) // 2 + spec.get("dy", 0)
    stagger = spec.get("stagger", min(0.9, dur * 0.5 / max(1, len(lines))))
    for i, ln in enumerate(lines):
        f = font(ln.get("w", "extrabold"), sizes[i])
        a = ease((t - i * stagger) / 0.5)
        dy = int((1 - a) * 30)
        text_fade(d, (W // 2, y + dy), ln["t"], f, col(ln.get("c", "white")), a, anchor="ma")
        y += sizes[i] + gap
    return im


def scene_stat(spec, t, dur, data):
    """One huge number with a label above and an explanation below."""
    im, d = base(spec, t)
    a1, a2, a3 = ease(t / 0.5), ease((t - 0.3) / 0.6), ease((t - 0.9) / 0.6)
    if spec.get("kicker"):
        text_fade(d, (W // 2, 270), spec["kicker"], font("semibold", 44), MUTED, a1, anchor="ma")
    scale = 0.85 + 0.15 * a2
    size = int(spec.get("size", 230) * scale)
    text_fade(d, (W // 2, 360 + int((1 - a2) * 40)), spec["value"], font("black", size), col(spec.get("c", "white")),
              a2, anchor="ma")
    if spec.get("label"):
        f = font("medium", 46)
        for i, ln in enumerate(wrap(d, spec["label"], f, 1400)):
            text_fade(d, (W // 2, 660 + i * 62), ln, f, TEXT, a3, anchor="ma")
    return im


def scene_doc(spec, t, dur, data):
    """An SEC form on paper, with the key line highlighted in yellow."""
    im, d = base(spec, t)
    a = ease(t / 0.7)
    pw, ph = 1000, 760
    x0 = (W - pw) // 2
    y0 = (H - ph) // 2 + int((1 - a) * 80) + 10
    d.rounded_rectangle((x0 + 12, y0 + 16, x0 + pw + 12, y0 + ph + 16), 8, fill=mix(BG, (0, 0, 0), a * 0.6))
    d.rounded_rectangle((x0, y0, x0 + pw, y0 + ph), 8, fill=mix(BG, PAPER, a))
    ink = mix(BG, INK, a)
    grey = mix(BG, (110, 110, 110), a)
    px = x0 + 70
    d.text((px, y0 + 60), "UNITED STATES SECURITIES AND EXCHANGE COMMISSION", font=font("medium", 22), fill=grey)
    d.text((px, y0 + 92), "Washington, D.C. 20549", font=font("regular", 22), fill=grey)
    d.text((px, y0 + 170), spec.get("form", "FORM 12b-25"), font=font("extrabold", 60), fill=ink)
    # highlighter sweeps across the key line
    hl_t = ease((t - 0.9) / 0.9)
    f = font("extrabold", 44)
    sub = spec.get("sub", "NOTIFICATION OF LATE FILING")
    tw = d.textlength(sub, font=f)
    if hl_t > 0:
        d.rectangle((px - 10, y0 + 262, px - 10 + (tw + 20) * hl_t, y0 + 322), fill=mix(PAPER, AMBER, a))
    d.text((px, y0 + 266), sub, font=f, fill=ink)
    y = y0 + 380
    for label, val in spec.get("fields", []):
        d.text((px, y), label, font=font("regular", 26), fill=grey)
        d.text((px + 330, y), val, font=font("semibold", 30), fill=ink)
        y += 64
    if spec.get("note"):
        a4 = ease((t - 2.0) / 0.6)
        d.text((px, y0 + ph - 90), spec["note"], font=font("medium", 26), fill=mix(PAPER, (150, 40, 40), a4 * a))
    return im


def _axis_box():
    return 170, 230, W - 170, H - 190  # left, top, right, bottom


def scene_line(spec, t, dur, data):
    """Price line that draws itself left to right, with labelled markers."""
    im, d = base(spec, t)
    rows = [r for r in data[spec.get("series", "price")]["rows"] if spec["from"] <= r[0] <= spec.get("to", "9999")]
    if spec.get("title"):
        text_fade(d, (96, 120), spec["title"], font("extrabold", 54), TEXT, ease(t / 0.5))
    L, T, R, B = _axis_box()
    vals = [r[1] for r in rows]
    lo, hi = min(vals), max(vals)
    pad = (hi - lo) * 0.12 or 1
    lo, hi = (0 if spec.get("zero") else max(0, lo - pad) if lo >= 0 else lo - pad), hi + pad

    def xy(i, v):
        return L + (R - L) * i / (len(rows) - 1), B - (B - T) * (v - lo) / (hi - lo)

    for k in range(5):  # grid + labels
        v = lo + (hi - lo) * k / 4
        y = B - (B - T) * k / 4
        d.line((L, y, R, y), fill=GRID, width=1)
        d.text((L - 20, y), f"${v:,.0f}", font=font("regular", 24), fill=MUTED, anchor="rm")
    first, last = date.fromisoformat(rows[0][0]), date.fromisoformat(rows[-1][0])
    d.text((L, B + 22), first.strftime("%b %Y"), font=font("regular", 24), fill=MUTED)
    d.text((R, B + 22), last.strftime("%b %Y"), font=font("regular", 24), fill=MUTED, anchor="ra")

    draw_until = ease(t / max(1.0, min(dur * 0.55, spec.get("draw", 5.0))))
    n = max(2, int(len(rows) * draw_until))
    pts = [xy(i, rows[i][1]) for i in range(n)]
    split = spec.get("red_from")
    if split:
        k = next((i for i, r in enumerate(rows) if r[0] >= split), len(rows))
        if pts[:k + 1]:
            d.line(pts[:k + 1], fill=TEXT, width=5, joint="curve")
        if len(pts) > k:
            d.line(pts[k:], fill=RED, width=6, joint="curve")
    else:
        d.line(pts, fill=col(spec.get("c", "white")), width=5, joint="curve")

    for m in spec.get("markers", []):
        i = next((j for j, r in enumerate(rows) if r[0] >= m["date"]), len(rows) - 1)
        if i >= n:
            continue
        x, y = xy(i, rows[i][1])
        c = col(m.get("c", "amber"))
        d.ellipse((x - 11, y - 11, x + 11, y + 11), fill=c)
        f = font("bold", 34)
        lbl = m["label"]
        tw = d.textlength(lbl, font=f)
        lx = min(max(x - tw / 2, L), R - tw)
        ly = y - 70 if m.get("pos", "above") == "above" else y + 26
        d.rounded_rectangle((lx - 14, ly - 8, lx + tw + 14, ly + 46), 8, fill=PANEL)
        d.text((lx, ly), lbl, font=f, fill=c)
    return im


def scene_bars(spec, t, dur, data):
    """Bar chart; bars grow in, highlighted bars in colour, values on top.

    spec: labels, values (or pairs of series), unit ('$B'), highlight (indexes), series names.
    """
    im, d = base(spec, t)
    if spec.get("title"):
        text_fade(d, (96, 120), spec["title"], font("extrabold", 54), TEXT, ease(t / 0.5))
    series = spec.get("series") or [{"name": None, "values": spec["values"], "c": spec.get("c", "blue")}]
    labels = spec["labels"]
    L, T, R, B = _axis_box()
    T += 140 if spec.get("callout") else 40
    vmax = max(v for s in series for v in s["values"] if v is not None) * 1.15
    n, k = len(labels), len(series)
    slot = (R - L) / n
    bw = slot * 0.62 / k
    hl = set(spec.get("highlight", []))
    d.line((L, B, R, B), fill=GRID, width=2)
    for i, lab in enumerate(labels):
        grow = ease((t - 0.25 - i * 0.12) / 0.7)
        cx = L + slot * (i + 0.5)
        d.text((cx, B + 20), lab, font=font("medium", 26), fill=MUTED, anchor="ma")
        for j, s in enumerate(series):
            v = s["values"][i]
            if v is None:
                continue
            x0 = cx - (k * bw) / 2 + j * bw + 4
            hgt = (B - T) * (v / vmax) * grow
            c = col(s.get("c", "blue"))
            if k == 1 and hl and i not in hl:
                c = mix(BG, c, 0.45)
            top, bot = sorted((B - hgt, B))
            d.rectangle((x0, top, x0 + bw - 8, max(bot, top + 1)), fill=c)
            if grow > 0.95:
                txt = ("-" if v < 0 else "") + spec.get("fmt", "${:,.1f}B").format(abs(v))
                d.text((x0 + (bw - 8) / 2, min(B, B - hgt) - 12), txt, font=font("bold", 28 if k == 1 else 24),
                       fill=TEXT if (i in hl or not hl or k > 1) else MUTED, anchor="md")
    if k > 1:  # legend
        x = L
        for s in series:
            c = col(s.get("c", "blue"))
            d.rectangle((x, 205, x + 28, 233), fill=c)
            d.text((x + 40, 219), s["name"], font=font("semibold", 30), fill=TEXT, anchor="lm")
            x += 80 + d.textlength(s["name"], font=font("semibold", 30))
    if spec.get("callout"):
        a = ease((t - 2.2) / 0.6)
        f = font("extrabold", 52)
        tw = d.textlength(spec["callout"], font=f)
        x, y = R - tw - 30, T - 120
        d.rounded_rectangle((x - 24, y - 14, x + tw + 24, y + 70), 12, fill=mix(BG, PANEL, a))
        text_fade(d, (x, y), spec["callout"], f, col(spec.get("callout_c", "red")), a, bg=PANEL)
    return im


def scene_headlines(spec, t, dur, data):
    """News headlines slide in as cards, each with its publisher and date."""
    im, d = base(spec, t)
    if spec.get("title"):
        text_fade(d, (96, 120), spec["title"], font("extrabold", 54), TEXT, ease(t / 0.5))
    y = 250
    step = min(1.6, (dur * 0.6) / max(1, len(spec["items"])))
    for i, it in enumerate(spec["items"]):
        a = ease((t - 0.3 - i * step) / 0.5)
        if a <= 0:
            continue
        x = 160 + int((1 - a) * 120)
        f = font("bold", 46)
        lines = wrap(d, it["t"], f, 1480)
        hgt = 60 + 58 * len(lines) + 40
        d.rounded_rectangle((x, y, x + 1600, y + hgt), 14, fill=mix(BG, PANEL, a))
        d.rectangle((x, y, x + 8, y + hgt), fill=mix(BG, RED, a))
        yy = y + 26
        text_fade(d, (x + 50, yy), it["src"], font("semibold", 28), AMBER, a, bg=PANEL)
        yy += 48
        for ln in lines:
            text_fade(d, (x + 50, yy), ln, f, TEXT, a, bg=PANEL)
            yy += 58
        y += hgt + 28
    return im


def scene_table(spec, t, dur, data):
    """Rows appear one by one: used for the valuation scenarios."""
    im, d = base(spec, t)
    if spec.get("title"):
        text_fade(d, (96, 120), spec["title"], font("extrabold", 54), TEXT, ease(t / 0.5))
    cols = spec["columns"]
    widths = spec.get("widths") or [1600 // len(cols)] * len(cols)
    x0, y = 160, 250
    x = x0
    for c, w in zip(cols, widths):
        d.text((x, y), c, font=font("semibold", 30), fill=MUTED)
        x += w
    y += 60
    d.line((x0, y, x0 + sum(widths), y), fill=GRID, width=2)
    times = spec.get("row_times") or [0.6 + i * 1.2 for i in range(len(spec["rows"]))]
    for i, row in enumerate(spec["rows"]):
        a = ease((t - times[i]) / 0.5)
        if a <= 0:
            continue
        y += 20
        x = x0
        rc = col(row.get("c", "white"))
        for j, (cell, w) in enumerate(zip(row["cells"], widths)):
            big = j == spec.get("big_col", -1)
            f = font("black" if big else ("bold" if j == 0 else "medium"), 60 if big else 36)
            text_fade(d, (x, y + (0 if big else 12)), cell, f, rc if (big or j == 0) else TEXT, a)
            x += w
        y += 90
        d.line((x0, y, x0 + sum(widths), y), fill=mix(BG, GRID, a), width=1)
    if spec.get("price_line"):
        a = ease((t - times[-1] - 1.0) / 0.6)
        text_fade(d, (x0, y + 40), spec["price_line"], font("bold", 40), AMBER, a)
    return im


def scene_list(spec, t, dur, data):
    """Numbered takeaways that appear one by one."""
    im, d = base(spec, t)
    if spec.get("title"):
        text_fade(d, (96, 120), spec["title"], font("extrabold", 60), TEXT, ease(t / 0.5))
    y = 300
    times = spec.get("item_times") or [0.5 + i * (dur * 0.45) for i in range(len(spec["items"]))]
    for i, it in enumerate(spec["items"]):
        a = ease((t - times[i]) / 0.5)
        if a <= 0:
            continue
        d.ellipse((160, y, 240, y + 80), fill=mix(BG, AMBER, a))
        d.text((200, y + 40), str(i + 1), font=font("black", 46), fill=BG, anchor="mm")
        f = font("bold", 54)
        text_fade(d, (290, y + 4), it["t"], f, TEXT, a)
        if it.get("sub"):
            f2 = font("regular", 36)
            for k, ln in enumerate(wrap(d, it["sub"], f2, 1400)):
                text_fade(d, (290, y + 80 + k * 48), ln, f2, MUTED, a)
        y += 260
    return im


def scene_split(spec, t, dur, data):
    """Two columns: 'cheap because' vs 'trap because'."""
    im, d = base(spec, t)
    if spec.get("title"):
        text_fade(d, (W // 2, 120), spec["title"], font("extrabold", 60), TEXT, ease(t / 0.5), anchor="ma")
    for side, (key, c, x0) in enumerate((("left", GREEN, 140), ("right", RED, 1000))):
        blk = spec[key]
        a = ease((t - 0.4 - side * spec.get("right_delay", 1.5)) / 0.6)
        d.rounded_rectangle((x0, 250, x0 + 780, 900), 18, fill=mix(BG, PANEL, a))
        d.rectangle((x0, 250, x0 + 780, 258), fill=mix(BG, c, a))
        text_fade(d, (x0 + 50, 290), blk["head"], font("black", 64), c, a, bg=PANEL)
        y = 410
        for item in blk["items"]:
            for ln in wrap(d, item, font("semibold", 40), 680):
                text_fade(d, (x0 + 50, y), ln, font("semibold", 40), TEXT, a, bg=PANEL)
                y += 54
            y += 34
    return im


SCENES = {"title": scene_title, "stat": scene_stat, "doc": scene_doc, "line": scene_line, "bars": scene_bars,
          "headlines": scene_headlines, "table": scene_table, "list": scene_list, "split": scene_split}


def render_frame(spec: dict, t: float, dur: float, data: dict) -> Image.Image:
    im = SCENES[spec["type"]](spec, t, dur, data)
    # slow push-in (about 3% over the scene) so holds never look frozen
    z = 1 + 0.03 * clamp(t / max(dur, 0.1))
    if z > 1.001:
        cw, ch = W / z, H / z
        x0, y0 = (W - cw) / 2, (H - ch) / 2
        im = im.resize((W, H), Image.BILINEAR, box=(x0, y0, x0 + cw, y0 + ch))
    # fade in from black at the very start of the film, fade out at the end
    fade = spec.get("_fade_in", 0) and clamp(t / 0.6) or 1
    fade_out = spec.get("_fade_out", 0) and clamp((dur - t) / 0.8) or 1
    a = min(fade, fade_out)
    if a < 1:
        im = Image.blend(Image.new("RGB", (W, H), (0, 0, 0)), im, a)
    return im


def thumbnail(lines: list[tuple[str, str]], series: list[float], badge: str, out_path: str) -> None:
    """1280x720 thumbnail: light background, black line that crashes in red, 2-line text."""
    w, h = 1280, 720
    im = Image.new("RGB", (w, h), (247, 247, 244))
    d = ImageDraw.Draw(im)
    n = len(series)
    lo, hi = min(series), max(series)
    pts = [(40 + (w - 80) * i / (n - 1), 90 + 300 * (1 - (v - lo) / (hi - lo))) for i, v in enumerate(series)]
    peak = max(range(n), key=lambda i: series[i])
    d.line(pts[:peak + 1], fill=(25, 25, 25), width=7, joint="curve")
    d.line(pts[peak:], fill=(220, 38, 38), width=10, joint="curve")
    ex, ey = pts[-1]
    d.polygon([(ex - 26, ey - 10), (ex + 26, ey - 10), (ex, ey + 34)], fill=(220, 38, 38))
    d.rounded_rectangle((w - 300, 26, w - 30, 126), 14, fill=(220, 38, 38))
    d.text((w - 165, 76), badge, font=font("black", 64), fill=(255, 255, 255), anchor="mm")
    y = 420
    for txt, c in lines:
        f = font("black", 128)
        while d.textlength(txt, font=f) > w - 100:
            f = font("black", f.size - 6)
        d.text((50, y), txt, font=f, fill=(20, 20, 20) if c == "black" else (220, 38, 38))
        y += f.size + 8
    im.save(out_path)
