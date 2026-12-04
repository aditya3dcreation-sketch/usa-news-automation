#!/usr/bin/env python3
"""Build "The Passenger Seat" vertical video (1080x1920, 30 fps, 5:00).

Steps (run all with no arguments, or name steps: voice music cards assemble):
  voice     Synthesize narration with Kokoro TTS -> build/narration.wav and
            subtitles timed to the real audio -> build/subtitles.ass / .srt
  music     Synthesize a soft placeholder music bed -> build/music.wav
  cards     Render a storyboard card per shot -> build/cards/shotNN.png
  assemble  Cut every shot to its exact duration (real clip if present in
            clips/shotNN.mp4|mov, else the card), burn subtitles, mix
            narration + ducked music (+ optional sfx) -> output/*.mp4

Drop-in overrides (all optional, relative to the production folder):
  clips/shot01.mp4 ... clips/shot37.mp4  AI-generated footage per shot
  audio/narration.wav                    a real voice recording (replaces TTS)
  audio/music.(wav|mp3)                  licensed music (replaces synth bed)
  audio/sfx.(wav|mp3)                    a full-length 5:00 sound-effects stem
"""
import json, math, os, re, subprocess, sys, textwrap, glob

HERE = os.path.dirname(os.path.abspath(__file__))
PROD = os.path.dirname(HERE)
BUILD = os.path.join(PROD, "build")
OUT = os.path.join(PROD, "output")
W, H, FPS, TOTAL = 1080, 1920, 30, 300.0
SR = 48000
VOICE = os.environ.get("TTS_VOICE", "am_michael")
KOKORO_DIR = os.environ.get("KOKORO_DIR", os.path.join(PROD, "models"))

shots = json.load(open(os.path.join(HERE, "shots.json")))
narr = json.load(open(os.path.join(HERE, "narration.json")))


def run(cmd):
    print("+", " ".join(cmd[:6]), "..." if len(cmd) > 6 else "")
    subprocess.run(cmd, check=True)


def first(*patterns):
    for p in patterns:
        hits = sorted(glob.glob(os.path.join(PROD, p)))
        if hits:
            return hits[0]
    return None


# ---------------------------------------------------------------- subtitles
def fmt_srt(t):
    ms = int(round(t * 1000)); h, ms = divmod(ms, 3600000); m, ms = divmod(ms, 60000); s, ms = divmod(ms, 1000)
    return f"{h:02}:{m:02}:{s:02},{ms:03}"


def fmt_ass(t):
    cs = int(round(t * 100)); h, cs = divmod(cs, 360000); m, cs = divmod(cs, 6000); s, cs = divmod(cs, 100)
    return f"{h}:{m:02}:{s:02}.{cs:02}"


def write_subs(cues):
    with open(os.path.join(BUILD, "subtitles.srt"), "w") as f:
        for i, (a, b, text) in enumerate(cues, 1):
            f.write(f"{i}\n{fmt_srt(a)} --> {fmt_srt(b)}\n{text.replace('|', chr(10))}\n\n")
    # Bold white, black outline, centred; baseline at ~68% of frame height.
    head = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 2

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,DejaVu Sans,62,&H00FFFFFF,&H00FFFFFF,&H00000000,&H66000000,-1,0,0,0,100,100,0,0,1,6,3,2,60,60,{int(H*0.32)},1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    with open(os.path.join(BUILD, "subtitles.ass"), "w") as f:
        f.write(head)
        for a, b, text in cues:
            f.write(f"Dialogue: 0,{fmt_ass(a)},{fmt_ass(b)},Cap,,0,0,0,,{{\\fad(90,90)}}{text.replace('|', chr(92) + 'N')}\n")


def estimated_cues():
    """Fallback timing (word-count based) when no TTS timing is available."""
    cues = []
    for sc in narr:
        for w in sc["windows"]:
            wc = [len(l.replace("|", " ").split()) + 0.8 for l in w["lines"]]
            t, span = w["start"], w["end"] - w["start"]
            for l, n in zip(w["lines"], wc):
                d = span * n / sum(wc); cues.append((t, t + d - 0.08, l)); t += d
    return cues


