#!/usr/bin/env python3
"""Render the final 9:16 Reel from scene images + voiceover + word timestamps.

Pipeline: upscale stills -> Ken Burns clips -> xfade transitions -> graphic badges
-> kinetic ASS captions (active word highlight) -> synthesized music + SFX -> mix -> final_reel.mp4
"""
import json, math, os, subprocess, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
IMG = os.path.join(HERE, "scenes")
WORK = os.path.join(HERE, "build")
os.makedirs(WORK, exist_ok=True)
W, H, FPS, SR = 1080, 1920, 30, 44100
T = 0.30  # transition length
FONT = "/usr/share/fonts/opentype/inter/Inter-Black.otf"

def sh(cmd):
    subprocess.run(cmd, check=True)

words = json.load(open(os.path.join(HERE, "word_timestamps.json")))
VO_END = words[-1]["end"]
TOTAL = round(VO_END + 0.9, 2)

def wstart(word, after=0.0, nth=0):
    hits = [x["start"] for x in words if x["word"] == word and x["start"] >= after]
    return hits[nth]

# ---- shot list: (image, start time, motion, transition-into-next)
cuts = [
    ("s01.png", 0.0,                         "in",    "zoomin"),
    ("s02.png", wstart("One"),               "out",   "slideleft"),
    ("s03.png", wstart("And"),               "panr",  "smoothup"),
    ("s04.png", wstart("cookie") - 0.25,     "in",    "slideleft"),
    ("s05.png", wstart("extra") - 0.2,       "panl",  "fadeblack"),
    ("s06.png", wstart("More"),              "up",    "circleopen"),
    ("s07.png", wstart("You"),               "in",    "slideup"),
    ("s08.png", wstart("Smear"),             "rot",   "zoomin"),
    ("s09.png", wstart("Fifteen"),           "out",   "smoothleft"),
    ("s10.png", wstart("Same"),              "in",    None),
]
starts = [c[1] for c in cuts] + [TOTAL]

# ---- 1. Ken Burns clips (supersampled 2x for smooth motion)
def kb_clip(i, img, motion, start, end):
    first, last = i == 0, i == len(cuts) - 1
    a = start if first else start - T / 2
    b = end if last else end + T / 2
    dur = b - a
    n = int(round(dur * FPS))
    big = os.path.join(WORK, f"big_{i:02d}.png")
    im = Image.open(os.path.join(IMG, img)).convert("RGB").resize((W * 2, H * 2), Image.LANCZOS)
    im = im.filter(ImageFilter.UnsharpMask(radius=2, percent=60, threshold=2))
    im.save(big)
    z0, z1 = {"in": (1.0, 1.18), "out": (1.18, 1.0), "panr": (1.12, 1.12), "panl": (1.12, 1.12),
              "up": (1.1, 1.22), "rot": (1.05, 1.2)}[motion]
    zexpr = f"{z0}+({z1}-{z0})*on/{n}"
    if motion == "panr":
        x = f"(iw-iw/zoom)*on/{n}"
    elif motion == "panl":
        x = f"(iw-iw/zoom)*(1-on/{n})"
    else:
        x = "(iw-iw/zoom)/2"
    y = f"(ih-ih/zoom)*(1-on/{n})" if motion == "up" else "(ih-ih/zoom)/2"
    out = os.path.join(WORK, f"clip_{i:02d}.mp4")
    sh(["ffmpeg", "-y", "-loglevel", "error", "-loop", "1", "-i", big, "-vf",
        f"zoompan=z='{zexpr}':x='{x}':y='{y}':d={n}:s={W}x{H}:fps={FPS},"
        "eq=saturation=1.08:contrast=1.04,vignette=PI/6,format=yuv420p",
        "-frames:v", str(n), "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", out])
    return out, dur

clips = [kb_clip(i, c[0], c[2], starts[i], starts[i + 1]) for i, c in enumerate(cuts)]

# ---- 2. xfade chain
inputs, fc, prev, acc = [], [], "0:v", clips[0][1]
for i, (p, d) in enumerate(clips):
    inputs += ["-i", p]
for i in range(1, len(clips)):
    off = acc - T
    lab = f"v{i}"
    fc.append(f"[{prev}][{i}:v]xfade=transition={cuts[i-1][3]}:duration={T}:offset={off:.3f}[{lab}]")
    prev, acc = lab, off + clips[i][1]
