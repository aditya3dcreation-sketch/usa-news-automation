"""Synthesised sound effects and a royalty-free background loop (pure numpy)."""
from __future__ import annotations

import numpy as np

from .config import SR


def _t(dur: float) -> np.ndarray:
    return np.arange(int(dur * SR)) / SR


def _env(n: int, attack: float = 0.005, decay: float = 8.0) -> np.ndarray:
    t = np.arange(n) / SR
    a = np.clip(t / attack, 0, 1)
    return a * np.exp(-decay * t)


def pop() -> np.ndarray:
    t = _t(0.09)
    f = np.linspace(500, 1400, len(t))
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) * _env(len(t), decay=35)).astype(np.float32)


def whoosh() -> np.ndarray:
    n = int(0.28 * SR)
    noise = np.random.default_rng(7).standard_normal(n)
    # crude band-pass: smooth then difference
    k = 12
    smooth = np.convolve(noise, np.ones(k) / k, mode="same")
    shape = np.sin(np.linspace(0, np.pi, n)) ** 2
    return (smooth * shape * 0.6).astype(np.float32)


def buzz() -> np.ndarray:
    t = _t(0.42)
    sq = np.sign(np.sin(2 * np.pi * 110 * t)) * 0.5 + np.sign(np.sin(2 * np.pi * 116 * t)) * 0.5
    return (sq * _env(len(t), decay=5) * 0.45).astype(np.float32)


def ding() -> np.ndarray:
    t = _t(1.0)
    tone = sum(np.sin(2 * np.pi * f * t) * a for f, a in [(1046.5, 1.0), (1568, 0.5), (2093, 0.25)])
    second = np.zeros_like(tone)
    d = int(0.12 * SR)
    second[d:] = tone[: len(tone) - d] * 0.8
    return ((tone + second) * _env(len(t), decay=4.5) * 0.35).astype(np.float32)


def _pluck(freq: float, dur: float, rng: np.random.Generator) -> np.ndarray:
    """Karplus-Strong plucked string."""
    n = int(dur * SR)
    period = max(2, int(SR / freq))
    buf = rng.uniform(-1, 1, period)
    out = np.empty(n, dtype=np.float32)
    for i in range(n):
        out[i] = buf[i % period]
        buf[i % period] = 0.996 * 0.5 * (buf[i % period] + buf[(i + 1) % period])
    return out


def music(duration: float, bpm: int = 104) -> np.ndarray:
    """Light, bouncy arpeggio loop (I-V-vi-IV in C)."""
    rng = np.random.default_rng(3)
    chords = [[261.6, 329.6, 392.0], [196.0, 246.9, 293.7], [220.0, 261.6, 329.6], [174.6, 220.0, 261.6]]
    step = 60 / bpm / 2  # eighth notes
    pattern = [0, 1, 2, 1, 0, 2, 1, 2]
    cache: dict[float, np.ndarray] = {}
    bar = np.zeros(int(step * 8 * 4 * SR) + SR, dtype=np.float32)
    for c, chord in enumerate(chords):
        for i, p in enumerate(pattern):
            f = chord[p] * (2 if i % 4 == 3 else 1)
            if f not in cache:
                cache[f] = _pluck(f, 0.6, rng)
            start = int(((c * 8) + i) * step * SR)
            bar[start: start + len(cache[f])] += cache[f] * 0.5
        # bass note on each chord
        bf = chord[0] / 2
        if bf not in cache:
            cache[bf] = _pluck(bf, 1.2, rng)
        start = int(c * 8 * step * SR)
        bar[start: start + len(cache[bf])] += cache[bf] * 0.7
    loop_len = int(step * 8 * 4 * SR)
    loop = bar[:loop_len]
    loop[: len(bar) - loop_len] += bar[loop_len:]
    reps = int(np.ceil(duration * SR / loop_len))
    out = np.tile(loop, reps)[: int(duration * SR)]
    fade = int(0.8 * SR)
    out[-fade:] *= np.linspace(1, 0, fade)
    return out / (np.abs(out).max() + 1e-9)
