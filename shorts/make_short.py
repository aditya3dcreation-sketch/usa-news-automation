"""Render a vertical (9:16) animated news Short from a story JSON file.

    python shorts/make_short.py shorts/stories/hot_coffee.json
    python shorts/make_short.py story.json --voice voice.mp3   # mix in a voiceover

Everything on screen is drawn by code (no third-party footage): a fixed headline
box, animated scene graphics, word-by-word glowing captions, punch-in transitions
and generated sound effects. Captions are timed at `words_per_sec`; when you add a
voiceover, set that value to match the narration speed.
"""

from __future__ import annotations

import argparse
import json
import math
import random
import subprocess
import sys
import wave
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H, FPS = 1080, 1920, 30
SR = 44100
FONT_DIR = Path("/usr/share/fonts/opentype/inter")
EMOJI_FONT = "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf"
GREEN, RED, YELLOW, WHITE = (57, 255, 20), (255, 45, 45), (255, 214, 10), (255, 255, 255)
GAP = 0.25  # pause between scenes, seconds


# ---------------------------------------------------------------- helpers
@lru_cache(maxsize=None)
def font(weight: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(FONT_DIR / f"Inter-{weight}.otf"), size)


@lru_cache(maxsize=None)
def emoji_img(ch: str, size: int) -> Image.Image:
    f = ImageFont.truetype(EMOJI_FONT, 109)
    im = Image.new("RGBA", (160, 160), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((80, 80), ch, font=f, embedded_color=True, anchor="mm")
    im = im.crop(im.getbbox())
    return im.resize((size, int(size * im.height / im.width)), Image.LANCZOS)


@lru_cache(maxsize=None)
def text_img(text: str, weight: str, size: int, fill=WHITE, glow=None, stroke=0) -> Image.Image:
    f = font(weight, size)
    pad = 60 if glow else stroke + 4
    l, t, r, b = ImageDraw.Draw(Image.new("L", (1, 1))).textbbox((0, 0), text, font=f, stroke_width=stroke)
    im = Image.new("RGBA", (r - l + 2 * pad, b - t + 2 * pad), (0, 0, 0, 0))
    pos = (pad - l, pad - t)
    if glow:
        g = Image.new("RGBA", im.size, (0, 0, 0, 0))
        ImageDraw.Draw(g).text(pos, text, font=f, fill=glow + (255,), stroke_width=stroke + 6, stroke_fill=glow + (255,))
        g = g.filter(ImageFilter.GaussianBlur(18))
        im = Image.alpha_composite(im, g)
        im = Image.alpha_composite(im, g)
    ImageDraw.Draw(im).text(pos, text, font=f, fill=fill, stroke_width=stroke, stroke_fill=(0, 0, 0))
    return im


def paste(frame: Image.Image, im: Image.Image, cx: float, cy: float, scale: float = 1.0, alpha: float = 1.0):
    if scale <= 0.01 or alpha <= 0.01:
        return
    if abs(scale - 1) > 0.01:
        im = im.resize((max(1, int(im.width * scale)), max(1, int(im.height * scale))), Image.BILINEAR)
    if alpha < 0.99:
        im = im.copy()
        im.putalpha(im.getchannel("A").point(lambda a: int(a * alpha)))
    frame.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))


def fit(im: Image.Image, max_w: int = W - 80) -> Image.Image:
    """Shrink an image to max_w wide (glow padding counts), keeping aspect ratio."""
    if im.width <= max_w:
        return im
    return im.resize((max_w, int(im.height * max_w / im.width)), Image.LANCZOS)


def clamp(x, lo=0.0, hi=1.0):
    return max(lo, min(hi, x))


def ease_out(x):
    return 1 - (1 - clamp(x)) ** 3


def ease_back(x):
    x = clamp(x)
    c = 1.70158
    return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2


def pop(t, start, dur=0.35):
    return ease_back((t - start) / dur) if t >= start else 0.0


def fmt(value: float, kind: str) -> str:
    v = int(round(value))
    return f"${v:,}" if kind == "money" else (f"{v:,}" if kind == "comma" else str(v))


