"""Generate Hindi voiceover (offline Piper voice via sherpa-onnx), a procedural
background beat + SFX, and a timeline.json that the motion-graphics renderer uses.

usage: python make_audio.py <episode_dir> <voice_model_dir> [speed]
"""
import json, sys, os
import numpy as np
import soundfile as sf
import warnings
warnings.filterwarnings("ignore")
from piper import PiperVoice, SynthesisConfig

ep_dir, model_dir = sys.argv[1], sys.argv[2]
speed = float(sys.argv[3]) if len(sys.argv) > 3 else 1.08
SR = 44100
GAP = 0.22          # pause between segments (s)
LEAD_IN = 0.35      # silence before first word

script = json.load(open(os.path.join(ep_dir, "script.json"), encoding="utf-8"))
onnx = [f for f in os.listdir(model_dir) if f.endswith(".onnx")][0]
pv = PiperVoice.load(os.path.join(model_dir, onnx))
syn = SynthesisConfig(length_scale=1 / speed, noise_scale=0.6, noise_w_scale=0.8)


def synth(text):
    chunks = list(pv.synthesize(text, syn_config=syn))
    sr = chunks[0].sample_rate
    gap = np.zeros(int(0.12 * sr), np.float32)  # small breath between sentences
    parts = []
    for c in chunks:
        parts += [c.audio_float_array.astype(np.float32), gap]
    return np.concatenate(parts[:-1]), sr


def resample(x, src, dst):
    if src == dst:
        return x
    n = int(len(x) * dst / src)
    return np.interp(np.linspace(0, len(x) - 1, n), np.arange(len(x)), x).astype(np.float32)


def trim(x, thr=0.01):
    idx = np.where(np.abs(x) > thr)[0]
    if len(idx) == 0:
        return x
    return x[max(0, idx[0] - 400): idx[-1] + 2000]


voice_parts, timeline, t = [np.zeros(int(LEAD_IN * SR), np.float32)], [], LEAD_IN
for seg in script["segments"]:
    y, ysr = synth(seg["voice"])
    x = trim(resample(y, ysr, SR))
    dur = len(x) / SR
    timeline.append({**seg, "start": round(t, 3), "end": round(t + dur, 3)})
    voice_parts += [x, np.zeros(int(GAP * SR), np.float32)]
    t += dur + GAP
    print(f"{seg['id']:8s} {dur:5.2f}s")

voice = np.concatenate(voice_parts)
voice = voice / (np.max(np.abs(voice)) + 1e-9) * 0.92
total = len(voice) / SR + 1.2  # hold on end card
N = int(total * SR)
voice = np.pad(voice, (0, N - len(voice)))

# ---------- simple voice polish: gentle presence boost + light compression ----------
def compress(x, thr=0.35, ratio=3.0):
    y = x.copy()
    m = np.abs(y) > thr
    y[m] = np.sign(y[m]) * (thr + (np.abs(y[m]) - thr) / ratio)
    return y / (np.max(np.abs(y)) + 1e-9) * 0.95
voice = compress(voice)

# ---------- procedural lo-fi / tech beat ----------
rng = np.random.default_rng(7)
bpm = 100
beat = 60 / bpm
tt = np.arange(N) / SR
music = np.zeros(N, np.float32)

def env(n, a=0.005, d=0.25):
    e = np.exp(-np.arange(n) / SR / d)
    ai = int(a * SR)
    e[:ai] *= np.linspace(0, 1, ai)
    return e

def add(buf, sig, at):
    i = int(at * SR)
    if i >= len(buf):
        return
    j = min(len(buf), i + len(sig))
    buf[i:j] += sig[: j - i]

