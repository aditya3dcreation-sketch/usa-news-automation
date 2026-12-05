"""Text-to-speech backends for the explainer video generator.

Two engines are supported:

* ``kokoro`` (default) - free, offline, runs on CPU. Has US/UK English voices
  and Hindi voices (hm_omega, hm_psi, hf_alpha, hf_beta).
  Needs ``kokoro.onnx`` + ``voices.bin`` (see README for download links).
* ``edge`` - Microsoft Edge neural voices via the ``edge-tts`` package.
  Free, needs internet. Very natural Hindi voices (hi-IN-MadhurNeural,
  hi-IN-SwaraNeural) and US voices (en-US-GuyNeural, en-US-AriaNeural).
"""

from __future__ import annotations

import asyncio
import os
import subprocess
import tempfile
from functools import lru_cache

import numpy as np
import soundfile as sf

SAMPLE_RATE = 24000

MODEL_DIR = os.environ.get(
    "KOKORO_DIR", os.path.join(os.path.dirname(os.path.abspath(__file__)), "models")
)


@lru_cache(maxsize=1)
def _kokoro():
    from kokoro_onnx import Kokoro

    return Kokoro(os.path.join(MODEL_DIR, "kokoro.onnx"), os.path.join(MODEL_DIR, "voices.bin"))


def _resample(audio: np.ndarray, sr: int) -> np.ndarray:
    if sr == SAMPLE_RATE:
        return audio.astype(np.float32)
    n = int(round(len(audio) * SAMPLE_RATE / sr))
    x_old = np.linspace(0, 1, len(audio), endpoint=False)
    x_new = np.linspace(0, 1, n, endpoint=False)
    return np.interp(x_new, x_old, audio).astype(np.float32)


def _edge(text: str, voice: str, rate: str) -> np.ndarray:
    import edge_tts

    with tempfile.TemporaryDirectory() as tmp:
        mp3 = os.path.join(tmp, "v.mp3")
        wav = os.path.join(tmp, "v.wav")
        asyncio.run(edge_tts.Communicate(text, voice, rate=rate).save(mp3))
        subprocess.run(
            ["ffmpeg", "-v", "error", "-y", "-i", mp3, "-ac", "1", "-ar", str(SAMPLE_RATE), wav],
            check=True,
        )
        audio, _ = sf.read(wav, dtype="float32")
    return audio


def speak(text: str, cfg: dict) -> np.ndarray:
    """Return mono float32 audio at SAMPLE_RATE for ``text``."""
    text = (text or "").strip()
    if not text:
        return np.zeros(0, dtype=np.float32)
    engine = cfg.get("engine", "kokoro")
    if engine == "edge":
        return _edge(text, cfg.get("voice", "en-US-GuyNeural"), cfg.get("rate", "+8%"))
    if engine == "kokoro":
        audio, sr = _kokoro().create(
            text,
            voice=cfg.get("voice", "am_michael"),
            speed=float(cfg.get("speed", 1.1)),
            lang=cfg.get("lang", "en-us"),
        )
        return _resample(np.asarray(audio, dtype=np.float32), sr)
    if engine == "none":
        # Silent placeholder: roughly 14 characters per second of speech.
        return np.zeros(int(SAMPLE_RATE * max(1.2, len(text) / 14)), dtype=np.float32)
    raise ValueError(f"Unknown TTS engine: {engine}")