# ---------------------------------------------------------------- background
def make_background() -> Image.Image:
    y = np.linspace(0, 1, H)[:, None]
    x = np.linspace(-1, 1, W)[None, :]
    top, bottom = np.array([18, 22, 48]), np.array([4, 4, 10])
    base = top * (1 - y[..., None]) + bottom * y[..., None]
    vignette = 1 - 0.55 * np.clip(x**2 + (y - 0.45) ** 2 * 1.5, 0, 1)
    img = (base * vignette[..., None]).astype(np.uint8)
    bg = Image.fromarray(np.broadcast_to(img, (H, W, 3)).copy()).convert("RGBA")
    d = ImageDraw.Draw(bg)
    for gx in range(0, W, 90):
        d.line([(gx, 0), (gx, H)], fill=(255, 255, 255, 10))
    for gy in range(0, H, 90):
        d.line([(0, gy), (W, gy)], fill=(255, 255, 255, 10))
    return bg


def headline_img(parts: list[dict]) -> Image.Image:
    f = font("ExtraBold", 46)
    lines: list[tuple[str, tuple]] = []
    for part in parts:
        color = RED if part.get("color") == "red" else (15, 15, 15)
        words, cur = part["text"].split(), ""
        for w in words:
            trial = f"{cur} {w}".strip()
            if f.getlength(trial) > 940 and cur:
                lines.append((cur, color))
                cur = w
            else:
                cur = trial
        lines.append((cur, color))
    lh = 60
    box = Image.new("RGBA", (1000, 40 + lh * len(lines)), (0, 0, 0, 0))
    d = ImageDraw.Draw(box)
    d.rounded_rectangle([0, 0, box.width - 1, box.height - 1], 26, fill=(255, 255, 255, 245))
    for i, (txt, color) in enumerate(lines):
        d.text((box.width / 2, 20 + lh * i + lh / 2), txt, font=f, fill=color, anchor="mm")
    return box


# ---------------------------------------------------------------- scenes
# Each scene draws on `layer` at local time t (seconds) for duration d,
# and may append (time_offset, kind) sound events via `sfx`.
CY = 820  # vertical centre of the scene graphics area


def scene_counter(layer, t, d, s):
    paste(layer, emoji_img(s["emoji"], 230), W / 2, CY - 300 + 10 * math.sin(t * 3), pop(t, 0))
    p = ease_out(t / min(1.6, d * 0.6))
    val = s["from"] + (s["to"] - s["from"]) * p
    num = text_img(fmt(val, s.get("format", "plain")), "Black", 170, WHITE, glow=YELLOW if p >= 1 else None)
    paste(layer, fit(num), W / 2, CY, 1 + 0.08 * (1 - ease_out((t - 1.6) / 0.3)) if p >= 1 else 1)
    paste(layer, text_img(s["label"], "ExtraBold", 54, YELLOW), W / 2, CY + 160, pop(t, 0.3))
    if s.get("sub"):
        paste(layer, text_img(s["sub"], "SemiBold", 44, (200, 200, 210)), W / 2, CY + 235, alpha=clamp((t - 0.6) * 3))


def sfx_counter(s, d):
    end = min(1.6, d * 0.6)
    return [(i * 0.07, "tick") for i in range(int(end / 0.07))] + [(end, "thump")]


def scene_emoji_burst(layer, t, d, s):
    rnd = random.Random(7)
    for i in range(9):
        ch = s["emojis"][i % len(s["emojis"])]
        x, y = rnd.uniform(140, W - 140), rnd.uniform(CY - 380, CY + 280)
        paste(layer, emoji_img(ch, rnd.randint(120, 200)), x, y + 12 * math.sin(t * 4 + i), pop(t, i * 0.12), 0.9)
    k = pop(t, 0.9, 0.4)
    paste(layer, text_img(s["text"], "Black", 120, WHITE, glow=RED, stroke=4), W / 2, CY, k * (1 + 0.03 * math.sin(t * 10)))


def sfx_emoji_burst(s, d):
    return [(i * 0.12, "pop") for i in range(9)] + [(0.9, "thump")]


