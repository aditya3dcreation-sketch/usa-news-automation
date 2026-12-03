#!/usr/bin/env python3
"""Sound design for a film: music bed with cuts + synthesized sound effects.

Everything is synthesised here with numpy (royalty-free by construction).
The film script describes the soundtrack as a JSON "audio spec":

{
  "duration": 20, "bpm": 84, "seed": 7,
  "music": [                       # sections covering the timeline
    {"a": 0,    "b": 6.2,  "mode": "calm"},             # pad + piano, no beat
    {"a": 6.2,  "b": 10.5, "mode": "full"},             # + soft beat
    {"a": 10.5, "b": 12.6, "mode": "silent", "stop": "tape"},  # music dies (tape-stop)
    {"a": 12.6, "b": 17.2, "mode": "muffled"},          # low-passed, like under water
    {"a": 17.2, "b": 20,   "mode": "silent", "stop": "hard"}   # hard cut
  ],
  "sfx": [ {"t": 0.4, "kind": "ping"}, {"t": 10.9, "kind": "heartbeat", "dur": 1.8}, ... ]
}

SFX kinds: firework, tear, tick, poof, thud, ping, alarm, swipe, whoosh, heartbeat, ring, impact, riser, shatter, drone, crowd,
           buzz, scribble, bell, powerdown, door, snap

  python3 tools/sound.py --spec audio.json --out out/film.wav
"""
import argparse
import json
import wave

import numpy as np

SR = 44100
CHORDS = [[57, 60, 64], [53, 57, 60], [48, 52, 55], [55, 59, 62]]  # Am F C G
RNG = np.random.default_rng(7)


# ---------------------------------------------------------------- helpers
def hz(n):
    return 440.0 * 2 ** ((n - 69) / 12)


def tt(dur):
    return np.arange(int(dur * SR)) / SR


def env(n, attack, release):
    e = np.ones(n)
    a, r = min(n, int(attack * SR)), min(n, int(release * SR))
    if a:
        e[:a] = np.linspace(0, 1, a)
    if r:
        e[n - r:] *= np.linspace(1, 0, r)
    return e


def add(buf, start, sig, pan=0.5):
    """Mix mono `sig` into stereo `buf` at `start` seconds."""
    s = int(start * SR)
    if s >= len(buf) or s + len(sig) <= 0:
        return
    if s < 0:
        sig, s = sig[-s:], 0
    sig = sig[: len(buf) - s]
    buf[s:s + len(sig), 0] += sig * (1 - pan) * 2 * 0.5 ** 0.5
    buf[s:s + len(sig), 1] += sig * pan * 2 * 0.5 ** 0.5


def band(x, lo=0.0, hi=None):
    """FFT band-pass (mono or stereo along axis 0)."""
    X = np.fft.rfft(x, axis=0)
    f = np.fft.rfftfreq(len(x), 1 / SR)
    m = (f >= lo) & ((f <= hi) if hi else True)
    # soft edges to avoid ringing
    if hi:
        m = m * 1.0 + ((f > hi) & (f < hi * 1.5)) * (1 - (f - hi) / (hi * 0.5))
    m = m.astype(float)
    if x.ndim == 2:
        m = m[:, None]
    return np.fft.irfft(X * m, n=len(x), axis=0)


def noise(dur):
    return RNG.uniform(-1, 1, int(dur * SR))


def sweep(f0, f1, dur):
    t = tt(dur)
    f = f0 * (f1 / f0) ** (t / dur)
    return np.sin(2 * np.pi * np.cumsum(f) / SR)


