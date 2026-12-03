"""Generate a vertical (1080x1920) "Top 5 Trending Roblox Games" short.

All visuals are drawn procedurally (no third-party art/logos) and the
background beat is synthesized, so the output is free of copyrighted assets.

Usage:  python3 make_short.py [output.mp4]
Requires: Pillow, numpy, ffmpeg on PATH.
"""
import math
import os
import random
import subprocess
import sys
import wave

import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "roblox_trending_short.mp4")
BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

# (start, end, kind, data)
GAMES = [
    (5, "BROOKHAVEN RP", "The all-time visits KING", "80 BILLION+ visits", (255, 92, 168), (60, 10, 50)),
    (4, "BLOX FRUITS", "Anime combat legend", "#2 most visited ever", (255, 170, 40), (60, 30, 5)),
    (3, "ESCAPE TSUNAMI\nFOR BRAINROTS", "Topping the live charts!", "Everyone is jumping in", (40, 200, 255), (5, 30, 70)),
    (2, "STEAL A\nBRAINROT", "The fastest climber", "~26.7 BILLION visits", (140, 255, 90), (10, 50, 15)),
    (1, "DONT SPLASH", "The new BREAKOUT hit", "~10 MILLION visits / day", (255, 60, 60), (70, 5, 5)),
]
INTRO, SEG, OUTRO = 3.0, 5.5, 4.0
DUR = INTRO + SEG * len(GAMES) + OUTRO
NFRAMES = int(DUR * FPS)
BPM = 128
BEAT = 60 / BPM

_font_cache = {}


def font(size, bold=True):
    key = (size, bold)
    if key not in _font_cache:
        _font_cache[key] = ImageFont.truetype(BOLD if bold else REG, size)
    return _font_cache[key]


def ease_out_back(x):
    x = max(0.0, min(1.0, x))
    c1, c3 = 1.70158, 2.70158
    return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2


def ease_out(x):
    x = max(0.0, min(1.0, x))
    return 1 - (1 - x) ** 3


