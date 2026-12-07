"""YouTube Short (1080x1920) for 'How One Man Erased $40 Billion in a Week'.

Clips come from the film's silent render (film/build/video.mp4), matched to the short's own narration;
layout: blurred fill, the 16:9 clip in the middle, hook title on top, word-group captions below,
and an end card that sends viewers to the full film on the channel.
"""
import json, subprocess, sys
from pathlib import Path
import numpy as np, soundfile as sf

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
FILM = HERE.parent / "film" / "build" / "video.mp4"
FONTS = REPO / ".claude/skills/complete-history-studio/assets/fonts"
sys.path.insert(0, str(REPO / ".claude/skills/complete-history-studio/engine"))
import audio as A  # noqa: E402  (the engine's synthesised score)

sent = json.loads((HERE / "sentences.json").read_text())
words = json.loads((HERE / "words.json").read_text())
VO_END = sent[-1]["end"]
END_CARD = 4.5
TOTAL = round(VO_END + END_CARD, 2)

# (short time where the clip starts, film time to take it from)
CUTS = [(0.0, 38.0),            # $40 billion chart
        (5.5, 23.5),            # crypto conference crowd
        (7.8, 35.2),            # Seoul + "Do Kwon" name card
        (9.6, 180.5),           # Kwon's machine diagram
        (13.9, 184.5),          # dollar bills
        (15.0, 235.2),          # "no bank, no vault"
        (18.9, 288.0),          # 20% chart
        (22.7, 348.0),          # crowd
        (25.1, 513.0),          # death spiral
        (27.5, 596.5),          # cents
        (29.9, 588.5),          # Luna price chart
        (35.7, 620.5),          # Seoul street
        (37.6, 711.5),          # Seoul skyline: "And Do Kwon?"
        (39.1, 800.5),          # Podgorica airport
        (42.2, 829.5),          # passports
        (45.2, 773.8),          # Interpol
        (47.2, 1034.5),         # "15 years"
        (49.1, 72.0)]           # title card, under the end card
B = HERE / "build"; B.mkdir(exist_ok=True)


def run(*a): subprocess.run(a, check=True)


# 1. cut and join the clips (silent)
parts = []
for k, (t0, src) in enumerate(CUTS):
    t1 = CUTS[k + 1][0] if k + 1 < len(CUTS) else TOTAL
    p = B / f"c{k:02d}.mp4"; parts.append(p)
    run("ffmpeg", "-v", "error", "-y", "-ss", str(src), "-i", str(FILM), "-t", f"{t1 - t0:.3f}", "-an",
        "-vf", "fps=30,scale=1920:1080,setsar=1", "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", str(p))