# ---------------------------------------------------------------- voice
def step_voice():
    import numpy as np, soundfile as sf
    real = first("audio/narration.wav")
    if real:
        print("Using recorded narration:", real, "(subtitles use estimated timing; nudge in your editor)")
        write_subs(estimated_cues())
        return
    from kokoro_onnx import Kokoro
    k = Kokoro(os.path.join(KOKORO_DIR, "kokoro-v1.0.onnx"), os.path.join(KOKORO_DIR, "voices-v1.0.bin"))
    track = np.zeros(int(TOTAL * SR), dtype=np.float32)
    cues, report = [], []
    for sc in narr:
        for w in sc["windows"]:
            span = w["end"] - w["start"]
            speed = 0.9
            for _ in range(4):
                clips = []
                for line in w["lines"]:
                    a, sr = k.create(line.replace("|", " ").replace("“", '"').replace("”", '"'),
                                     voice=VOICE, speed=speed, lang="en-us")
                    a = np.interp(np.arange(0, len(a) * SR / sr) * sr / SR, np.arange(len(a)), a).astype(np.float32)
                    clips.append(a)
                gaps = [0.65 if l.rstrip().endswith(("…", ".”", "?”")) else 0.35 for l in w["lines"]]
                need = sum(len(c) for c in clips) / SR + sum(gaps[:-1])
                if need <= span or speed >= 1.08:
                    break
                speed = min(1.08, speed * need / span + 0.01)
            if need > span:  # tighten pauses before letting speech overrun its window
                speech = sum(len(c) for c in clips) / SR
                f = max(0.35, (span - speech) / max(1e-6, sum(gaps[:-1])))
                gaps = [g * f for g in gaps]
                need = speech + sum(gaps[:-1])
            # spread spare time evenly between lines so the window is filled naturally
            spare = max(0.0, span - need)
            extra = spare * 0.5 / max(1, len(clips) - 1) if len(clips) > 1 else 0
            t = w["start"]
            for c, g, line in zip(clips, gaps, w["lines"]):
                i = int(t * SR); seg = c[: max(0, len(track) - i)]
                track[i:i + len(seg)] += seg
                d = len(c) / SR
                cues.append((t, t + d + 0.15, line))
                t += d + g + extra
            report.append(f"{w['start']:6.1f}-{w['end']:6.1f}s speed {speed:.2f} speech {need:5.1f}s / window {span:4.1f}s"
                          + ("  ** OVERRUN" if need > span else ""))
    # light loudness normalisation (peak -3 dBFS)
    track *= (10 ** (-3 / 20)) / max(1e-6, float(np.abs(track).max()))
    sf.write(os.path.join(BUILD, "narration.wav"), track, SR)
    # keep cues from overlapping
    for i in range(len(cues) - 1):
        a, b, l = cues[i]
        cues[i] = (a, min(b, cues[i + 1][0] - 0.04), l)
    write_subs(cues)
    print("\n".join(report))


