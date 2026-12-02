"""Turn a script (JSON) into a finished 1080x1920 MP4.

Visual language (all procedural, no stock assets):
  * flat colour background per scene with a soft spotlight
  * emoji "props" that pop in, bob, shake on failure and pulse on success
  * a stamp (X or check) that slams down when an attempt fails / succeeds
  * scene tag pill ("TRY #2"), persistent title header, progress bar
  * bold word-by-word captions with the spoken word highlighted
  * weather/celebration particles (rain, snow, wind, sparkle, confetti, heat, night)
"""
from __future__ import annotations

import math
import random
import re
import subprocess
import tempfile
from dataclasses import dataclass, field
from functools import lru_cache
from pathlib import Path

import numpy as np
import soundfile as sf
from PIL import Image, ImageDraw, ImageFilter

from . import audio as sfx
from .assets import emoji_sized, font, has_emoji
from .config import CHANNEL_NAME, CTA_TEXT, FAIL_COLOR, FPS, H, PALETTE, SR, W, WIN_COLOR
from .script import Scene, Script
from .tts import Voice

LEAD = 0.08        # silence before each scene's narration
GAP = 0.28         # silence after each scene's narration
RESULT_HOLD = 0.35  # extra time to let a stamp land
STAGE_Y = 930      # vertical centre of the props
CAPTION_Y = 1470


# --------------------------------------------------------------------------- utils
def hex_rgb(h: str) -> tuple[int, int, int]:
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))  # type: ignore[return-value]