def scene_thermometer(layer, t, d, s):
    x0, top, bot = 330, CY - 380, CY + 260
    dr = ImageDraw.Draw(layer)
    dr.rounded_rectangle([x0 - 45, top, x0 + 45, bot], 45, fill=(40, 40, 55, 255), outline=WHITE, width=6)
    dr.ellipse([x0 - 85, bot - 40, x0 + 85, bot + 130], fill=RED + (255,), outline=WHITE, width=6)
    p = ease_out(t / min(1.8, d * 0.6))
    level = bot - (bot - top - 40) * p
    dr.rounded_rectangle([x0 - 25, level, x0 + 25, bot + 20], 25, fill=RED + (255,))
    for i in range(6):
        yy = bot - 20 - i * (bot - top - 60) / 5
        dr.line([(x0 + 55, yy), (x0 + 85, yy)], fill=WHITE, width=5)
    paste(layer, text_img(s["label"], "ExtraBold", 50, YELLOW), 720, CY - 170, pop(t, 0.2))
    val = s["to"] * p
    paste(layer, text_img(f"{int(val)}{s['unit']}", "Black", 150, WHITE, glow=RED if p >= 1 else None), 720, CY, 1)
    if p >= 1:
        paste(layer, emoji_img("🔥", 150), 720, CY + 190 + 8 * math.sin(t * 8), pop(t, min(1.8, d * 0.6)))


def sfx_thermometer(s, d):
    end = min(1.8, d * 0.6)
    return [(i * 0.08, "tick") for i in range(int(end / 0.08))] + [(end, "thump")]


def scene_alert(layer, t, d, s):
    dr = ImageDraw.Draw(layer)
    flash = 0.5 + 0.5 * math.sin(t * 9)
    for i in range(-2, 14):  # hazard stripes, top and bottom of the area
        for yb in (CY - 470, CY + 380):
            x = i * 100 + (t * 120) % 100
            dr.polygon([(x, yb), (x + 50, yb), (x + 10, yb + 50), (x - 40, yb + 50)], fill=YELLOW + (int(150 + 80 * flash),))
    paste(layer, emoji_img(s["emoji"], 220), W / 2, CY - 230, pop(t, 0))
    for i, line in enumerate(s["lines"]):
        paste(layer, fit(text_img(line, "Black", 104, WHITE, glow=RED, stroke=3)), W / 2, CY + 20 + i * 160, pop(t, 0.5 + i * 0.6))


def sfx_alert(s, d):
    return [(0.0, "pop")] + [(0.5 + i * 0.6, "thump") for i in range(len(s["lines"]))]


def card(title, value, accent, width=400, height=400):
    c = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    dr = ImageDraw.Draw(c)
    dr.rounded_rectangle([0, 0, width - 1, height - 1], 34, fill=(255, 255, 255, 240))
    dr.rounded_rectangle([0, 0, width - 1, 110], 34, fill=accent + (255,))
    dr.rectangle([0, 70, width - 1, 110], fill=accent + (255,))
    dr.text((width / 2, 56), title, font=font("Black", 44), fill=WHITE, anchor="mm")
    size = 100 if len(value) <= 5 else 50
    dr.text((width / 2, 255), value, font=font("Black", size), fill=(15, 15, 15), anchor="mm")
    return c


def scene_versus(layer, t, d, s):
    left = card(s["left"]["title"], s["left"]["value"], (40, 120, 255))
    right = card(s["right"]["title"], s["right"]["value"], RED)
    paste(layer, left, 250, CY - 40, pop(t, 0.0))
    paste(layer, text_img("VS", "Black", 90, YELLOW, stroke=3), W / 2, CY - 40, pop(t, 0.6))
    reveal = d * 0.55
    paste(layer, right, W - 250, CY - 40, pop(t, reveal))
    k = clamp((t - reveal - 0.4) / 0.5)  # red circle drawn around the offer
    if k > 0:
        dr = ImageDraw.Draw(layer)
        box = [W - 250 - 185, CY - 55, W - 250 + 185, CY + 125]
        dr.arc(box, -90, -90 + 360 * k, fill=RED + (255,), width=14)


def sfx_versus(s, d):
    return [(0.0, "pop"), (0.6, "pop"), (d * 0.55, "thump"), (d * 0.55 + 0.4, "whoosh")]


def scene_stack(layer, t, d, s):
    p = ease_out(t / min(2.0, d * 0.65))
    n = int(28 * p)
    rnd = random.Random(3)
    for i in range(n):  # pile of complaint sheets
        x, y = W / 2 + rnd.uniform(-260, 260), CY + 360 - i * 9
        sheet = Image.new("RGBA", (220, 140), (245, 245, 240, 255))
        sd = ImageDraw.Draw(sheet)
        for ln in range(4):
            sd.line([(24, 28 + ln * 26), (196 - rnd.randint(0, 60), 28 + ln * 26)], fill=(150, 150, 160), width=6)
        paste(layer, sheet.rotate(rnd.uniform(-14, 14), expand=True), x, y)
    num = text_img(fmt(s["to"] * p, "comma"), "Black", 200, WHITE, glow=RED if p >= 1 else None, stroke=4)
    paste(layer, num, W / 2, CY - 330)
    paste(layer, text_img(s["label"], "ExtraBold", 56, YELLOW, stroke=3), W / 2, CY - 170, pop(t, 0.3))