# ---------------------------------------------------------------- music
def step_music():
    import numpy as np, soundfile as sf
    n = int(TOTAL * SR); t = np.arange(n) / SR
    out = np.zeros(n, dtype=np.float32)
    bpm = 72; beat = 60 / bpm; bar = beat * 4
    hz = lambda m: 440 * 2 ** ((m - 69) / 12)
    # D  Bm  G  A  (MIDI chord tones, low pad voicing)
    prog = [[50, 57, 62, 66], [47, 54, 59, 62], [43, 50, 55, 59], [45, 52, 57, 61]]
    arp = [[74, 78, 81, 78], [71, 74, 78, 74], [67, 71, 74, 71], [69, 73, 76, 73]]

    def env_at(x):  # scene-level music level (linear)
        pts = [(0, .55), (15, .6), (45, .65), (75, .5), (80, .45), (105, .7), (150, .6), (172, .45),
               (175, 0), (199.8, 0), (200, .5), (225, .65), (240, .9), (262, 1.0), (280, .7), (296, .5), (300, 0)]
        xs, ys = zip(*pts); return np.interp(x, xs, ys)

    nbars = int(TOTAL / bar) + 1
    for bi in range(nbars):
        c = bi % 4; t0 = bi * bar
        i0, i1 = int(t0 * SR), min(n, int((t0 + bar * 1.6) * SR))
        if i0 >= n: break
        tt = t[i0:i1] - t0
        pad_env = np.minimum(1, tt / 1.2) * np.exp(-np.maximum(0, tt - bar) / 0.6)
        pad = sum(np.sin(2 * np.pi * hz(m) * tt) + 0.25 * np.sin(4 * np.pi * hz(m) * tt) for m in prog[c])
        out[i0:i1] += 0.05 * pad_env * pad
        if t0 < 1.5: continue
        for k, m in enumerate(arp[c]):  # soft "felt piano" arpeggio
            s = t0 + k * beat; j0 = int(s * SR); j1 = min(n, j0 + int(3 * SR))
            if j0 >= n: break
            ts = t[j0:j1] - s; f = hz(m)
            note = (np.sin(2 * np.pi * f * ts) + .3 * np.sin(4 * np.pi * f * ts) + .1 * np.sin(6 * np.pi * f * ts))
            out[j0:j1] += 0.07 * note * np.exp(-ts * 2.2) * np.minimum(1, ts / 0.008)
    # single piano note re-entry after "He just ran out of time."
    s = 200.0; j0 = int(s * SR); ts = t[j0:j0 + 6 * SR] - s
    out[j0:j0 + len(ts)] += 0.12 * np.sin(2 * np.pi * hz(74) * ts) * np.exp(-ts * .8)
    out *= env_at(t).astype(np.float32)
    # gentle low-pass smoothing + stereo-ish widening via short delay
    k = np.ones(8) / 8; out = np.convolve(out, k, mode="same").astype(np.float32)
    st = np.stack([out, np.concatenate([np.zeros(int(.012 * SR)), out[:-int(.012 * SR)]])], 1)
    st *= (10 ** (-6 / 20)) / max(1e-6, float(np.abs(st).max()))
    sf.write(os.path.join(BUILD, "music.wav"), st, SR)


# ---------------------------------------------------------------- cards
def step_cards():
    from PIL import Image, ImageDraw, ImageFont
    os.makedirs(os.path.join(BUILD, "cards"), exist_ok=True)
    B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
    R = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
    F = lambda p, s: ImageFont.truetype(p, s)
    tint = {"R0": (58, 46, 36), "R1": (58, 46, 36), "R2": (34, 48, 60), "R3": (34, 52, 58),
            "R4": (36, 54, 52), "R5": (40, 60, 52), "R6": (64, 56, 30)}
    for s in shots:
        code = next((c for c in tint if c in s["stage"]), None)
        top = tint.get(code, (40, 40, 46))
        img = Image.new("RGB", (W, H)); d = ImageDraw.Draw(img)
        for y in range(H):  # vertical gradient
            k = y / H; d.line([(0, y), (W, y)], fill=tuple(int(c * (1 - .75 * k)) for c in top))
        mm = lambda x: f"{int(x // 60)}:{int(x % 60):02}"
        d.text((70, 150), "THE PASSENGER SEAT  ·  ANIMATIC", font=F(B, 30), fill=(200, 200, 190))
        d.text((70, 210), f"SHOT {s['id']:02}", font=F(B, 120), fill=(255, 255, 255))
        title, fs = re.sub(r"\s*\(.*\)$", "", s["scene"]), 36
        while d.textlength(title, font=F(B, fs)) > W - 140: fs -= 1
        d.text((70, 360), title, font=F(B, fs), fill=(255, 214, 120))
        d.text((70, 415), f"{mm(s['start'])}–{mm(s['end'])}   ·   {s['end'] - s['start']} s   ·   {s['stage']}",
               font=F(R, 34), fill=(220, 220, 215))
        d.line([(70, 480), (W - 70, 480)], fill=(255, 255, 255), width=2)
        y = 510
        for label, key, size, lines in (("VISUAL", "visual", 36, 9), ("CAMERA", "camera", 30, 3), ("LIGHT", "lighting", 30, 2)):
            if not s.get(key): continue
            d.text((70, y), label, font=F(B, 26), fill=(255, 214, 120)); y += 38
            wrap = textwrap.wrap(s[key].replace("**", ""), width=int(1880 / size))
            if len(wrap) > lines: wrap = wrap[:lines]; wrap[-1] = wrap[-1].rstrip(" ,.") + "…"
            for ln in wrap:
                d.text((70, y), ln, font=F(R, size), fill=(240, 240, 235)); y += int(size * 1.3)
            y += 22
            if y > 1180: break
        if s.get("sfx"):
            sfx = textwrap.wrap("SFX: " + s["sfx"].replace("*", ""), width=52)[:2]
            for i, ln in enumerate(sfx):
                d.text((70, 1660 + i * 38), ln, font=F(R, 28), fill=(190, 190, 185))
        d.text((70, 1760), f"Replace with clips/shot{s['id']:02}.mp4", font=F(B, 28), fill=(140, 200, 255))
        # progress bar
        d.rectangle([0, H - 14, W, H], fill=(30, 30, 30))
        d.rectangle([0, H - 14, int(W * s["end"] / TOTAL), H], fill=(255, 214, 120))
        img.save(os.path.join(BUILD, "cards", f"shot{s['id']:02}.png"))


