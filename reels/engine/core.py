"""Tiny motion-graphics engine for vertical Reels (1080x1920 @ 30fps).

Everything (visuals, music, sound effects) is generated locally, so there is
no copyrighted material in the output.
"""
import math
import random
import subprocess
from dataclasses import dataclass, field
from typing import Callable, List, Optional, Tuple

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H, FPS = 1080, 1920, 30
FONT_DIR = "/usr/share/fonts/opentype/inter/"
FONTS = {
    "black": FONT_DIR + "InterDisplay-Black.otf",
    "xbold": FONT_DIR + "InterDisplay-ExtraBold.otf",
    "bold": FONT_DIR + "InterDisplay-Bold.otf",
    "semi": FONT_DIR + "Inter-SemiBold.otf",
    "serif": "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf",
    "mono": "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf",
}
EMOJI_FONT = "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf"
_font_cache = {}


def font(name, size):
    key = (name, size)
    if key not in _font_cache:
        _font_cache[key] = ImageFont.truetype(FONTS.get(name, name), size)
    return _font_cache[key]


# ---------------------------------------------------------------- easing
def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def ease_out_cubic(t):
    t = clamp(t)
    return 1 - (1 - t) ** 3


def ease_in_out(t):
    t = clamp(t)
    return 4 * t ** 3 if t < 0.5 else 1 - (-2 * t + 2) ** 3 / 2


def ease_out_back(t, s=1.9):
    t = clamp(t)
    c3 = s + 1
    return 1 + c3 * (t - 1) ** 3 + s * (t - 1) ** 2


# ---------------------------------------------------------------- sprites
def emoji_sprite(ch, size):
    img = Image.new("RGBA", (160, 160), (0, 0, 0, 0))
    ImageDraw.Draw(img).text((80, 80), ch, font=ImageFont.truetype(EMOJI_FONT, 109),
                             embedded_color=True, anchor="mm")
    img = img.crop(img.getbbox())
    r = size / max(img.size)
    return img.resize((max(1, int(img.width * r)), max(1, int(img.height * r))), Image.LANCZOS)


def _wrap(draw, words, fnt, max_w):
    lines, cur = [], []
    for w in words:
        trial = " ".join(x[0] for x in cur + [w])
        if cur and draw.textlength(trial, font=fnt) > max_w:
            lines.append(cur)
            cur = [w]
        else:
            cur.append(w)
    if cur:
        lines.append(cur)
    return lines


def text_sprite(text, size, color=(255, 255, 255), hl=(255, 204, 0), fnt="black",
                max_w=900, line_gap=1.12, shadow=True, stroke=0, stroke_color=(0, 0, 0),
                align="center", upper=False, visible_words=None):
    """Render text; words wrapped in *asterisks* get the highlight colour."""
    if upper:
        text = text.upper()
    f = font(fnt, size)
    words, on = [], False
    for raw in text.split():
        if raw.startswith("*"):
            on = True
        words.append((raw.replace("*", ""), on))
        if raw.rstrip(".,!?:;'\"").endswith("*"):
            on = False
    scratch = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    lines = _wrap(scratch, words, f, max_w)
    asc, desc = f.getmetrics()
    lh = int((asc + desc) * line_gap)
    widths = [scratch.textlength(" ".join(w for w, _ in ln), font=f) for ln in lines]
    pad = 40 + stroke
    cw, ch = int(max(widths)) + pad * 2, lh * len(lines) + pad * 2
    layer = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    space = scratch.textlength(" ", font=f)
    k = 0
    for i, ln in enumerate(lines):
        x = pad + ((cw - 2 * pad - widths[i]) / 2 if align == "center" else 0)
        y = pad + i * lh
        for w, is_hl in ln:
            if visible_words is None or k < visible_words:
                d.text((x, y), w, font=f, fill=hl if is_hl else color,
                       stroke_width=stroke, stroke_fill=stroke_color)
            k += 1
            x += d.textlength(w, font=f) + space
    if shadow:
        sh = Image.new("RGBA", layer.size, (0, 0, 0, 0))
        sh.putalpha(layer.getchannel("A").point(lambda a: int(a * 0.55)))
        sh = sh.filter(ImageFilter.GaussianBlur(10))
        base = Image.new("RGBA", layer.size, (0, 0, 0, 0))
        base.alpha_composite(sh, (0, 8))
        base.alpha_composite(layer)
        layer = base
    return layer