kick_n = int(0.35 * SR)
k_t = np.arange(kick_n) / SR
kick = np.sin(2 * np.pi * (45 + 90 * np.exp(-k_t * 25)) * k_t) * np.exp(-k_t * 9)
hat_n = int(0.06 * SR)
hat = rng.normal(0, 1, hat_n) * np.exp(-np.arange(hat_n) / SR * 70)
hat = np.diff(hat, prepend=0)  # crude high-pass
clap_n = int(0.2 * SR)
clap = rng.normal(0, 1, clap_n) * np.exp(-np.arange(clap_n) / SR * 22)

# chord progression (Am - F - C - G) as soft pads
chords = [[57, 60, 64], [53, 57, 60], [48, 52, 55], [55, 59, 62]]
bar = beat * 4
n_bars = int(total / bar) + 1
for b in range(n_bars):
    t0 = b * bar
    notes = chords[b % 4]
    n = int(bar * SR)
    ts = np.arange(n) / SR
    pad = sum(np.sin(2 * np.pi * 440 * 2 ** ((m - 69) / 12) * ts) +
              0.3 * np.sin(2 * np.pi * 880 * 2 ** ((m - 69) / 12) * ts) for m in notes)
    pad *= np.minimum(1, ts / 0.3) * np.minimum(1, (bar - ts) / 0.3)
    add(music, 0.05 * pad.astype(np.float32), t0)
    # bass
    bass_f = 440 * 2 ** ((notes[0] - 12 - 69) / 12)
    for q in range(4):
        bn = int(beat * 0.9 * SR)
        bts = np.arange(bn) / SR
        add(music, 0.16 * np.sin(2 * np.pi * bass_f * bts) * env(bn, 0.01, 0.25), t0 + q * beat)
    for q in range(4):
        if q in (0, 2):  # kick on 1 & 3
            add(music, 0.55 * kick, t0 + q * beat)
        if q == 2:
            add(music, 0.3 * kick, t0 + q * beat + beat * 0.75)
        if q in (1, 3):
            add(music, 0.18 * clap, t0 + q * beat)
        add(music, 0.08 * hat, t0 + q * beat + beat / 2)
        add(music, 0.05 * hat, t0 + q * beat)

# ---------- SFX: whoosh at every scene change + pop at letter reveals ----------
sfx = np.zeros(N, np.float32)
wn = int(0.45 * SR)
w = rng.normal(0, 1, wn)
w = np.convolve(w, np.ones(12) / 12, mode="same") * np.sin(np.linspace(0, np.pi, wn)) ** 2
for seg in timeline[1:]:
    add(sfx, 0.35 * w, seg["start"] - 0.3)
pn = int(0.12 * SR)
pt = np.arange(pn) / SR
pop = np.sin(2 * np.pi * (900 - 500 * pt / 0.12) * pt) * np.exp(-pt * 35)
for seg in timeline:
    if seg["scene"] in ("letter", "cta"):
        add(sfx, 0.4 * pop, seg["start"] + 0.05)
# riser into the hook impact
add(sfx, 0.5 * pop, LEAD_IN)

# ---------- sidechain-style ducking of music under the voice ----------
win = int(0.08 * SR)
voice_env = np.convolve(np.abs(voice), np.ones(win) / win, mode="same")
duck = 1 - 0.55 * np.clip(voice_env / 0.08, 0, 1)
fade = np.minimum(1, tt / 0.5) * np.minimum(1, (total - tt) / 1.0)
mix = voice * 1.0 + music * duck * 0.55 * fade + sfx
mix = mix / (np.max(np.abs(mix)) + 1e-9) * 0.97

out = os.path.join(ep_dir, "build")
os.makedirs(out, exist_ok=True)
sf.write(os.path.join(out, "voiceover_only.wav"), voice, SR)
sf.write(os.path.join(out, "mix.wav"), mix.astype(np.float32), SR)
json.dump({"duration": round(total, 3), "fps": 30, "keyword": script["comment_keyword"],
           "series": script["series"], "episode": script["episode"], "segments": timeline},
          open(os.path.join(out, "timeline.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(f"total {total:.2f}s")