# ---------------------------------------------------------------- assemble
def step_assemble():
    seg_dir = os.path.join(BUILD, "segments"); os.makedirs(seg_dir, exist_ok=True); os.makedirs(OUT, exist_ok=True)
    enc = ["-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "-r", str(FPS), "-an"]
    listfile = os.path.join(seg_dir, "list.txt"); real = 0
    with open(listfile, "w") as lf:
        for s in shots:
            dur = s["end"] - s["start"]; seg = os.path.join(seg_dir, f"shot{s['id']:02}.mp4")
            clip = first(f"clips/shot{s['id']:02}.mp4", f"clips/shot{s['id']:02}.mov")
            if clip:
                real += 1
                vf = (f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps={FPS},"
                      f"tpad=stop_mode=clone:stop_duration={dur},trim=duration={dur},setsar=1")
                run(["ffmpeg", "-y", "-v", "error", "-i", clip, "-vf", vf, "-t", str(dur)] + enc + [seg])
            else:
                card = os.path.join(BUILD, "cards", f"shot{s['id']:02}.png")
                fade = f"fade=in:st=0:d=0.25,fade=out:st={dur - 0.25}:d=0.25,setsar=1"
                run(["ffmpeg", "-y", "-v", "error", "-loop", "1", "-framerate", str(FPS), "-i", card,
                     "-vf", fade, "-t", str(dur)] + enc + [seg])
            lf.write(f"file '{seg}'\n")
    silent = os.path.join(BUILD, "video_silent.mp4")
    run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", listfile, "-c", "copy", silent])

    narration = first("audio/narration.wav") or os.path.join(BUILD, "narration.wav")
    music = first("audio/music.wav", "audio/music.mp3") or os.path.join(BUILD, "music.wav")
    sfx = first("audio/sfx.wav", "audio/sfx.mp3")
    inputs = ["-i", silent, "-i", narration, "-i", music] + (["-i", sfx] if sfx else [])
    fc = ("[1:a]aformat=sample_rates=48000:channel_layouts=stereo,volume=1.0,asplit=2[vo][key];"
          "[2:a]aformat=sample_rates=48000:channel_layouts=stereo,volume=0.55[mus];"
          "[mus][key]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=400[duck];")
    if sfx:
        fc += "[3:a]aformat=sample_rates=48000:channel_layouts=stereo,volume=0.8[fx];[vo][duck][fx]amix=inputs=3:normalize=0[mix];"
    else:
        fc += "[vo][duck]amix=inputs=2:normalize=0[mix];"
    fc += "[mix]loudnorm=I=-14:TP=-1.5:LRA=11[a];"
    ass = os.path.join(BUILD, "subtitles.ass").replace(":", r"\:")
    fc += f"[0:v]ass='{ass}'[v]"
    name = "the_passenger_seat_final.mp4" if real == len(shots) else "the_passenger_seat_animatic.mp4"
    final = os.path.join(OUT, name)
    run(["ffmpeg", "-y", "-v", "error"] + inputs + ["-filter_complex", fc, "-map", "[v]", "-map", "[a]",
         "-c:v", "libx264", "-preset", "medium", "-crf", "21", "-pix_fmt", "yuv420p", "-r", str(FPS),
         "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-t", str(TOTAL), "-movflags", "+faststart", final])
    print(f"\nDone: {final}  ({real}/{len(shots)} shots use real clips)")


STEPS = {"voice": step_voice, "music": step_music, "cards": step_cards, "assemble": step_assemble}
if __name__ == "__main__":
    os.makedirs(BUILD, exist_ok=True)
    for name in sys.argv[1:] or list(STEPS):
        print(f"== {name}"); STEPS[name]()