# ---------------------------------------------------------------- music bed
def music_stems(dur, bpm, seed):
    rng = np.random.default_rng(seed)
    n = int(dur * SR)
    pad = np.zeros((n, 2))
    beat = np.zeros((n, 2))
    beat_len = 60.0 / bpm
    bar = beat_len * 4
    for i in range(int(np.ceil(dur / bar))):
        ch = CHORDS[i % len(CHORDS)]
        t = tt(bar + 2.0)
        e = env(len(t), 1.4, 2.0)
        for note in ch + [ch[0] - 12]:
            f = hz(note)
            for det, pan in ((-0.12, 0.2), (0.12, 0.8)):
                w = np.sin(2 * np.pi * f * (1 + det / 100) * t) + 0.25 * np.sin(2 * np.pi * 2 * f * t)
                add(pad, i * bar, 0.03 * w * e, pan)
        for b in range(4):  # piano-like plucks
            if rng.random() < 0.25:
                continue
            note = ch[rng.integers(0, 3)] + 12 * int(rng.integers(1, 3))
            f, t2 = hz(note), tt(2.5)
            w = np.sin(2 * np.pi * f * t2) + 0.3 * np.sin(4 * np.pi * f * t2) + 0.1 * np.sin(6 * np.pi * f * t2)
            add(pad, i * bar + b * beat_len, 0.10 * w * np.exp(-t2 * 2.2) * env(len(t2), 0.005, 0.3), rng.uniform(0.3, 0.7))
        for b in range(4):  # soft kick + tick
            k = sweep(110, 42, 0.35) * np.exp(-tt(0.35) * 9)
            add(beat, i * bar + b * beat_len, 0.32 * k)
            if b % 2 == 1:
                h = band(noise(0.08), 6000) * np.exp(-tt(0.08) * 50)
                add(beat, i * bar + b * beat_len, 0.06 * h, 0.6)
    return pad, beat


def tape_stop(src, start, dur=0.7):
    """Playback of `src` from `start` slowing down to a halt over `dur` seconds."""
    s = int(start * SR)
    m = int(dur * SR)
    rate = np.linspace(1, 0, m) ** 1.5
    pos = s + np.cumsum(rate)
    pos = np.clip(pos, 0, len(src) - 2)
    i = pos.astype(int)
    fr = (pos - i)[:, None]
    out = src[i] * (1 - fr) + src[i + 1] * fr
    return out * env(m, 0, 0.15)[:, None]