(B / "list.txt").write_text("".join(f"file '{p}'\n" for p in parts))
run("ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(B / "list.txt"), "-c", "copy", str(B / "clips.mp4"))

# 2. audio: narration + the engine's score, ducked, ending on a hit
vo, sr = sf.read(HERE / "vo.wav")
if vo.ndim == 1: vo = np.stack([vo, vo], 1)
if sr != A.SR:
    run("ffmpeg", "-v", "error", "-y", "-i", str(HERE / "vo.wav"), "-ar", str(A.SR), "-ac", "2", str(B / "vo48.wav"))
    vo, sr = sf.read(B / "vo48.wav")
N = int(TOTAL * A.SR)
mus = A.score(N, "heist", [])[:N]
mus = mus / (np.abs(mus).max() + 1e-9)
env = np.full(N, .30); v = np.zeros(N); v[:len(vo)] = np.abs(vo[:N]).mean(1)
k = int(.25 * A.SR); talk = np.convolve(v, np.ones(k) / k, "same") > .01
env[talk] = .12
fade = np.ones(N); f = int(1.5 * A.SR); fade[-f:] = np.linspace(1, 0, f)
env = np.convolve(env, np.ones(k) / k, "same") * fade
mix = mus * env[:, None]; mix[:len(vo)] += vo[:N]
mix = mix / max(1.0, np.abs(mix).max() / .95)
sf.write(B / "mix.wav", mix, A.SR)


# 3. titles, captions and end card as ASS
def ts(t): h = int(t // 3600); m = int(t % 3600 // 60); s = t % 60; return f"{h}:{m:02d}:{s:05.2f}"


style = ("[Script Info]\nScriptType: v4.00+\nPlayResX: 1080\nPlayResY: 1920\nWrapStyle: 0\n\n[V4+ Styles]\n"
         "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, "
         "StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\n"
         "Style: Hook,Bebas Neue,118,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,2,0,1,7,0,8,40,40,170,1\n"
         "Style: Hook2,Bebas Neue,150,&H001A1AD6,&H001A1AD6,&H00FFFFFF,&H00000000,0,0,0,0,100,100,2,0,1,6,0,8,40,40,310,1\n"
         "Style: Cap,Bebas Neue,112,&H00FFFFFF,&H0000D7FF,&H00000000,&H64000000,0,0,0,0,100,100,2,0,1,8,3,5,60,60,0,1\n"
         "Style: End,Bebas Neue,120,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,2,0,1,8,0,5,60,60,0,1\n"
         "Style: EndR,Bebas Neue,96,&H00FFFFFF,&H00FFFFFF,&H001A1AD6,&H001A1AD6,0,0,0,0,100,100,2,0,3,22,0,5,60,60,0,1\n\n"
         "[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n")
ev = []
ev.append(f"Dialogue: 1,{ts(0)},{ts(VO_END)},Hook,,0,0,0,,HOW ONE MAN ERASED")
ev.append(f"Dialogue: 1,{ts(0)},{ts(VO_END)},Hook2,,0,0,0,,$40 BILLION IN A WEEK")
# captions: groups of up to 3 words (break on punctuation), the spoken word in yellow
groups, cur = [], []
for w in words:
    cur.append(w)
    if len(cur) == 3 or w[2][-1] in ".,?!": groups.append(cur); cur = []
if cur: groups.append(cur)
for g in groups:
    for i, w in enumerate(g):
        t0 = w[0]; t1 = g[i + 1][0] if i + 1 < len(g) else w[1] + .12
        txt = " ".join(("{\\c&H0000D7FF&}" + x[2].upper() + "{\\c&H00FFFFFF&}") if j == i else x[2].upper() for j, x in enumerate(g))
        ev.append(f"Dialogue: 2,{ts(t0)},{ts(t1)},Cap,,0,0,0,,{{\\pos(540,1430)}}{txt}")
# end card
e0 = VO_END - .2
ev.append(f"Dialogue: 3,{ts(e0)},{ts(TOTAL)},End,,0,0,0,,{{\\fad(250,0)\\pos(540,330)}}WATCH THE FULL STORY")
ev.append(f"Dialogue: 3,{ts(e0 + .3)},{ts(TOTAL)},EndR,,0,0,0,,{{\\fad(250,0)\\pos(540,1420)}}FULL VIDEO ON MY CHANNEL")
ev.append(f"Dialogue: 3,{ts(e0 + .6)},{ts(TOTAL)},End,,0,0,0,,{{\\fad(250,0)\\fs80\\pos(540,1580)}}TAP THE CHANNEL NAME ABOVE")
(B / "text.ass").write_text(style + "\n".join(ev) + "\n")

# 4. compose 1080x1920: blurred fill, clip in the middle (darkened during the end card), text on top
vf = ("[0:v]split[a][b];"
      "[a]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=28:3,eq=brightness=-0.18[bg];"
      "[b]scale=1080:608[fg];"
      f"[bg][fg]overlay=0:(1920-608)/2-40,"
      f"drawbox=x=0:y=0:w=1080:h=1920:color=black@0.55:t=fill:enable='gte(t,{e0:.2f})',"
      f"ass={B / 'text.ass'}:fontsdir={FONTS}[v]")
run("ffmpeg", "-v", "error", "-y", "-i", str(B / "clips.mp4"), "-i", str(B / "mix.wav"), "-filter_complex", vf,
    "-map", "[v]", "-map", "1:a", "-t", str(TOTAL), "-c:v", "libx264", "-preset", "medium", "-crf", "19",
    "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11",
    "-movflags", "+faststart", str(HERE / "short.mp4"))
print("wrote", HERE / "short.mp4", TOTAL, "s")