def pill_sprite(text, size=44, fg=(10, 10, 20), bg=(255, 204, 0), fnt="black", padx=34, pady=16,
                radius=None, outline=None, icon=None):
    f = font(fnt, size)
    d0 = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    tw = d0.textlength(text, font=f)
    asc, desc = f.getmetrics()
    ic = emoji_sprite(icon, int(size * 1.1)) if icon else None
    iw = ic.width + 14 if ic else 0
    w, h = int(tw + iw + padx * 2), int(asc + pady * 2)
    img = Image.new("RGBA", (w + 30, h + 30), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([15, 15, 15 + w, 15 + h], radius=radius or h // 2, fill=bg,
                        outline=outline, width=4 if outline else 0)
    if ic:
        img.alpha_composite(ic, (15 + padx, 15 + (h - ic.height) // 2))
    d.text((15 + padx + iw, 15 + h / 2), text, font=f, fill=fg, anchor="lm")
    return img


def card_sprite(w, h, fill, radius=36, outline=None, ow=5, glow=None):
    img = Image.new("RGBA", (w + 80, h + 80), (0, 0, 0, 0))
    if glow:
        g = Image.new("RGBA", img.size, (0, 0, 0, 0))
        ImageDraw.Draw(g).rounded_rectangle([40, 40, 40 + w, 40 + h], radius=radius, fill=glow)
        img.alpha_composite(g.filter(ImageFilter.GaussianBlur(22)))
    else:
        sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
        ImageDraw.Draw(sh).rounded_rectangle([40, 52, 40 + w, 52 + h], radius=radius, fill=(0, 0, 0, 110))
        img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14)))
    ImageDraw.Draw(img).rounded_rectangle([40, 40, 40 + w, 40 + h], radius=radius, fill=fill,
                                          outline=outline, width=ow if outline else 0)
    return img


def us_flag_sprite(w=220):
    h = int(w * 10 / 19)
    img = Image.new("RGBA", (w, h))
    d = ImageDraw.Draw(img)
    sh = h / 13
    for i in range(13):
        d.rectangle([0, i * sh, w, (i + 1) * sh], fill=(178, 34, 52) if i % 2 == 0 else (255, 255, 255))
    cw, chh = w * 0.4, sh * 7
    d.rectangle([0, 0, cw, chh], fill=(60, 59, 110))
    for r in range(5):
        for c in range(6):
            x, y = (c + 0.5) * cw / 6, (r + 0.5) * chh / 5
            d.ellipse([x - 2.5, y - 2.5, x + 2.5, y + 2.5], fill="white")
    mask = Image.new("L", img.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, w - 1, h - 1], radius=10, fill=255)
    img.putalpha(mask)
    return img


# ---------------------------------------------------------------- timeline
@dataclass
class El:
    sprite: Optional[Image.Image]
    x: float
    y: float
    t0: float = 0.0
    t1: Optional[float] = None
    anim: str = "pop"            # pop | up | down | left | right | fade | zoom | slam | none
    dur: float = 0.45
    out: str = "fade"
    out_dur: float = 0.25
    draw: Optional[Callable] = None   # custom draw(img, t_local)
    float_amp: float = 0.0
    opacity: Callable = None          # optional fn(t) -> 0..1 multiplier


@dataclass
class Scene:
    dur: float
    els: List[El] = field(default_factory=list)
    sfx: List[Tuple[float, str, float]] = field(default_factory=list)
    punch: List[Tuple[float, float]] = field(default_factory=list)   # (t, strength)
    shake: List[Tuple[float, float, float]] = field(default_factory=list)  # (t, dur, amp)
    flash: List[float] = field(default_factory=list)
    transition: str = "whip"   # how this scene enters: whip | zoom | cut


def paste(canvas, spr, x, y):
    """alpha_composite that tolerates negative / off-canvas positions."""
    x, y = int(x), int(y)
    l, t = max(0, -x), max(0, -y)
    r, b = min(spr.width, canvas.width - x), min(spr.height, canvas.height - y)
    if r <= l or b <= t:
        return
    if l or t or r < spr.width or b < spr.height:
        spr = spr.crop((l, t, r, b))
    canvas.alpha_composite(spr, (x + l, y + t))


def _apply_alpha(img, a):
    if a >= 0.999:
        return img
    img = img.copy()
    img.putalpha(img.getchannel("A").point(lambda v: int(v * a)))
    return img