# ---------------------------------------------------------------- sound effects
def sfx(kind, dur=None):
    """Returns (mono signal, gain). Duration-based effects use `dur`."""
    if kind == 'ping':  # phone notification
        t = tt(0.6)
        s = (np.sin(2 * np.pi * 1568 * t) * (t < 0.09) + np.sin(2 * np.pi * 2093 * t) * (t >= 0.09))
        return s * np.exp(-t * 7) * env(len(t), 0.003, 0.05), 0.22
    if kind == 'alarm':
        d = dur or 1.5
        t = tt(d)
        gate = ((t * 8) % 2 < 1) & ((t * 2) % 2 < 1.2)
        return np.sign(np.sin(2 * np.pi * 2900 * t)) * 0.4 * gate, 0.08
    if kind == 'swipe':
        d = 0.22
        return band(noise(d), 1500, 7000) * np.sin(np.pi * tt(d) / d) ** 2, 0.20
    if kind == 'whoosh':
        d = dur or 0.7
        return band(noise(d), 300, 3000) * np.sin(np.pi * tt(d) / d) ** 3, 0.35
    if kind == 'heartbeat':
        d = dur or 2.0
        out = np.zeros(int(d * SR) + SR)
        for k in range(int(d / 0.85) + 1):
            for off, g in ((0.0, 1.0), (0.24, 0.7)):
                th = sweep(70, 32, 0.25) * np.exp(-tt(0.25) * 14) * g
                s = int((k * 0.85 + off) * SR)
                out[s:s + len(th)] += th
        return out, 0.9
    if kind == 'ring':  # tinnitus-like ringing
        d = dur or 2.0
        t = tt(d)
        return np.sin(2 * np.pi * 3900 * t) * env(len(t), 0.4, 0.8), 0.035
    if kind == 'impact':
        boom = sweep(90, 28, 1.6) * np.exp(-tt(1.6) * 2.8)
        hit = band(noise(1.6), 0, 900) * np.exp(-tt(1.6) * 12)
        return boom + 0.6 * hit, 0.85
    if kind == 'riser':  # ends exactly at t + dur
        d = dur or 1.0
        t = tt(d)
        e = (t / d) ** 3
        return (band(noise(d), 2000) * 0.7 + 0.3 * sweep(180, 1400, d)) * e, 0.45
    if kind == 'shatter':
        out = np.zeros(int(1.5 * SR))
        for _ in range(40):
            s = int(RNG.uniform(0, 0.5) * SR)
            g = band(noise(0.2), 3000) * np.exp(-tt(0.2) * RNG.uniform(15, 40))
            out[s:s + len(g)] += g * RNG.uniform(0.3, 1)
        return out, 0.25
    if kind == 'drone':
        d = dur or 4.0
        t = tt(d)
        trem = 0.6 + 0.4 * np.sin(2 * np.pi * 0.5 * t)
        s = np.sin(2 * np.pi * 55 * t) + 0.5 * np.sin(2 * np.pi * 82.4 * t) + 0.3 * np.sin(2 * np.pi * 110.5 * t)
        return s * trem * env(len(t), 1.2, 1.0), 0.18
    if kind == 'crowd':
        d = dur or 3.0
        return band(noise(d), 400, 3500) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.7 * tt(d))) * env(int(d * SR), 0.4, 1.0), 0.12
    if kind == 'buzz':  # phone vibrating on a table: two short buzzes
        t = tt(0.9)
        gate = ((t < 0.25) | ((t > 0.45) & (t < 0.7))).astype(float)
        return (np.sign(np.sin(2 * np.pi * 150 * t)) * 0.5 + np.sin(2 * np.pi * 300 * t) * 0.3) * gate * env(len(t), 0.01, 0.05), 0.12
    if kind == 'scribble':  # pencil on paper
        d = dur or 2.0
        n = band(noise(d), 2500, 9000)
        strokes = (np.sin(2 * np.pi * 3.3 * tt(d)) > -0.2).astype(float) * (0.6 + 0.4 * np.sin(2 * np.pi * 7 * tt(d)))
        return n * strokes * env(int(d * SR), 0.05, 0.2), 0.10
    if kind == 'bell':  # school bell / chime
        t = tt(2.5)
        s = sum(np.sin(2 * np.pi * f * t) * a for f, a in ((880, 1), (1320, 0.5), (2200, 0.25)))
        return s * np.exp(-t * 1.8) * env(len(t), 0.005, 0.2), 0.12
    if kind == 'powerdown':  # phone dying: three falling tones
        out = np.zeros(int(1.2 * SR))
        for k, f in enumerate((880, 660, 440)):
            t = tt(0.3)
            sg = np.sin(2 * np.pi * f * t) * np.exp(-t * 6)
            st = int(k * 0.3 * SR)
            out[st:st + len(sg)] += sg
        return out, 0.18
    if kind == 'door':  # door closing thud
        th = sweep(120, 50, 0.5) * np.exp(-tt(0.5) * 10) + 0.4 * band(noise(0.5), 0, 600) * np.exp(-tt(0.5) * 25)
        return th, 0.6
    if kind == 'snap':  # cable snapping
        s_ = band(noise(0.4), 1500) * np.exp(-tt(0.4) * 30) + 0.5 * sweep(1200, 200, 0.4) * np.exp(-tt(0.4) * 12)
        return s_, 0.4
    if kind == 'firework':  # distant whistle up, then a boom + crackle
        out = np.zeros(int(2.2 * SR))
        wh = sweep(900, 2400, 0.6) * np.linspace(0.2, 1, int(0.6 * SR)) * 0.25
        out[:len(wh)] += wh
        bt = int(0.62 * SR)
        boom = band(noise(1.2), 0, 400) * np.exp(-tt(1.2) * 5) + 0.6 * sweep(70, 35, 1.2) * np.exp(-tt(1.2) * 4)
        out[bt:bt + len(boom)] += boom
        for _ in range(30):
            st = bt + int(RNG.uniform(0.15, 1.3) * SR)
            c = band(noise(0.03), 2500) * np.exp(-tt(0.03) * 120)
            out[st:st + len(c)] += c * RNG.uniform(0.2, 0.6)
        return out, 0.35
    if kind == 'tear':  # paper page ripped off
        d = 0.35
        n = band(noise(d), 1200, 8000) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 45 * tt(d))))
        return n * env(int(d * SR), 0.01, 0.12), 0.22
    if kind == 'tick':  # pen tick / click
        t = tt(0.12)
        return (band(noise(0.12), 2000, 9000) * np.exp(-t * 60) + np.sin(2 * np.pi * 1800 * t) * np.exp(-t * 50) * 0.4), 0.3
    if kind == 'poof':  # soft pillow burst
        d = 1.2
        return (band(noise(d), 200, 2500) * np.exp(-tt(d) * 4) + sweep(140, 60, d) * np.exp(-tt(d) * 6) * 0.6), 0.6
    if kind == 'thud':  # body/hands on the floor
        return sweep(110, 45, 0.3) * np.exp(-tt(0.3) * 16), 0.5
    raise ValueError(f'unknown sfx kind: {kind}')


