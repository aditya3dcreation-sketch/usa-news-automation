"""Synthesise the soundtrack (no voice): footsteps, door creak, outdoor birds/wind,
indoor room tone + light reverb. Uses only numpy; writes a 48 kHz stereo WAV.

Usage: python3 make_audio.py steps.json out.wav
"""
import json, sys, wave
import numpy as np

SR = 48000
rng = np.random.default_rng(3)
cfg = json.load(open(sys.argv[1]))
OUT = sys.argv[2]
DUR = cfg["duration"] + 0.5
N = int(DUR * SR)
INSIDE = cfg["inside_from"]


def fft_filter(x, lo=None, hi=None):
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1 / SR)
    g = np.ones_like(f)
    if lo:
        g *= 1 / np.sqrt(1 + (lo / np.maximum(f, 1)) ** 4)
    if hi:
        g *= 1 / np.sqrt(1 + (f / hi) ** 4)
    return np.fft.irfft(X * g, len(x))


def env(n, attack, decay):
    t = np.arange(n) / SR
    return np.minimum(t / attack, 1.0) * np.exp(-t / decay)


def place(buf, sig, t, gain=1.0, pan=0.0):
    i = int(t * SR)
    if i >= len(buf):
        return
    sig = sig[: len(buf) - i]
    buf[i:i + len(sig), 0] += sig * gain * (1 - pan) ** 0.5
    buf[i:i + len(sig), 1] += sig * gain * (1 + pan) ** 0.5


def footstep(surface):
    n = int(0.35 * SR)
    out = np.zeros(n)
    hits = [(0.0, 1.0), (rng.uniform(0.05, 0.08), 0.6)]          # heel, then toe
    for off, a in hits:
        m = n - int(off * SR)
        t = np.arange(m) / SR
        if surface == "wood":
            noise = fft_filter(rng.standard_normal(m), 120, 2500) * env(m, 0.001, 0.018)
            thump = np.sin(2 * np.pi * rng.uniform(85, 110) * t) * env(m, 0.002, 0.035)
            knock = np.sin(2 * np.pi * rng.uniform(380, 460) * t) * env(m, 0.001, 0.012) * 0.4
            s = 0.8 * noise + 1.2 * thump + knock
        else:  # stone / gravel path outside: grittier, brighter, shorter thump
            grit = rng.standard_normal(m) * (rng.random(m) < 0.25)
            noise = fft_filter(grit, 400, 7000) * env(m, 0.002, 0.045)
            thump = np.sin(2 * np.pi * 70 * t) * env(m, 0.002, 0.025)
            s = 1.0 * noise + 0.7 * thump
        out[int(off * SR):] += s * a
    return out / np.max(np.abs(out)) * rng.uniform(0.75, 1.0)


def door_creak(dur):
    n = int(dur * SR)
    t = np.arange(n) / SR
    f0 = 170 + 90 * np.sin(2 * np.pi * 0.7 * t) + 25 * fft_filter(rng.standard_normal(n), None, 6)
    phase = 2 * np.pi * np.cumsum(f0) / SR
    # stick-slip: bursts of a buzzy sawtooth
    saw = ((phase / (2 * np.pi)) % 1.0) * 2 - 1
    grain = (np.sin(2 * np.pi * 9 * t + 3 * np.sin(2 * np.pi * 2.3 * t)) > 0.2).astype(float)
    grain = fft_filter(grain, None, 60)
    s = fft_filter(saw, 300, 3500) * grain
    fade = np.minimum(t / 0.15, 1) * np.minimum((dur - t) / 0.3, 1)
    latch = np.zeros(n)
    m = int(0.06 * SR)
    latch[:m] = fft_filter(rng.standard_normal(m), 800, 6000) * env(m, 0.0005, 0.008) * 3
    return s * fade * 0.5 + latch


def birds(dur):
    n = int(dur * SR)
    out = np.zeros((n, 2))
    t0 = 0.3
    while t0 < dur - 1:
        notes = rng.integers(2, 6)
        base = rng.uniform(2800, 4500)
        pan = rng.uniform(-0.8, 0.8)
        for k in range(notes):
            d = rng.uniform(0.06, 0.14)
            m = int(d * SR)
            tt = np.arange(m) / SR
            f = base + rng.uniform(-600, 900) * (tt / d) + 300 * np.sin(2 * np.pi * 30 * tt)
            ph = 2 * np.pi * np.cumsum(f) / SR
            s = np.sin(ph) * np.sin(np.pi * tt / d) ** 2
            place(out, s, t0 + k * (d + 0.04), rng.uniform(0.04, 0.09), pan)
        t0 += rng.uniform(0.8, 2.8)
    return out


def reverb_ir(seconds=0.5):
    n = int(seconds * SR)
    t = np.arange(n) / SR
    ir = rng.standard_normal(n) * np.exp(-t / (seconds / 6.9) * 1.0)
    ir = fft_filter(ir, 200, 5000)
    ir[0] = 0
    return ir / np.sum(np.abs(ir)) * 25


def convolve(x, ir):
    L = len(x) + len(ir)
    return np.fft.irfft(np.fft.rfft(x, L) * np.fft.rfft(ir, L), L)[: len(x)]


t = np.arange(N) / SR
inside = 1 / (1 + np.exp(-(t - INSIDE) * 2.5))         # 0 outside -> 1 inside

# ambience
wind = fft_filter(rng.standard_normal(N), 60, 500)
wind *= 0.5 + 0.5 * fft_filter(rng.standard_normal(N), None, 0.3) * 8
wind = wind / np.max(np.abs(wind)) * 0.05
room = fft_filter(rng.standard_normal(N), 40, 300)
room = room / np.max(np.abs(room)) * 0.018
mix = np.zeros((N, 2))
outdoor_gain = 1 - 0.8 * inside                          # glass dims outside sound
for c in range(2):
    mix[:, c] += wind * outdoor_gain + room * inside
mix += birds(DUR) * outdoor_gain[:, None]

# door
d0, d1 = cfg["door_open"]
place(mix, door_creak(d1 - d0 + 0.3), d0 - 0.05, 0.45, -0.2)

# footsteps (dry + reverb indoors)
dry = np.zeros((N, 2))
for i, s in enumerate(cfg["steps"]):
    pan = -0.12 if i % 2 == 0 else 0.12
    place(dry, footstep(s["surface"]), s["t"] + rng.uniform(-0.01, 0.01), 0.55, pan)
ir = reverb_ir(0.6)
wet = np.stack([convolve(dry[:, c], ir) for c in range(2)], 1) * (0.15 + 0.35 * inside)[:, None]
mix += dry + wet

# master: fade in/out, soft limit, normalise to about -1 dBFS
fade = np.minimum(t / 1.0, 1) * np.minimum((DUR - t) / 2.0, 1)
mix *= fade[:, None]
mix = np.tanh(mix * 1.5) / 1.5
mix = mix / np.max(np.abs(mix)) * 0.89
pcm = (mix * 32767).astype(np.int16)
with wave.open(OUT, "wb") as w:
    w.setnchannels(2)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes(pcm.tobytes())
print("wrote", OUT, round(DUR, 2), "s,", len(cfg["steps"]), "footsteps")
