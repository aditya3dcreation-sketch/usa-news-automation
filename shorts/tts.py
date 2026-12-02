"""Free, offline text-to-speech.

Engines, best first:
  kokoro  - natural neural voice (voices/kokoro-v1.0.onnx + voices-v1.0.bin)
  piper   - decent neural voice (voices/en-us-ryan-high.onnx)
  espeak  - robotic, but always available once espeak-ng is installed
"""
from __future__ import annotations

import subprocess
import sys
import tempfile

import numpy as np
import soundfile as sf

from .config import SR, VOICES_DIR

KOKORO_MODEL = VOICES_DIR / "kokoro-v1.0.onnx"
KOKORO_VOICES = VOICES_DIR / "voices-v1.0.bin"
PIPER_MODEL = VOICES_DIR / "en-us-ryan-high.onnx"


def resample(x: np.ndarray, sr_in: int, sr_out: int = SR) -> np.ndarray:
    if x.ndim > 1:
        x = x.mean(axis=1)
    if sr_in == sr_out or len(x) == 0:
        return x.astype(np.float32)
    n = int(round(len(x) * sr_out / sr_in))
    return np.interp(np.linspace(0, len(x) - 1, n), np.arange(len(x)), x).astype(np.float32)


def trim_silence(x: np.ndarray, thresh: float = 0.01, pad: float = 0.03) -> np.ndarray:
    idx = np.where(np.abs(x) > thresh)[0]
    if len(idx) == 0:
        return x
    p = int(pad * SR)
    return x[max(0, idx[0] - p): idx[-1] + p]


def pick_engine(engine: str = "auto") -> str:
    if engine != "auto":
        return engine
    if KOKORO_MODEL.exists() and KOKORO_VOICES.exists():
        try:
            import kokoro_onnx  # noqa: F401
            return "kokoro"
        except ImportError:
            pass
    if PIPER_MODEL.exists():
        return "piper"
    return "espeak"


class Voice:
    def __init__(self, engine: str = "auto", voice: str = "am_michael", speed: float = 1.1):
        self.engine = pick_engine(engine)
        self.voice = voice
        self.speed = speed
        self._model = None

    def synth(self, text: str) -> np.ndarray:
        fn = {"kokoro": self._kokoro, "piper": self._piper, "espeak": self._espeak}[self.engine]
        return trim_silence(fn(text))

    def _kokoro(self, text: str) -> np.ndarray:
        if self._model is None:
            from kokoro_onnx import Kokoro
            self._model = Kokoro(str(KOKORO_MODEL), str(KOKORO_VOICES))
        samples, sr = self._model.create(text, voice=self.voice, speed=self.speed, lang="en-us")
        return resample(np.asarray(samples, dtype=np.float32), sr)

    def _piper(self, text: str) -> np.ndarray:
        with tempfile.NamedTemporaryFile(suffix=".wav") as f:
            subprocess.run(
                [sys.executable, "-m", "piper", "-m", str(PIPER_MODEL), "-f", f.name,
                 "--length-scale", str(round(1 / self.speed, 3))],
                input=text.encode(), check=True, capture_output=True,
            )
            x, sr = sf.read(f.name, dtype="float32")
        return resample(x, sr)

    def _espeak(self, text: str) -> np.ndarray:
        with tempfile.NamedTemporaryFile(suffix=".wav") as f:
            subprocess.run(
                ["espeak-ng", "-v", "en-us", "-s", str(int(165 * self.speed)), "-w", f.name, text],
                check=True, capture_output=True,
            )
            x, sr = sf.read(f.name, dtype="float32")
        return resample(x, sr)