# ---------------------------------------------------------------- mix
def reverb(buf):
    out = buf.copy()
    for ch, delays in ((0, (0.113, 0.231, 0.377)), (1, (0.127, 0.259, 0.401))):
        dry = buf[:, ch].copy()
        for k, dl in enumerate(delays):
            off = int(dl * SR)
            out[off:, ch] += dry[:-off] * (0.3 / (k + 1))
    return out


def render(spec):
    dur = float(spec['duration'])
    n = int(dur * SR)
    pad, beat = music_stems(dur, spec.get('bpm', 84), spec.get('seed', 7))
    full = reverb(pad + beat)
    calm = reverb(pad)
    muffled = band(reverb(pad), 0, 450) * 1.3
    stems = {'full': full, 'calm': calm, 'muffled': muffled}

    music = np.zeros((n, 2))
    fadelen = int(0.03 * SR)
    for sec in spec.get('music', [{'a': 0, 'b': dur, 'mode': 'calm'}]):
        a, b = int(sec['a'] * SR), min(n, int(sec['b'] * SR))
        mode = sec['mode']
        if mode == 'silent':
            if sec.get('stop') == 'tape':
                ts = tape_stop(full, sec['a'], 0.7)[: b - a]
                music[a:a + len(ts)] += ts
            continue
        seg = stems[mode][a:b].copy()
        xf = int(sec.get('fade', 0) * SR) or fadelen
        e = env(len(seg), xf / SR, fadelen / SR)
        music[a:b] += seg * e[:, None]

    fx = np.zeros((n, 2))
    for c in spec.get('sfx', []):
        s, g = sfx(c['kind'], c.get('dur'))
        add(fx, c['t'], s * g * c.get('gain', 1.0), c.get('pan', 0.5))

    mix = music + fx
    mix *= env(n, 0.05, 0.8)[:, None]
    peak = np.abs(mix).max()
    if peak > 0:
        mix *= 0.89 / peak
    return mix


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--spec', required=True, help='JSON audio spec')
    p.add_argument('--out', required=True)
    a = p.parse_args()
    with open(a.spec) as f:
        spec = json.load(f)
    mix = render(spec)
    pcm = (np.clip(mix, -1, 1) * 32767).astype(np.int16)
    with wave.open(a.out, 'wb') as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm.tobytes())
    print('wrote', a.out)


if __name__ == '__main__':
    main()