def draw_el(canvas, el, t):
    if t < el.t0 or (el.t1 is not None and t > el.t1 + el.out_dur):
        return
    lt = t - el.t0
    p = lt / el.dur if el.dur > 0 else 1
    a, s, dx, dy, rot = 1.0, 1.0, 0.0, 0.0, 0.0
    if el.anim == "pop":
        s = 0.35 + 0.65 * ease_out_back(p)
        a = ease_out_cubic(p * 2.5)
    elif el.anim == "slam":
        s = 1 + 1.6 * (1 - ease_out_cubic(p))
        a = ease_out_cubic(p * 3)
    elif el.anim == "zoom":
        s = 0.85 + 0.15 * ease_out_cubic(p)
        a = ease_out_cubic(p)
    elif el.anim == "up":
        dy = 90 * (1 - ease_out_cubic(p))
        a = ease_out_cubic(p * 1.6)
    elif el.anim == "down":
        dy = -90 * (1 - ease_out_cubic(p))
        a = ease_out_cubic(p * 1.6)
    elif el.anim == "left":
        dx = -W * 0.9 * (1 - ease_out_back(p, 1.2))
        a = ease_out_cubic(p * 2)
    elif el.anim == "right":
        dx = W * 0.9 * (1 - ease_out_back(p, 1.2))
        a = ease_out_cubic(p * 2)
    elif el.anim == "fade":
        a = ease_out_cubic(p)
    if el.t1 is not None and t > el.t1:
        q = (t - el.t1) / el.out_dur
        if el.out == "fade":
            a *= 1 - ease_out_cubic(q)
        elif el.out == "up":
            a *= 1 - ease_out_cubic(q)
            dy -= 80 * ease_out_cubic(q)
        elif el.out == "shrink":
            s *= 1 - 0.6 * ease_out_cubic(q)
            a *= 1 - ease_out_cubic(q)
    if el.opacity:
        a *= el.opacity(t)
    if el.float_amp:
        dy += math.sin(t * 2.2 + el.x * 0.01) * el.float_amp
    if el.draw:
        el.draw(canvas, t)
        return
    if a <= 0.01 or el.sprite is None:
        return
    spr = el.sprite
    if abs(s - 1) > 0.005:
        spr = spr.resize((max(1, int(spr.width * s)), max(1, int(spr.height * s))), Image.BILINEAR)
    spr = _apply_alpha(spr, a)
    paste(canvas, spr, el.x + dx - spr.width / 2, el.y + dy - spr.height / 2)