def sfx_stack(s, d):
    end = min(2.0, d * 0.65)
    return [(i * 0.07, "tick") for i in range(int(end / 0.07))] + [(end, "thump")]


def scene_end(layer, t, d, s):
    words = s["text"].split()
    half = math.ceil(len(words) / 2)
    for i, line in enumerate([" ".join(words[:half]), " ".join(words[half:])]):
        paste(layer, text_img(line, "Black", 110, WHITE, glow=GREEN if i else RED, stroke=3), W / 2, CY - 120 + i * 150, pop(t, i * 0.3))
    paste(layer, text_img(s["cta"], "ExtraBold", 46, YELLOW), W / 2, CY + 230, alpha=clamp((t - 0.8) * 3))


def sfx_end(s, d):
    return [(0.0, "thump"), (0.3, "thump")]


SCENES = {
    "counter": (scene_counter, sfx_counter),
    "emoji_burst": (scene_emoji_burst, sfx_emoji_burst),
    "thermometer": (scene_thermometer, sfx_thermometer),
    "alert": (scene_alert, sfx_alert),
    "versus": (scene_versus, sfx_versus),
    "stack": (scene_stack, sfx_stack),
    "end": (scene_end, sfx_end),
}


# ---------------------------------------------------------------- captions
def build_timeline(story):
    """Return scenes with start/duration and caption chunks with per-word times."""
    wps, t = story["words_per_sec"], 0.0
    scenes, chunks = [], []
    for s in story["scenes"]:
        words = s["vo"].split()
        dur = max(1.8, len(words) / wps) + GAP
        scenes.append({**s, "start": t, "dur": dur})
        cur: list[tuple[str, float]] = []
        for i, w in enumerate(words):
            cur.append((w, t + i / wps))
            if len(cur) == 3 or w[-1] in ".,?!" or i == len(words) - 1:
                chunks.append(cur)
                cur = []
        t += dur
    return scenes, chunks, t


@lru_cache(maxsize=None)
def caption_img(words: tuple[str, ...], active: int, color: tuple) -> Image.Image:
    f, stroke, pad = font("Black", 92), 6, 60
    words = tuple(w.upper() for w in words)
    space = f.getlength(" ") * 1.2
    widths = [f.getlength(w) for w in words]
    width = int(sum(widths) + space * (len(words) - 1)) + 2 * pad
    height = 92 + 2 * pad
    xs, x = [], pad
    for w in widths:
        xs.append(x)
        x += w + space
    im = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    glow = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(glow).text((xs[active], pad + 46), words[active], font=f, fill=color + (255,), anchor="lm",
                              stroke_width=stroke + 6, stroke_fill=color + (255,))
    glow = glow.filter(ImageFilter.GaussianBlur(18))
    im = Image.alpha_composite(Image.alpha_composite(im, glow), glow)
    d = ImageDraw.Draw(im)
    for i, (w, x) in enumerate(zip(words, xs)):
        d.text((x, pad + 46), w, font=f, fill=color if i == active else WHITE, anchor="lm",
               stroke_width=stroke, stroke_fill=(0, 0, 0))
    return fit(im, W - 20)


# ---------------------------------------------------------------- audio
def synth(kind: str) -> np.ndarray:
    rng = np.random.default_rng(1)
    if kind == "tick":
        n = int(0.03 * SR)
        return 0.18 * np.sin(2 * np.pi * 2200 * np.arange(n) / SR) * np.exp(-np.arange(n) / (0.006 * SR))
    if kind == "pop":
        n = int(0.09 * SR)
        f = np.linspace(900, 300, n)
        return 0.35 * np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-np.arange(n) / (0.025 * SR))
    if kind == "thump":
        n = int(0.45 * SR)
        f = np.linspace(120, 45, n)
        return 0.9 * np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-np.arange(n) / (0.12 * SR))
    if kind == "whoosh":
        n = int(0.35 * SR)
        noise = np.convolve(rng.standard_normal(n), np.ones(40) / 40, mode="same")
        env = np.sin(np.pi * np.arange(n) / n) ** 2
        return 0.5 * noise * env / (np.abs(noise).max() + 1e-9)
    raise ValueError(kind)