def lerp_col(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


# ---------------------------------------------------------------- background
random.seed(7)
CUBES = [
    dict(x=random.uniform(0, W), y=random.uniform(0, H), s=random.uniform(40, 130),
         v=random.uniform(60, 220), rot=random.uniform(0, 360), vr=random.uniform(-90, 90),
         a=random.randint(40, 110))
    for _ in range(26)
]


def draw_background(img, t, accent, dark):
    d = ImageDraw.Draw(img)
    # vertical gradient
    top, bot = dark, lerp_col(dark, accent, 0.35)
    for y in range(0, H, 8):
        d.rectangle([0, y, W, y + 8], fill=lerp_col(top, bot, y / H))
    # moving diagonal stripes
    over = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    od = ImageDraw.Draw(over)
    off = (t * 120) % 160
    for i in range(-20, 30):
        x0 = i * 160 + off
        od.polygon([(x0, 0), (x0 + 60, 0), (x0 + 60 - H * 0.5, H), (x0 - H * 0.5, H)],
                   fill=accent + (18,))
    # falling rotating blocks (blocky "studs" vibe)
    for c in CUBES:
        y = (c["y"] + c["v"] * t) % (H + 300) - 150
        ang = math.radians(c["rot"] + c["vr"] * t)
        s = c["s"]
        pts = [(c["x"] + s * math.cos(ang + k * math.pi / 2) * 0.707,
                y + s * math.sin(ang + k * math.pi / 2) * 0.707) for k in range(4)]
        od.polygon(pts, fill=accent + (c["a"] // 2,), outline=(255, 255, 255, c["a"]), width=4)
        od.ellipse([c["x"] - s * 0.12, y - s * 0.12, c["x"] + s * 0.12, y + s * 0.12],
                   fill=(255, 255, 255, c["a"] // 2))
    img.alpha_composite(over)


def text_center(d, cx, cy, txt, f, fill, stroke=8, stroke_fill=(0, 0, 0), spacing=10):
    d.multiline_text((cx, cy), txt, font=f, fill=fill, anchor="mm", align="center",
                     stroke_width=stroke, stroke_fill=stroke_fill, spacing=spacing)


def pop_text(img, cx, cy, txt, size, fill, p, stroke=10, rot=0):
    """Render text on its own layer and scale it in with an overshoot."""
    sc = ease_out_back(p)
    if sc <= 0.02:
        return
    f = font(size)
    tmp = Image.new("RGBA", (W, int(size * 3.2 * (txt.count("\n") + 1))), (0, 0, 0, 0))
    text_center(ImageDraw.Draw(tmp), W // 2, tmp.height // 2, txt, f, fill, stroke=stroke)
    tw, th = max(1, int(tmp.width * sc)), max(1, int(tmp.height * sc))
    tmp = tmp.resize((tw, th), Image.LANCZOS)
    if rot:
        tmp = tmp.rotate(rot, expand=True, resample=Image.BICUBIC)
    img.alpha_composite(tmp, (int(cx - tmp.width / 2), int(cy - tmp.height / 2)))


def pill(img, cx, cy, txt, size, bg, fg, p):
    if p <= 0:
        return
    f = font(size)
    d0 = ImageDraw.Draw(img)
    bw = d0.textlength(txt, font=f) + 80
    bh = size + 50
    slide = (1 - ease_out(p)) * 700
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    x0 = cx - bw / 2 + slide
    ld.rounded_rectangle([x0 + 10, cy - bh / 2 + 12, x0 + bw + 10, cy + bh / 2 + 12], 40, fill=(0, 0, 0, 150))
    ld.rounded_rectangle([x0, cy - bh / 2, x0 + bw, cy + bh / 2], 40, fill=bg + (255,),
                         outline=(255, 255, 255, 255), width=6)
    ld.text((x0 + bw / 2, cy), txt, font=f, fill=fg, anchor="mm")
    img.alpha_composite(layer)


def progress_bar(d, t, accent):
    d.rounded_rectangle([60, 70, W - 60, 92], 11, fill=(255, 255, 255, 70))
    d.rounded_rectangle([60, 70, 60 + (W - 120) * min(1, t / DUR), 92], 11, fill=accent)


def frame(i):
    t = i / FPS
    beat_phase = (t % BEAT) / BEAT
    pulse = math.exp(-beat_phase * 6)  # 1 on beat, decays

    if t < INTRO:
        accent, dark = (255, 200, 0), (20, 10, 60)
    elif t < INTRO + SEG * len(GAMES):
        g = GAMES[int((t - INTRO) // SEG)]
        accent, dark = g[4], g[5]
    else:
        accent, dark = (170, 90, 255), (25, 5, 55)

    img = Image.new("RGBA", (W, H), dark + (255,))
    draw_background(img, t, accent, dark)
    d = ImageDraw.Draw(img)

    if t < INTRO:
        lt = t
        pop_text(img, W / 2, 560, "TOP 5", 230, (255, 220, 0), lt / 0.5, rot=-4 * math.sin(t * 3))
        pop_text(img, W / 2, 820, "TRENDING\nROBLOX GAMES", 98, (255, 255, 255), (lt - 0.3) / 0.5)
        pill(img, W / 2, 1150, "Everyone is playing these now!", 54, (255, 60, 90), (255, 255, 255), (lt - 0.8) / 0.4)
        pop_text(img, W / 2, 1450, "DEC 2026", 80, (255, 220, 0), (lt - 1.2) / 0.4, stroke=8)
    elif t < INTRO + SEG * len(GAMES):
        idx = int((t - INTRO) // SEG)
        lt = (t - INTRO) - idx * SEG
        rank, name, line, stat, acc, _ = GAMES[idx]
        # flash at segment start
        if lt < 0.15:
            d.rectangle([0, 0, W, H], fill=(255, 255, 255, int(255 * (1 - lt / 0.15))))
        # giant rank number with beat bounce
        size = int(420 * (1 + 0.06 * pulse))
        pop_text(img, W / 2, 520, f"#{rank}", size, acc, lt / 0.45, stroke=16,
                 rot=6 * math.sin(lt * 2.5))
        pop_text(img, W / 2, 940, name, 104 if "\n" not in name else 96, (255, 255, 255), (lt - 0.35) / 0.45)
        pill(img, W / 2, 1260, line, 58, acc, (0, 0, 0), (lt - 0.9) / 0.4)
        pill(img, W / 2, 1430, stat, 58, (20, 20, 20), (255, 255, 255), (lt - 1.4) / 0.4)
        if rank == 1 and lt > 2.2:
            pop_text(img, W / 2, 1650, "NUMBER ONE!", 90, (255, 230, 0), (lt - 2.2) / 0.4,
                     rot=5 * math.sin(t * 8))
    else:
        lt = t - INTRO - SEG * len(GAMES)
        pop_text(img, W / 2, 620, "WHICH ONE\nIS YOUR\nFAVORITE?", 130, (255, 255, 255), lt / 0.5)
        pill(img, W / 2, 1150, "Comment below!", 70, (255, 220, 0), (0, 0, 0), (lt - 0.6) / 0.4)
        pill(img, W / 2, 1340, "FOLLOW for more", 70, (255, 40, 80), (255, 255, 255), (lt - 1.1) / 0.4)
        pop_text(img, W / 2, 1600, "Like  |  Share  |  Subscribe", 56, (255, 255, 255), (lt - 1.6) / 0.4, stroke=6)

    progress_bar(d, t, accent + (255,))
    d.text((W / 2, H - 90), "Rankings: public charts, Dec 2026 - live counts change daily",
           font=font(28, bold=False), fill=(255, 255, 255, 170), anchor="mm")

    # camera shake on transitions
    out = img.convert("RGB")
    seg_t = (t - INTRO) % SEG if INTRO <= t < INTRO + SEG * len(GAMES) else 9
    if seg_t < 0.25:
        amp = 18 * (1 - seg_t / 0.25)
        out = out.transform(out.size, Image.AFFINE,
                            (1, 0, random.uniform(-amp, amp), 0, 1, random.uniform(-amp, amp)),
                            fillcolor=dark)
    return out


# ---------------------------------------------------------------- audio
def make_audio(path, sr=44100):
    n = int(DUR * sr)
    tt = np.arange(n) / sr
    out = np.zeros(n)

    def add(sig, start):
        s = int(start * sr)
        e = min(n, s + len(sig))
        if s < n:
            out[s:e] += sig[: e - s]

    kl = np.arange(int(0.35 * sr)) / sr
    kick = np.sin(2 * np.pi * (50 + 120 * np.exp(-kl * 25)) * kl) * np.exp(-kl * 9) * 0.9
    hl = np.arange(int(0.06 * sr)) / sr
    rng = np.random.default_rng(1)
    hat = rng.uniform(-1, 1, len(hl)) * np.exp(-hl * 70) * 0.18
    sl = np.arange(int(0.2 * sr)) / sr
    snare = (rng.uniform(-1, 1, len(sl)) * 0.5 + np.sin(2 * np.pi * 190 * sl) * 0.5) * np.exp(-sl * 18) * 0.45

    roots = [55.0, 43.65, 65.41, 49.0]  # A1 F1 C2 G1 - simple loop
    nbeats = int(DUR / BEAT) + 1
    for b in range(nbeats):
        st = b * BEAT
        if st < INTRO - BEAT * 2 and b % 2:  # sparser intro
            continue
        add(kick, st)
        add(hat, st + BEAT / 2)
        if b % 2 == 1:
            add(snare, st)
        # bass: 8th notes
        f = roots[(b // 4) % 4]
        bl = np.arange(int(BEAT / 2 * sr)) / sr
        bass = np.sign(np.sin(2 * np.pi * f * 2 * bl)) * 0.12 * np.exp(-bl * 6)
        add(bass, st)
        add(bass, st + BEAT / 2)
    # synth lead arpeggio
    scale = [440, 523.25, 659.25, 783.99]
    for k in range(int(DUR / (BEAT / 2))):
        st = k * BEAT / 2
        if st < INTRO:
            continue
        f = scale[k % 4] * (1 if (k // 16) % 2 == 0 else 0.89)
        ll = np.arange(int(BEAT / 2 * sr)) / sr
        add(np.sin(2 * np.pi * f * ll) * np.exp(-ll * 10) * 0.08, st)
    # whoosh + riser at each transition
    wl = np.arange(int(0.5 * sr)) / sr
    whoosh = rng.uniform(-1, 1, len(wl)) * np.sin(np.pi * wl / wl[-1]) * 0.35
    whoosh = np.convolve(whoosh, np.ones(12) / 12, mode="same")
    for k in range(len(GAMES) + 1):
        add(whoosh, INTRO + k * SEG - 0.4)
    # fade out
    fade = np.clip((DUR - tt) / 1.5, 0, 1)
    out *= fade
    out = np.tanh(out * 1.2) * 0.85
    pcm = (out * 32767).astype(np.int16)
    with wave.open(path, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(pcm.tobytes())


def main():
    wav = OUT + ".wav"
    make_audio(wav)
    proc = subprocess.Popen(
        ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
         "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", wav,
         "-c:v", "libx264", "-preset", "medium", "-crf", "22", "-pix_fmt", "yuv420p",
         "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", OUT],
        stdin=subprocess.PIPE)
    for i in range(NFRAMES):
        proc.stdin.write(frame(i).tobytes())
        if i % 150 == 0:
            print(f"frame {i}/{NFRAMES}", flush=True)
    proc.stdin.close()
    proc.wait()
    os.remove(wav)
    print("wrote", OUT)


if __name__ == "__main__":
    main()