base = os.path.join(WORK, "base.mp4")
sh(["ffmpeg", "-y", "-loglevel", "error", *inputs, "-filter_complex", ";".join(fc), "-map", f"[{prev}]",
    "-t", f"{TOTAL}", "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", base])

# ---- 3. graphic badges (PNG overlays)
def badge(name, lines, fill, fg=(0, 0, 0), size=(900, 300)):
    im = Image.new("RGBA", size, (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([12, 18, size[0] - 6, size[1] - 6], radius=48, fill=(0, 0, 0, 120))
    d.rounded_rectangle([0, 0, size[0] - 18, size[1] - 24], radius=48, fill=fill + (255,))
    y = 26
    for txt, fs in lines:
        f = ImageFont.truetype(FONT, fs)
        d.text(((size[0] - 18) / 2, y), txt, font=f, fill=fg, anchor="ma")
        y += fs + 14
    p = os.path.join(WORK, name)
    im.save(p)
    return p

def ring_frames():
    """Animated calorie ring: 0 -> 13% fill, saved as PNG sequence."""
    d = os.path.join(WORK, "ring"); os.makedirs(d, exist_ok=True)
    f_big, f_sm = ImageFont.truetype(FONT, 96), ImageFont.truetype(FONT, 38)
    n = 30
    for k in range(n + 1):
        pct = 13 * min(1, k / n)
        im = Image.new("RGBA", (420, 470), (0, 0, 0, 0)); dr = ImageDraw.Draw(im)
        dr.ellipse([20, 20, 400, 400], fill=(0, 0, 0, 150))
        dr.arc([40, 40, 380, 380], 0, 360, fill=(255, 255, 255, 90), width=30)
        dr.arc([40, 40, 380, 380], -90, -90 + 360 * pct / 100, fill=(255, 205, 0, 255), width=30)
        dr.text((210, 210), f"{pct:.0f}%", font=f_big, fill=(255, 205, 0), anchor="mm")
        dr.text((210, 445), "OF DAILY CALORIES", font=f_sm, fill=(255, 255, 255), anchor="mm",
                stroke_width=5, stroke_fill=(0, 0, 0))
        im.save(os.path.join(d, f"r{k:03d}.png"))
    return os.path.join(d, "r%03d.png")

b59 = badge("b59.png", [("59%", 150), ("OF U.S. DOGS ARE OVERWEIGHT", 44)], (255, 205, 0))
bcta = badge("bcta.png", [("COMMENT", 70), ("“LICK” → DM LINK", 82)], (255, 255, 255), size=(900, 260))
bdis = badge("bdis.png", [("General info only. Ask your vet about your dog's ideal weight.", 30)],
             (20, 20, 20), fg=(235, 235, 235), size=(1000, 90))
ring = ring_frames()

t59, tcta, tring = wstart("More"), wstart("Comment"), wstart("One")
tdis0, tdis1 = wstart("extra"), wstart("You")
ov = os.path.join(WORK, "overlaid.mp4")
fc = (
    f"[1:v]format=rgba,fade=in:st=0:d=0.2:alpha=1[r];"
    f"[0:v][r]overlay=x=(W-w)/2:y=170:enable='between(t,{tring+0.15},{tring+3.6})'[v1];"
    f"[2:v]format=rgba,fade=in:st={t59}:d=0.25:alpha=1[b1];"
    f"[v1][b1]overlay=x=(W-w)/2+9:y=200:enable='between(t,{t59},{tdis1-0.1})'[v2];"
    f"[3:v]format=rgba,fade=in:st={tcta}:d=0.2:alpha=1[b2];"
    f"[v2][b2]overlay=x=(W-w)/2+9:y=190:enable='gte(t,{tcta})'[v3];"
    f"[v3][4:v]overlay=x=(W-w)/2:y=H-190:enable='between(t,{tdis0},{tdis1})'[v]"
)
sh(["ffmpeg", "-y", "-loglevel", "error", "-i", base,
    "-framerate", "30", "-itsoffset", f"{tring+0.15}", "-i", ring,
    "-loop", "1", "-i", b59, "-loop", "1", "-i", bcta, "-loop", "1", "-i", bdis,
    "-filter_complex", fc, "-map", "[v]", "-t", f"{TOTAL}", "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", ov])

# ---- 4. kinetic captions (ASS): 2-3 words per chunk, active word yellow, pop-in
def ass_t(t):
    cs = int(round(t * 100)); h, cs = divmod(cs, 360000); m, cs = divmod(cs, 6000); s, cs = divmod(cs, 100)
    return f"{h}:{m:02d}:{s:02d}.{cs:02d}"

clean = lambda w: w.upper()
chunks, cur = [], []
for k, x in enumerate(words):
    cur.append(x)
    end_sent = x["word"][-1:] in ".?!," or (k + 1 < len(words) and words[k + 1]["start"] - x["end"] > 0.25)
    if len(cur) == 3 or (len(cur) >= 2 and end_sent) or (end_sent and len(x["word"]) > 7):
        chunks.append(cur); cur = []
if cur: chunks.append(cur)

# punctuation is not in edge-tts boundaries; re-derive from script for nicer breaks is overkill -> fine.
YEL, WHT = "&H0000D7FF&", "&H00FFFFFF&"
ass = [
    "[Script Info]", "ScriptType: v4.00+", f"PlayResX: {W}", f"PlayResY: {H}", "WrapStyle: 2", "",
    "[V4+ Styles]",
    "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
    "Style: Cap,Inter Black,96,&H00FFFFFF,&H00FFFFFF,&H00000000,&H96000000,1,0,0,0,100,100,0,0,1,9,4,5,60,60,0,1",
    "", "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text",
]
for ci, ch in enumerate(chunks):
    c_end = chunks[ci + 1][0]["start"] if ci + 1 < len(chunks) else TOTAL
    c_end = min(c_end, ch[-1]["end"] + 0.6) if ci + 1 < len(chunks) else TOTAL
    for wi, w in enumerate(ch):
        s = w["start"] if wi else ch[0]["start"]
        e = ch[wi + 1]["start"] if wi + 1 < len(ch) else c_end
        parts = []
        for wj, w2 in enumerate(ch):
            col = YEL if wj == wi else WHT
            parts.append(f"{{\\c{col}}}{clean(w2['word'])}")
        anim = "{\\fscx70\\fscy70\\t(0,90,\\fscx100\\fscy100)}" if wi == 0 else ""
        ass.append(f"Dialogue: 0,{ass_t(s)},{ass_t(e)},Cap,,0,0,0,,{{\\pos(540,1330)}}{anim}{' '.join(parts)}")
ass_path = os.path.join(WORK, "captions.ass")
open(ass_path, "w").write("\n".join(ass) + "\n")

video = os.path.join(WORK, "video_captioned.mp4")
sh(["ffmpeg", "-y", "-loglevel", "error", "-i", ov, "-vf", f"ass={ass_path}:fontsdir=/usr/share/fonts/opentype/inter",
    "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", video])

# ---- 5. audio: synthesized music + SFX
rng = np.random.default_rng(3)
def wav(path, x):
    x = np.clip(x, -1, 1); y = (x * 32767).astype(np.int16)
    if y.ndim == 1: y = np.stack([y, y], 1)
    with wave.open(path, "wb") as f:
        f.setnchannels(2); f.setsampwidth(2); f.setframerate(SR); f.writeframes(y.tobytes())

def env(n, a=0.005, r=0.3):
    t = np.arange(n) / SR
    return np.minimum(1, t / a) * np.exp(-t / r)

def note(freq, dur, kind="pluck", vol=1.0):
    n = int(dur * SR); t = np.arange(n) / SR
    if kind == "pluck":
        x = (np.sin(2*np.pi*freq*t) + 0.4*np.sin(4*np.pi*freq*t) + 0.15*np.sin(6*np.pi*freq*t)) * env(n, 0.003, 0.18)
    elif kind == "pad":
        x = sum(np.sin(2*np.pi*freq*m*t + m) / m for m in (1, 2, 3)) * np.minimum(1, t/0.3) * np.minimum(1, (dur - t)/0.3)
    elif kind == "bass":
        x = np.sin(2*np.pi*freq*t) * env(n, 0.005, 0.35)
    return x * vol

def mtof(m): return 440 * 2 ** ((m - 69) / 12)

BPM = 112; beat = 60 / BPM
N = int(TOTAL * SR) + SR
music = np.zeros(N)
def add(x, t, buf=music):
    i = int(t * SR); j = min(len(buf), i + len(x)); buf[i:j] += x[: j - i]
prog = [(60, [60, 64, 67]), (67, [59, 62, 67]), (69, [57, 60, 64]), (65, [57, 60, 65])]  # C G Am F
warm_t = wstart("You")
t, bar = 0.0, 0
while t < TOTAL:
    root, chord = prog[bar % 4]
    warm = t >= warm_t
    for c in chord:  # pad
        add(note(mtof(c), 4 * beat, "pad", 0.05 if not warm else 0.07), t)
    add(note(mtof(root - 24), 2 * beat, "bass", 0.35), t); add(note(mtof(root - 24), 2 * beat, "bass", 0.3), t + 2 * beat)
    arp = chord + [chord[1] + 12, chord[2] + 12, chord[1] + 12, chord[0] + 12, chord[2]]
    for k in range(8):  # eighth-note arpeggio pluck
        if warm or k % 2 == 0 or k in (3, 7):
            add(note(mtof(arp[k % len(arp)] + 12), 0.4, "pluck", 0.16 if not warm else 0.13), t + k * beat / 2)
    for k in range(4):  # kick + hat
        n_k = int(0.18 * SR); tk = np.arange(n_k) / SR
        add(np.sin(2*np.pi*(50 + 90*np.exp(-tk*30))*tk) * np.exp(-tk*18) * 0.5, t + k * beat)
        hat = rng.standard_normal(int(0.04 * SR)) * env(int(0.04 * SR), 0.001, 0.012) * 0.08
        add(np.diff(hat, prepend=0), t + k * beat + beat / 2)
    t += 4 * beat; bar += 1
fade = np.ones(N); fl = int(1.2 * SR); end_i = int(TOTAL * SR)
fade[end_i - fl:end_i] = np.linspace(1, 0, fl); fade[end_i:] = 0
music *= fade / (np.abs(music).max() + 1e-9) * 0.8
mus_p = os.path.join(WORK, "music.wav"); wav(mus_p, music)

sfx = np.zeros(N)
def whoosh(dur=0.45, vol=0.35):
    n = int(dur * SR); x = rng.standard_normal(n); out = np.zeros(n); a = 0.0
    for i in range(n):  # sweeping one-pole lowpass
        c = 0.02 + 0.5 * math.sin(math.pi * i / n) ** 2
        a += c * (x[i] - a); out[i] = a
    return out * np.sin(np.pi * np.arange(n) / n) ** 2 * vol / (np.abs(out).max() + 1e-9)
def ding(f=1568, dur=0.8, vol=0.25):
    n = int(dur * SR); t = np.arange(n) / SR
    return (np.sin(2*np.pi*f*t) + 0.5*np.sin(2*np.pi*f*2.01*t) + 0.25*np.sin(2*np.pi*f*3.02*t)) * env(n, 0.002, 0.25) * vol
def popf(vol=0.3):
    n = int(0.09 * SR); t = np.arange(n) / SR
    return np.sin(2*np.pi*(900 - 5000*t)*t) * env(n, 0.001, 0.03) * vol
W_ = whoosh()
for c in cuts[1:]:
    add(W_, c[1] - 0.3, sfx)
add(ding(1318, vol=0.22), 0.05, sfx); add(ding(1975, vol=0.16), 0.13, sfx)  # cash-register ding
add(popf(), tring + 0.15, sfx); add(popf(), t59, sfx)
for w in ("toast", "cookie", "ham"):
    add(popf(0.25), wstart(w), sfx)
add(ding(1760, 0.6, 0.2), tcta, sfx); add(ding(2349, 0.6, 0.16), tcta + 0.12, sfx)  # notification
sfx_p = os.path.join(WORK, "sfx.wav"); wav(sfx_p, sfx)

final = os.path.join(HERE, "final_reel.mp4")
af = (
    "[1:a]aresample=44100,loudnorm=I=-15:TP=-1.5:LRA=7,asplit=2[vo][sc];"
    "[2:a]volume=-21dB[mu];"
    "[mu][sc]sidechaincompress=threshold=0.03:ratio=6:attack=15:release=300[duck];"
    "[3:a]volume=-6dB[fx];"
    "[vo][duck][fx]amix=inputs=3:normalize=0:duration=longest,alimiter=limit=0.95[a]"
)
sh(["ffmpeg", "-y", "-loglevel", "error", "-i", video, "-i", os.path.join(HERE, "voiceover.mp3"),
    "-i", mus_p, "-i", sfx_p, "-filter_complex", af, "-map", "0:v", "-map", "[a]",
    "-t", f"{TOTAL}", "-r", str(FPS), "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", final])
print("rendered", final, TOTAL, "s")