def write_sfx(events, total, path: Path):
    track = np.zeros(int((total + 1) * SR))
    for at, kind in events:
        clip = synth(kind)
        i = int(at * SR)
        track[i:i + len(clip)] += clip[: len(track) - i]
    track = np.clip(track * 0.8, -1, 1)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((track * 32767).astype(np.int16).tobytes())


# ---------------------------------------------------------------- render
def render(story_path: Path, out: Path, voice: Path | None):
    story = json.loads(story_path.read_text())
    scenes, chunks, total = build_timeline(story)
    bg, head = make_background(), headline_img(story["headline"])
    source = text_img(f"Source: {story['source']}", "SemiBold", 30, (170, 170, 185))

    events = []
    for s in scenes:
        events.append((s["start"], "whoosh"))
        events += [(s["start"] + 0.15 + at, kind) for at, kind in SCENES[s["type"]][1](s, s["dur"])]
    sfx_path = out.with_suffix(".sfx.wav")
    write_sfx(events, total, sfx_path)
    thumps = [at for at, kind in events if kind == "thump"]

    cmd = ["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
           "-i", "-", "-i", str(sfx_path)]
    if voice:
        cmd += ["-i", str(voice), "-filter_complex", "[1:a]volume=0.5[s];[s][2:a]amix=inputs=2:duration=first[a]",
                "-map", "0:v", "-map", "[a]"]
    cmd += ["-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", str(out)]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)

    colors = [GREEN, RED, YELLOW]
    n_frames = int(total * FPS)
    for fi in range(n_frames):
        t = fi / FPS
        frame = bg.copy()
        s = next(sc for sc in reversed(scenes) if sc["start"] <= t)
        lt = t - s["start"] - 0.15
        layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        if lt >= 0:
            SCENES[s["type"]][0](layer, lt, s["dur"], s)
        # punch-in on scene start, slow push during the scene, shake on impacts
        zoom = 1.0 + 0.12 * (1 - ease_out((t - s["start"]) / 0.3)) + 0.03 * (t - s["start"]) / s["dur"]
        shake = next((8 * (1 - (t - th) / 0.2) for th in thumps if 0 <= t - th < 0.2), 0)
        dx = random.uniform(-shake, shake)
        dy = random.uniform(-shake, shake)
        if abs(zoom - 1) > 0.002:
            layer = layer.resize((int(W * zoom), int(H * zoom)), Image.BILINEAR)
        frame.alpha_composite(layer, (int((W - layer.width) / 2 + dx), int((H - layer.height) / 2 + dy)))
        flash = 1 - (t - s["start"]) / 0.12
        if flash > 0 and s["start"] > 0:
            frame = Image.blend(frame, Image.new("RGBA", (W, H), (255, 255, 255, 255)), 0.5 * flash)

        paste(frame, head, W / 2, 110 + head.height / 2)
        ci = max(i for i, c in enumerate(chunks) if c[0][1] <= t + 1e-6) if chunks[0][0][1] <= t else 0
        chunk = chunks[ci]
        active = max(i for i, (_, wt) in enumerate(chunk) if wt <= t + 1e-6) if chunk[0][1] <= t else 0
        cap = caption_img(tuple(w for w, _ in chunk), active, colors[ci % 3])
        paste(frame, cap, W / 2, 1480, pop(t, chunk[0][1], 0.18))
        paste(frame, source, W / 2, H - 150)
        bar = ImageDraw.Draw(frame)
        bar.rectangle([0, H - 14, int(W * t / total), H], fill=RED + (255,))

        proc.stdin.write(frame.convert("RGB").tobytes())
        if fi % (FPS * 5) == 0:
            print(f"  {t:5.1f}s / {total:.1f}s", flush=True)
    proc.stdin.close()
    if proc.wait() != 0:
        sys.exit("ffmpeg failed")
    sfx_path.unlink()
    print(f"Saved {out} ({total:.1f}s)")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("story", type=Path)
    ap.add_argument("--voice", type=Path, help="optional voiceover audio file")
    ap.add_argument("--out", type=Path)
    args = ap.parse_args()
    story = json.loads(args.story.read_text())
    out = args.out or Path(__file__).parent / "output" / f"{story['slug']}.mp4"
    out.parent.mkdir(parents=True, exist_ok=True)
    render(args.story, out, args.voice)


if __name__ == "__main__":
    main()