def mix(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def clamp(x, lo=0.0, hi=1.0):
    return max(lo, min(hi, x))


def ease_out_back(t: float, s: float = 1.9) -> float:
    t = clamp(t) - 1
    return t * t * ((s + 1) * t + s) + 1


def ease_out_cubic(t: float) -> float:
    return 1 - (1 - clamp(t)) ** 3


# --------------------------------------------------------------------------- timeline
@dataclass
class Word:
    text: str
    start: float
    end: float


@dataclass
class Timed:
    scene: Scene
    index: int
    start: float
    dur: float
    audio: np.ndarray
    words: list[Word] = field(default_factory=list)
    stamp_at: float | None = None  # seconds since scene start
    color: tuple[int, int, int] = (0, 0, 0)


def word_timings(text: str, start: float, dur: float) -> list[Word]:
    """Spread words over the clip, weighting by length and punctuation pauses."""
    toks = text.split()
    if not toks:
        return []
    weights, pauses = [], []
    for w in toks:
        core = re.sub(r"[^\w']", "", w)
        weights.append(len(core) + 2.5)
        pauses.append(6 if w[-1] in ".!?" else 3.5 if w[-1] in ",;:—-" else 0)
    total = sum(weights) + sum(pauses[:-1])
    unit = dur / total
    out, t = [], start
    for w, wt, p in zip(toks, weights, pauses):
        out.append(Word(w, t, t + wt * unit))
        t += (wt + p) * unit
    return out


def build_timeline(script: Script, voice: Voice, log=print) -> list[Timed]:
    timeline, t = [], 0.0
    pal_i = 0
    for i, sc in enumerate(script.scenes):
        log(f"  voice {i + 1}/{len(script.scenes)}: {sc.say[:60]}")
        clip = voice.synth(sc.say)
        alen = len(clip) / SR
        dur = LEAD + alen + GAP + (RESULT_HOLD if sc.result else 0)
        tm = Timed(sc, i, t, dur, clip)
        tm.words = word_timings(sc.say, LEAD, alen)
        if sc.result:
            tm.stamp_at = LEAD + alen * 0.9
        if sc.result == "fail":
            tm.color = hex_rgb(FAIL_COLOR)
        elif sc.result == "win" or sc.outro:
            tm.color = hex_rgb(WIN_COLOR)
        else:
            tm.color = hex_rgb(PALETTE[pal_i % len(PALETTE)])
            pal_i += 1
        timeline.append(tm)
        t += dur
    return timeline


def build_audio(timeline: list[Timed], total: float, music_vol: float = 0.10) -> np.ndarray:
    n = int(total * SR) + SR
    voice = np.zeros(n, np.float32)
    fx = np.zeros(n, np.float32)

    def put(buf, clip, at, gain=1.0):
        s = int(at * SR)
        e = min(n, s + len(clip))
        buf[s:e] += clip[: e - s] * gain

    p, wh, bz, dg = sfx.pop(), sfx.whoosh(), sfx.buzz(), sfx.ding()
    for tm in timeline:
        put(voice, tm.audio, tm.start + LEAD)
        if tm.index > 0:
            put(fx, wh, tm.start - 0.05, 0.35)
        for k, _ in enumerate(tm.scene.props):
            put(fx, p, tm.start + 0.04 + k * 0.12, 0.25)
        if tm.stamp_at is not None:
            put(fx, bz if tm.scene.result == "fail" else dg, tm.start + tm.stamp_at, 0.5)
    bed = sfx.music(n / SR)
    # duck music under the voice
    env = np.convolve(np.abs(voice), np.ones(2400) / 2400, mode="same")
    duck = 1.0 - 0.55 * np.clip(env / (env.max() + 1e-9) * 4, 0, 1)
    mixdown = voice + fx + bed[:n] * music_vol * duck
    mixdown = mixdown[: int(total * SR)]
    return (mixdown / max(1.0, np.abs(mixdown).max() / 0.95)).astype(np.float32)


# --------------------------------------------------------------------------- drawing
@lru_cache(maxsize=64)
def background(color: tuple[int, int, int]) -> Image.Image:
    top = mix(color, (255, 255, 255), 0.12)
    bot = mix(color, (0, 0, 0), 0.28)
    grad = np.linspace(0, 1, H)[:, None, None]
    arr = (np.array(top) * (1 - grad) + np.array(bot) * grad).repeat(W, axis=1)
    img = Image.fromarray(arr.astype(np.uint8), "RGB")
    # soft spotlight behind the stage
    glow = Image.new("L", (W, H), 0)
    ImageDraw.Draw(glow).ellipse((W / 2 - 520, STAGE_Y - 520, W / 2 + 520, STAGE_Y + 520), fill=90)
    glow = glow.filter(ImageFilter.GaussianBlur(120))
    img = Image.composite(Image.new("RGB", (W, H), mix(color, (255, 255, 255), 0.35)), img, glow)
    # subtle diagonal stripes for texture
    stripes = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(stripes)
    for x in range(-H, W, 90):
        d.line([(x, 0), (x + H, H)], fill=14, width=34)
    return Image.composite(Image.new("RGB", (W, H), (255, 255, 255)), img, stripes)


@lru_cache(maxsize=8)
def shadow(px: int) -> Image.Image:
    w, h = px, max(8, px // 6)
    img = Image.new("L", (w + 40, h + 40), 0)
    ImageDraw.Draw(img).ellipse((20, 20, 20 + w, 20 + h), fill=80)
    return img.filter(ImageFilter.GaussianBlur(10))


def paste_center(canvas: Image.Image, im: Image.Image, cx: float, cy: float):
    canvas.paste(im, (int(cx - im.width / 2), int(cy - im.height / 2)), im)


def text_w(txt: str, f) -> int:
    l, _, r, _ = f.getbbox(txt)
    return r - l


def fit_font(txt: str, kind: str, size: int, max_w: int):
    while size > 20 and text_w(txt, font(kind, size)) > max_w:
        size -= 4
    return font(kind, size)


def pill(canvas: Image.Image, txt: str, cy: float, f, fg, bg, scale: float = 1.0, pad=(44, 22)):
    if scale <= 0.02:
        return
    tw = text_w(txt, f)
    asc, desc = f.getmetrics()
    w, h = tw + pad[0] * 2, asc + desc + pad[1] * 2 - 8
    layer = Image.new("RGBA", (w + 16, h + 16), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.rounded_rectangle((8, 14, 8 + w, 14 + h - 6), radius=h // 2, fill=(0, 0, 0, 70))
    d.rounded_rectangle((8, 8, 8 + w, 8 + h - 6), radius=h // 2, fill=bg)
    d.text((8 + w / 2, 8 + (h - 6) / 2), txt, font=f, fill=fg, anchor="mm")
    if scale != 1.0:
        layer = layer.resize((max(1, int(layer.width * scale)), max(1, int(layer.height * scale))), Image.BILINEAR)
    paste_center(canvas, layer, W / 2, cy)


def layout(n: int) -> list[tuple[float, float, int]]:
    """(x, y, size) for n props on the stage."""
    if n == 0:
        return []
    if n == 1:
        return [(W / 2, STAGE_Y, 560)]
    if n == 2:
        return [(W / 2 - 230, STAGE_Y, 400), (W / 2 + 230, STAGE_Y, 400)]
    if n == 3:
        return [(W / 2 - 320, STAGE_Y + 40, 300), (W / 2, STAGE_Y - 60, 340), (W / 2 + 320, STAGE_Y + 40, 300)]
    cols = 2
    out = []
    for i in range(n):
        r, c = divmod(i, cols)
        out.append((W / 2 + (c - 0.5) * 420, STAGE_Y - 210 + r * 420, 300))
    return out


class Particles:
    def __init__(self, kind: str, seed: int):
        self.kind = kind
        rng = random.Random(seed)
        count = {"rain": 70, "snow": 60, "wind": 14, "confetti": 90, "sparkle": 10, "heat": 8, "night": 40}.get(kind, 0)
        self.p = [(rng.random(), rng.random(), rng.random(), rng.random()) for _ in range(count)]
        self.colors = [hex_rgb(c) for c in ("#FFD23F", "#FF5D8F", "#3DDC97", "#4CC9F0", "#FFFFFF", "#F77F00")]

    def draw(self, canvas: Image.Image, t: float):
        if not self.p:
            return
        d = ImageDraw.Draw(canvas, "RGBA")
        k = self.kind
        for i, (a, b, c, e) in enumerate(self.p):
            if k == "rain":
                y = ((b + t * (1.6 + c)) % 1.1) * H - 80
                x = a * W + (y * 0.12)
                d.line([(x, y), (x - 10, y + 60)], fill=(210, 230, 255, 150), width=5)
            elif k == "snow":
                y = ((b + t * (0.12 + c * 0.1)) % 1.05) * H - 40
                x = a * W + math.sin(t * 2 + i) * 30
                r = 6 + c * 8
                d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 255, 255, 200))
            elif k == "wind":
                x = ((a + t * (1.1 + c)) % 1.4) * W * 1.2 - 300
                y = b * H
                d.line([(x, y), (x + 220 + c * 180, y)], fill=(255, 255, 255, 110), width=6)
            elif k == "confetti":
                y = ((b - 0.6 + t * (0.35 + c * 0.25)) % 1.15) * H - 60
                x = a * W + math.sin(t * 3 + i) * 40
                ang = t * 6 + i
                s = 14 + e * 12
                pts = [(x + math.cos(ang + q) * s, y + math.sin(ang + q) * s * 0.5) for q in (0, 1.57, 3.14, 4.71)]
                d.polygon(pts, fill=self.colors[i % len(self.colors)] + (230,))
            elif k == "night":
                x, y = a * W, b * H * 0.55
                tw = 0.5 + 0.5 * math.sin(t * 3 + i * 1.7)
                r = 3 + c * 4
                d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 255, 230, int(90 + 140 * tw)))
            elif k in ("sparkle", "heat"):
                emo = "✨" if k == "sparkle" else "🔥"
                x, y = 120 + a * (W - 240), 380 + b * 1000
                ph = (t * 1.4 + c) % 1.0
                size = int(40 + 70 * math.sin(ph * math.pi))
                img = emoji_sized(emo, max(4, size // 4 * 4))
                if img is not None and size > 8:
                    paste_center(canvas, img, x, y)


def draw_caption(canvas: Image.Image, words: list[Word], local: float):
    if not words:
        return
    # group into chunks of <=3 words / ~18 chars, breaking after punctuation
    chunks, cur = [], []
    for w in words:
        cur.append(w)
        if len(cur) >= 3 or sum(len(x.text) for x in cur) > 16 or w.text[-1] in ".!?,":
            chunks.append(cur)
            cur = []
    if cur:
        chunks.append(cur)
    active = None
    for ch in chunks:
        if ch[0].start - 0.02 <= local < (ch[-1].end + 0.25):
            active = ch
            if local < ch[-1].end:
                break
    if active is None:
        return
    f = fit_font(" ".join(w.text.upper() for w in active), "black", 104, W - 120)
    space = text_w(" ", f) + 6
    widths = [text_w(w.text.upper(), f) for w in active]
    total = sum(widths) + space * (len(active) - 1)
    appear = ease_out_back((local - active[0].start + 0.02) / 0.16, 2.4)
    y = CAPTION_Y + (1 - appear) * 40
    x = W / 2 - total / 2
    d = ImageDraw.Draw(canvas)
    for w, wd in zip(active, widths):
        on = w.start <= local < w.end + 0.05
        fill = (255, 214, 10) if on else (255, 255, 255)
        d.text((x, y), w.text.upper(), font=f, fill=fill, anchor="lm", stroke_width=12, stroke_fill=(15, 15, 25))
        x += wd + space


def render_frame(timeline: list[Timed], script: Script, t: float, total: float, particles: list[Particles]) -> Image.Image:
    i = 0
    while i + 1 < len(timeline) and t >= timeline[i + 1].start:
        i += 1
    tm = timeline[i]
    sc = tm.scene
    local = t - tm.start

    # background with quick cross-fade from previous scene
    bg = background(tm.color)
    if i > 0 and local < 0.16:
        bg = Image.blend(background(timeline[i - 1].color), bg, ease_out_cubic(local / 0.16))
    canvas = bg.copy()

    particles[i].draw(canvas, t)

    # header
    hf = fit_font(script.header, "black", 64, W - 160)
    pill(canvas, script.header, 170, hf, (20, 20, 30), (255, 255, 255))

    # scene tag
    tag = sc.tag or {"fail": "Nope.", "win": "It works!"}.get(sc.result, "")
    if tag:
        s = ease_out_back(local / 0.3)
        tag_bg = (20, 20, 30) if not sc.result else mix(tm.color, (0, 0, 0), 0.45)
        pill(canvas, tag.upper(), 330, font("black", 58), (255, 255, 255), tag_bg, scale=s, pad=(38, 18))

    # props
    pos = layout(len(sc.props))
    stamped = tm.stamp_at is not None and local >= tm.stamp_at
    since_stamp = local - tm.stamp_at if stamped else 0.0
    for k, (emo, (x, y, size)) in enumerate(zip(sc.props, pos)):
        appear = ease_out_back((local - k * 0.12) / 0.38)
        if appear <= 0.01:
            continue
        bob = math.sin((t + k * 0.7) * 3.2) * 12
        angle = math.sin((t + k) * 2.1) * 4
        scale = appear
        dx = 0.0
        if stamped and sc.result == "fail":
            dx = math.sin(since_stamp * 60) * 26 * math.exp(-since_stamp * 5)
            angle += -12 if k % 2 else 12
        if stamped and sc.result == "win":
            scale *= 1 + 0.12 * math.sin(since_stamp * 10) * math.exp(-since_stamp * 3)
        px = max(4, int(size * scale) // 4 * 4)
        sh = shadow(size)
        if appear > 0.3:
            paste_center(canvas, sh, x + dx, y + size * 0.52)
        img = emoji_sized(emo, px, int(round(angle / 2)) * 2)
        if img is not None:
            paste_center(canvas, img, x + dx, y + bob)

    # stamp
    if stamped:
        s = ease_out_back(since_stamp / 0.22, 2.6)
        size = int(2.2 * 340 - (2.2 - 1) * 340 * clamp(since_stamp / 0.18))
        size = max(4, int(size * clamp(s, 0.2, 1.5)) // 4 * 4)
        emo = "❌" if sc.result == "fail" else "✅"
        img = emoji_sized(emo, size, -10 if sc.result == "fail" else 0)
        if img is not None:
            cx = W / 2 + (220 if len(sc.props) > 1 else 200)
            paste_center(canvas, img, cx, STAGE_Y - 170)

    # outro call-to-action
    if sc.outro:
        s = ease_out_back((local - 0.5) / 0.35)
        pill(canvas, CTA_TEXT, 1300, font("black", 70), (20, 20, 30), (255, 214, 10), scale=s)

    draw_caption(canvas, tm.words, local)

    # watermark
    ImageDraw.Draw(canvas, "RGBA").text((W / 2, H - 150), CHANNEL_NAME, font=font("bold", 40),
                                        fill=(255, 255, 255, 150), anchor="mm")

    # progress bar
    d = ImageDraw.Draw(canvas)
    d.rounded_rectangle((60, 60, W - 60, 74), radius=7, fill=mix(tm.color, (0, 0, 0), 0.35))
    d.rounded_rectangle((60, 60, 60 + (W - 120) * clamp(t / total), 74), radius=7, fill=(255, 255, 255))
    return canvas


# --------------------------------------------------------------------------- main
def render(script: Script, out: Path, voice: Voice | None = None, log=print, preview: bool = False) -> Path:
    voice = voice or Voice()
    missing = [p for sc in script.scenes for p in sc.props if not has_emoji(p)]
    if missing:
        log(f"  warning: no art for {missing}; they will be skipped")
        for sc in script.scenes:
            sc.props = [p for p in sc.props if has_emoji(p)]
    log(f"Voice engine: {voice.engine}")
    timeline = build_timeline(script, voice, log)
    total = timeline[-1].start + timeline[-1].dur
    particles = [Particles(tm.scene.fx, seed=tm.index) for tm in timeline]
    out.parent.mkdir(parents=True, exist_ok=True)

    if preview:
        frames = [render_frame(timeline, script, tm.start + min(tm.dur - 0.05, (tm.stamp_at or tm.dur * 0.6) + 0.3),
                               total, particles) for tm in timeline]
        cols = 4
        rows = math.ceil(len(frames) / cols)
        sheet = Image.new("RGB", (cols * W // 3, rows * H // 3), (0, 0, 0))
        for k, fr in enumerate(frames):
            sheet.paste(fr.resize((W // 3, H // 3)), ((k % cols) * W // 3, (k // cols) * H // 3))
        sheet.save(out)
        log(f"Preview sheet -> {out}")
        return out

    log(f"Mixing audio ({total:.1f}s)")
    mixdown = build_audio(timeline, total)
    with tempfile.TemporaryDirectory() as tmp:
        wav = Path(tmp) / "mix.wav"
        sf.write(wav, mixdown, SR)
        n_frames = int(math.ceil(total * FPS))
        log(f"Rendering {n_frames} frames")
        proc = subprocess.Popen(
            ["ffmpeg", "-y", "-loglevel", "error",
             "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
             "-i", str(wav),
             "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p",
             "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-shortest", "-movflags", "+faststart", str(out)],
            stdin=subprocess.PIPE,
        )
        assert proc.stdin
        for f in range(n_frames):
            frame = render_frame(timeline, script, f / FPS, total, particles)
            proc.stdin.write(frame.tobytes())
            if f % (FPS * 5) == 0:
                log(f"  {f}/{n_frames}")
        proc.stdin.close()
        if proc.wait() != 0:
            raise RuntimeError("ffmpeg failed")
    log(f"Done -> {out}")
    return out
