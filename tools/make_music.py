#!/usr/bin/env python3
"""Generate a calm, emotional background track (no voice) with plain numpy.

Soft piano-like plucks over a slow pad (Am - F - C - G), optional low "tension"
drone for villain scenes. Royalty-free by construction: it is synthesised here.

  python3 tools/make_music.py --duration 20 --out out/music.wav --tension 10.5,17
"""
import argparse
import wave

import numpy as np

SR = 44100
CHORDS = [[57, 60, 64], [53, 57, 60], [48, 52, 55], [55, 59, 62]]  # Am F C G (MIDI)


def hz(n):
    return 440.0 * 2 ** ((n - 69) / 12)


def env(n, attack, release):
    e = np.ones(n)
    a, r = min(n, int(attack * SR)), min(n, int(release * SR))
    e[:a] = np.linspace(0, 1, a)
    e[n - r:] *= np.linspace(1, 0, r)
    return e


def add(buf, start, sig):
    s = int(start * SR)
    if s >= len(buf):
        return
    sig = sig[: len(buf) - s]
    buf[s:s + len(sig)] += sig


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--duration', type=float, required=True)
    p.add_argument('--out', required=True)
    p.add_argument('--tension', default=None, help='start,end seconds of the low drone')
    p.add_argument('--seed', type=int, default=7)
    p.add_argument('--bar', type=float, default=4.0, help='seconds per chord')
    a = p.parse_args()

    rng = np.random.default_rng(a.seed)
    n = int(a.duration * SR)
    L = np.zeros(n)
    R = np.zeros(n)

    # pad
    seg = a.bar
    for i in range(int(np.ceil(a.duration / seg))):
        ch = CHORDS[i % len(CHORDS)]
        length = seg + 2.0
        t = np.arange(int(length * SR)) / SR
        e = env(len(t), 1.6, 2.0)
        for note in ch + [ch[0] - 12]:
            f = hz(note)
            for det, side in ((-0.12, L), (0.12, R)):
                w = np.sin(2 * np.pi * f * (1 + det / 100) * t) + 0.25 * np.sin(2 * np.pi * 2 * f * t)
                add(side, i * seg, 0.035 * w * e)

        # plucks: a gentle arpeggio, 1 note per beat, some skipped
        for b in range(4):
            if rng.random() < 0.25:
                continue
            note = ch[rng.integers(0, 3)] + 12 * int(rng.integers(1, 3))
            f = hz(note)
            tt = np.arange(int(2.5 * SR)) / SR
            w = (np.sin(2 * np.pi * f * tt) + 0.3 * np.sin(2 * np.pi * 2 * f * tt) + 0.1 * np.sin(2 * np.pi * 3 * f * tt))
            w *= np.exp(-tt * 2.2) * env(len(tt), 0.005, 0.3)
            pan = rng.uniform(0.3, 0.7)
            add(L, i * seg + b * seg / 4, 0.11 * (1 - pan) * w)
            add(R, i * seg + b * seg / 4, 0.11 * pan * w)

    # tension drone
    if a.tension:
        s, e_ = (float(x) for x in a.tension.split(','))
        t = np.arange(int((e_ - s) * SR)) / SR
        trem = 0.6 + 0.4 * np.sin(2 * np.pi * 0.5 * t)
        d = (np.sin(2 * np.pi * 55 * t) + 0.5 * np.sin(2 * np.pi * 82.4 * t) + 0.3 * np.sin(2 * np.pi * 110.5 * t))
        d *= trem * env(len(t), 1.5, 1.2) * 0.09
        add(L, s, d)
        add(R, s, d)

    # cheap reverb: a few decaying echoes, different per side
    for buf, delays in ((L, (0.113, 0.231, 0.377)), (R, (0.127, 0.259, 0.401))):
        dry = buf.copy()
        for k, dl in enumerate(delays):
            off = int(dl * SR)
            buf[off:] += dry[:-off] * (0.35 / (k + 1))

    master = env(n, 1.0, 1.5)
    st = np.stack([L * master, R * master], axis=1)
    st /= max(1e-9, np.abs(st).max()) / 0.7
    pcm = (st * 32767).astype(np.int16)
    with wave.open(a.out, 'wb') as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm.tobytes())
    print('wrote', a.out)


if __name__ == '__main__':
    main()