# ---------------------------------------------------------------- background
class Background:
    def __init__(self, c1, c2, accents, seed=1, particles="bokeh", n=14):
        self.c1, self.c2 = np.array(c1, float), np.array(c2, float)
        rng = random.Random(seed)
        self.kind = particles
        self.blobs = []
        for _ in range(n):
            if particles == "dust":
                r = rng.randint(2, 6)
                col = (255, 240, 210, rng.randint(60, 150))
                blur = 1
            else:
                r = rng.randint(60, 220)
                c = rng.choice(accents)
                col = (c[0], c[1], c[2], rng.randint(25, 60))
                blur = r * 0.45
            spr = Image.new("RGBA", (int(r * 2 + blur * 4), int(r * 2 + blur * 4)), (0, 0, 0, 0))
            cx = spr.width / 2
            ImageDraw.Draw(spr).ellipse([cx - r, cx - r, cx + r, cx + r], fill=col)
            spr = spr.filter(ImageFilter.GaussianBlur(blur))
            self.blobs.append(dict(spr=spr, x=rng.uniform(0, W), y=rng.uniform(0, H),
                                   vx=rng.uniform(-25, 25), vy=rng.uniform(-60, -10) if particles == "dust" else rng.uniform(-20, 20),
                                   ph=rng.uniform(0, 6.28)))
        yy, xx = np.mgrid[0:H // 4, 0:W // 4].astype(float)
        self.xx, self.yy = xx / (W / 4), yy / (H / 4)
        # vignette
        cx, cy = W / 2, H / 2
        vy, vx = np.mgrid[0:H // 4, 0:W // 4].astype(float)
        dist = np.sqrt(((vx * 4 - cx) / cx) ** 2 + ((vy * 4 - cy) / cy) ** 2)
        va = np.clip((dist - 0.55) * 160, 0, 170).astype(np.uint8)
        v = Image.fromarray(np.dstack([np.zeros_like(va)] * 3 + [va]), "RGBA")
        self.vignette = v.resize((W, H), Image.BILINEAR)
        nr = np.random.default_rng(seed)
        self.grain = []
        for _ in range(4):
            g = nr.integers(0, 255, (H // 2, W // 2), dtype=np.uint8)
            ga = np.full_like(g, 14)
            self.grain.append(Image.fromarray(np.dstack([g, g, g, ga]), "RGBA").resize((W, H), Image.NEAREST))

    def frame(self, t):
        ang = t * 0.25
        f = 0.5 + 0.5 * np.sin((self.xx * math.cos(ang) + self.yy * math.sin(ang)) * 2.2 + t * 0.6)
        f = 0.65 * self.yy + 0.35 * f
        rgb = self.c1[None, None, :] * (1 - f[..., None]) + self.c2[None, None, :] * f[..., None]
        img = Image.fromarray(rgb.astype(np.uint8), "RGB").resize((W, H), Image.BILINEAR).convert("RGBA")
        for b in self.blobs:
            x = (b["x"] + b["vx"] * t + math.sin(t * 0.7 + b["ph"]) * 30) % (W + 400) - 200
            y = (b["y"] + b["vy"] * t + math.cos(t * 0.5 + b["ph"]) * 30) % (H + 400) - 200
            paste(img, b["spr"], x - b["spr"].width / 2, y - b["spr"].height / 2)
        return img

    def finish(self, img, frame_no):
        img.alpha_composite(self.vignette)
        img.alpha_composite(self.grain[frame_no % 4])
        return img


# ---------------------------------------------------------------- audio
SR = 44100


def _env(n, a, r):
    t = np.arange(n) / SR
    return np.minimum(1, t / max(a, 1e-4)) * np.exp(-t * r)


def _lowpass(x, alpha):
    y = np.empty_like(x)
    acc = 0.0
    if np.isscalar(alpha):
        alpha = np.full(len(x), alpha)
    for i in range(len(x)):
        acc += alpha[i] * (x[i] - acc)
        y[i] = acc
    return y


def sfx(name):
    rng = np.random.default_rng(abs(hash(name)) % 1000)
    if name == "whoosh":
        n = int(0.45 * SR)
        noise = rng.standard_normal(n)
        sweep = np.linspace(0, 1, n)
        alpha = 0.02 + 0.35 * np.sin(np.pi * sweep) ** 2
        x = _lowpass(noise, alpha) * np.sin(np.pi * sweep) ** 1.5
        return x * 0.9
    if name == "pop":
        n = int(0.12 * SR)
        t = np.arange(n) / SR
        f = 900 * np.exp(-t * 25) + 250
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 40) * 0.6
    if name == "tick":
        n = int(0.05 * SR)
        t = np.arange(n) / SR
        return np.sin(2 * np.pi * 2200 * t) * np.exp(-t * 120) * 0.5
    if name == "ding":
        n = int(1.4 * SR)
        t = np.arange(n) / SR
        x = sum(a * np.sin(2 * np.pi * f * t) * np.exp(-t * d)
                for f, a, d in [(1046.5, 0.5, 3), (1318.5, 0.35, 3.5), (1568, 0.3, 4), (2093, 0.15, 6)])
        return x * 0.6
    if name == "success":
        out = np.zeros(int(1.2 * SR))
        for k, f in enumerate([783.99, 987.77, 1174.66, 1567.98]):
            n = int(0.9 * SR)
            t = np.arange(n) / SR
            tone = (np.sin(2 * np.pi * f * t) + 0.3 * np.sin(4 * np.pi * f * t)) * np.exp(-t * 5)
            s = int(k * 0.07 * SR)
            out[s:s + n] += tone[: len(out) - s] * 0.3
        return out
    if name == "impact":
        n = int(1.2 * SR)
        t = np.arange(n) / SR
        f = 40 + 110 * np.exp(-t * 18)
        boom = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 3.5)
        crack = _lowpass(rng.standard_normal(n), 0.25) * np.exp(-t * 18)
        return np.tanh((boom * 1.4 + crack * 0.8) * 1.3) * 0.9
    if name == "riser":
        n = int(1.0 * SR)
        t = np.arange(n) / SR
        f = 200 + 1400 * (t / t[-1]) ** 2
        x = np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.25 + _lowpass(rng.standard_normal(n), 0.15) * 0.6
        return x * (t / t[-1]) ** 2 * 0.6
    if name == "type":
        n = int(0.03 * SR)
        t = np.arange(n) / SR
        return rng.standard_normal(n) * np.exp(-t * 200) * 0.35
    if name == "boom_low":
        n = int(2.0 * SR)
        t = np.arange(n) / SR
        return np.sin(2 * np.pi * 45 * t) * np.exp(-t * 1.8) * 0.8
    raise ValueError(name)


def music(duration, style="upbeat", seed=3):
    """Copyright-free loop synthesised from scratch."""
    n = int(duration * SR)
    out = np.zeros(n)
    rng = np.random.default_rng(seed)
    t_all = np.arange(n) / SR
    if style == "upbeat":
        bpm, prog = 118, [[57, 60, 64], [53, 57, 60], [48, 52, 55], [55, 59, 62]]
    elif style == "cinematic":
        bpm, prog = 92, [[50, 53, 57], [46, 50, 53], [43, 46, 50], [45, 49, 52]]
    else:  # dark / mystery
        bpm, prog = 80, [[45, 48, 52], [41, 45, 48], [44, 47, 51], [40, 44, 47]]
    beat = 60 / bpm
    bar = beat * 4
    mtof = lambda m: 440 * 2 ** ((m - 69) / 12)
    # pad
    for i in range(int(duration / bar) + 1):
        chord = prog[i % len(prog)]
        s, e = int(i * bar * SR), min(n, int((i + 1) * bar * SR) + int(0.3 * SR))
        if s >= n:
            break
        t = np.arange(e - s) / SR
        env = np.minimum(1, t / 0.4) * np.minimum(1, (t[-1] - t + 1e-3) / 0.3)
        for m in chord:
            for det in (-0.08, 0.0, 0.08):
                f = mtof(m + 12 if style == "upbeat" else m) * (1 + det / 100)
                out[s:e] += (np.sin(2 * np.pi * f * t) + 0.35 * np.sin(4 * np.pi * f * t + 1)) * env * 0.035
        # bass
        f = mtof(chord[0] - 12)
        out[s:e] += np.sin(2 * np.pi * f * t) * env * (0.16 if style != "dark" else 0.12)
    # drums
    kick_n = int(0.35 * SR)
    kt = np.arange(kick_n) / SR
    kick = np.sin(2 * np.pi * np.cumsum(45 + 120 * np.exp(-kt * 30)) / SR) * np.exp(-kt * 9)
    hat_n = int(0.05 * SR)
    hat = np.diff(rng.standard_normal(hat_n + 1)) * np.exp(-np.arange(hat_n) / SR * 90) * 0.12
    clap_n = int(0.18 * SR)
    clap = _lowpass(rng.standard_normal(clap_n), 0.5) * np.exp(-np.arange(clap_n) / SR * 22) * 0.25
    steps = int(duration / (beat / 2))
    for k in range(steps):
        s = int(k * beat / 2 * SR)
        if s >= n:
            break
        def add(x, g=1.0):
            e = min(n, s + len(x))
            out[s:e] += x[: e - s] * g
        if style == "upbeat":
            if k % 2 == 0:
                add(kick, 0.55)
            add(hat, 1.0 if k % 2 else 0.6)
            if k % 4 == 2:
                add(clap)
        elif style == "cinematic":
            if k % 4 == 0:
                add(kick, 0.5)
            if k % 2 == 1:
                add(hat, 0.5)
        else:
            if k % 8 == 0:
                add(kick, 0.6)
    # dark style: add an eerie high tone
    if style == "dark":
        out += np.sin(2 * np.pi * 1760 * t_all + 3 * np.sin(2 * np.pi * 0.2 * t_all)) * 0.008
    fade = np.minimum(1, t_all / 1.0) * np.minimum(1, (duration - t_all) / 1.5)
    return out * fade


def write_wav(path, data):
    import wave
    peak = np.max(np.abs(data)) or 1
    data = np.tanh(data / peak * 1.1) * 0.89
    pcm = (data * 32767).astype(np.int16)
    stereo = np.repeat(pcm[:, None], 2, axis=1)
    with wave.open(path, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(stereo.tobytes())


# ---------------------------------------------------------------- render
def render(scenes, bg, out_path, music_style="upbeat", music_gain=0.22, brand=None,
           wav_path=None, whip_dur=0.28):
    total = sum(s.dur for s in scenes)
    starts = np.cumsum([0] + [s.dur for s in scenes])

    # ---- audio
    n = int(total * SR) + SR
    mix = music(total + 1, music_style) * music_gain
    mix = np.pad(mix, (0, max(0, n - len(mix))))[:n]
    for i, sc in enumerate(scenes):
        if i > 0 and sc.transition in ("whip", "zoom"):
            x = sfx("whoosh")
            s = int((starts[i] - 0.15) * SR)
            mix[s:s + len(x)] += x[: n - s] * 0.55
        for (t, name, g) in sc.sfx:
            x = sfx(name)
            s = int((starts[i] + t) * SR)
            if s < n:
                mix[s:s + len(x)] += x[: n - s] * g
    wav = wav_path or out_path.replace(".mp4", ".wav")
    write_wav(wav, mix[: int(total * SR)])

    brand_spr = pill_sprite(brand, 30, fg=(255, 255, 255), bg=(0, 0, 0, 110), fnt="xbold", padx=26, pady=12) if brand else None

    ff = subprocess.Popen(
        ["ffmpeg", "-y", "-loglevel", "error",
         "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
         "-i", wav, "-c:v", "libx264", "-pix_fmt", "yuv420p", "-preset", "medium", "-crf", "21",
         "-maxrate", "9M", "-bufsize", "18M", "-profile:v", "high",
         "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "44100", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out_path],
        stdin=subprocess.PIPE)

    nframes = int(total * FPS)
    for fi in range(nframes):
        t = fi / FPS
        i = int(np.searchsorted(starts, t, side="right") - 1)
        i = min(i, len(scenes) - 1)
        sc, lt = scenes[i], t - starts[i]
        frame = bg.frame(t)

        overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        for el in sc.els:
            draw_el(overlay, el, lt)

        if i > 0 and lt < whip_dur and sc.transition != "cut":
            p = ease_in_out(lt / whip_dur)
            prev = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            pt = scenes[i - 1].dur + lt
            for el in scenes[i - 1].els:
                draw_el(prev, el, pt)
            comp = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            if sc.transition == "whip":
                paste(comp, prev, -W * p, 0)
                comp.alpha_composite(overlay, (int(W * (1 - p)), 0))
                blur = int(2 + 40 * math.sin(math.pi * p))
                comp = comp.resize((max(1, W // blur), H), Image.BILINEAR).resize((W, H), Image.BILINEAR)
            else:  # zoom through
                ps = prev.resize((int(W * (1 + 1.5 * p)), int(H * (1 + 1.5 * p))), Image.BILINEAR)
                ps = _apply_alpha(ps, 1 - p)
                paste(comp, ps, (W - ps.width) / 2, (H - ps.height) / 2)
                cs = 0.6 + 0.4 * p
                os_ = overlay.resize((int(W * cs), int(H * cs)), Image.BILINEAR)
                comp.alpha_composite(_apply_alpha(os_, p), (int((W - os_.width) / 2), int((H - os_.height) / 2)))
            overlay = comp
        frame.alpha_composite(overlay)

        # camera: punch zoom + shake
        zoom, ox, oy = 1.0, 0, 0
        for (pt0, strength) in sc.punch:
            if 0 <= lt - pt0 < 0.5:
                zoom += strength * (1 - ease_out_cubic((lt - pt0) / 0.5))
        for (st, sd, amp) in sc.shake:
            if 0 <= lt - st < sd:
                k = 1 - (lt - st) / sd
                ox += math.sin(lt * 90) * amp * k
                oy += math.cos(lt * 77) * amp * k
        zoom += 0.02 + 0.012 * (1 + math.sin(t * 0.8)) / 2  # slight overscan + gentle breathing
        if zoom != 1.0 or ox or oy:
            cw, chh = W / zoom, H / zoom
            x0 = clamp((W - cw) / 2 + ox, 0, W - cw)
            y0 = clamp((H - chh) / 2 + oy, 0, H - chh)
            frame = frame.resize((W, H), Image.BILINEAR, box=(x0, y0, x0 + cw, y0 + chh))
        for ft in sc.flash:
            if 0 <= lt - ft < 0.25:
                a = int(200 * (1 - (lt - ft) / 0.25))
                frame.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, a)))

        frame = bg.finish(frame, fi)
        d = ImageDraw.Draw(frame)
        d.rectangle([0, 0, W, 10], fill=(255, 255, 255, 50))
        d.rectangle([0, 0, int(W * (t / total)), 10], fill=(255, 204, 0))
        if brand_spr:
            frame.alpha_composite(brand_spr, (W // 2 - brand_spr.width // 2, 70))
        ff.stdin.write(frame.convert("RGB").tobytes())
    ff.stdin.close()
    ff.wait()
    return out_path
