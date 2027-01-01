"""The house narrator, with the skill's documentary pacing, plus exact sentence timings.

Same rules as the skill's scripts/voice.py: the cold open is read at 0.95 with short gaps;
from the first chapter on the narrator slows to 0.9 with longer breaths; each chapter
marker becomes a 2.2 s silence recorded in chapters.json. Because every sentence is
synthesized separately we also know exactly when each one starts, so shots are cued on
sentences (sentences.json) and no speech recogniser is needed.

Providers: kokoro (default, free, offline, voice am_michael) or elevenlabs.
"""

from __future__ import annotations

import json
import os
import subprocess
import urllib.request
from pathlib import Path

import numpy as np

from .config import Config
from .skill import split_script

SR = 24000
CHAPTER_PAUSE = 2.2
KOKORO_DIR = Path.home() / ".hds" / "kokoro"
KOKORO_URL = "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/"


class _Kokoro:
    def __init__(self, voice: str, small: bool = False):
        try:
            from kokoro_onnx import Kokoro
        except ImportError as exc:
            raise RuntimeError("The free voice needs: pip install kokoro-onnx soundfile") from exc
        KOKORO_DIR.mkdir(parents=True, exist_ok=True)
        model = "kokoro-v1.0.int8.onnx" if small else "kokoro-v1.0.onnx"
        for name in (model, "voices-v1.0.bin"):
            path = KOKORO_DIR / name
            if not path.exists() or path.stat().st_size < 1_000_000:
                print(f"downloading {name} (one time)...", flush=True)
                urllib.request.urlretrieve(KOKORO_URL + name, str(path) + ".part")
                os.replace(str(path) + ".part", path)
        self.k = Kokoro(str(KOKORO_DIR / model), str(KOKORO_DIR / "voices-v1.0.bin"))
        self.voice = voice

    def say(self, text: str, speed: float, prev: str, nxt: str) -> np.ndarray:
        audio, sr = self.k.create(text, voice=self.voice, speed=speed, lang="en-us")
        return _resample(np.asarray(audio, dtype=np.float32), sr)


class _ElevenLabs:
    def __init__(self, cfg: Config):
        import requests
        if not cfg.elevenlabs_api_key or not cfg.elevenlabs_voice_id:
            raise RuntimeError("Set ELEVENLABS_API_KEY and elevenlabs_voice_id")
        self.cfg, self.requests = cfg, requests

    def say(self, text: str, speed: float, prev: str, nxt: str) -> np.ndarray:
        r = self.requests.post(
            f"https://api.elevenlabs.io/v1/text-to-speech/{self.cfg.elevenlabs_voice_id}",
            params={"output_format": "mp3_44100_128"},
            headers={"xi-api-key": self.cfg.elevenlabs_api_key},
            json={"text": text, "model_id": self.cfg.elevenlabs_model, "previous_text": prev, "next_text": nxt,
                  "voice_settings": {"stability": 0.55, "similarity_boost": 0.75, "speed": max(0.7, speed)}},
            timeout=180,
        )
        r.raise_for_status()
        pcm = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", "pipe:0", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                             input=r.content, capture_output=True, check=True).stdout
        return np.frombuffer(pcm, np.float32).copy()


class _Silent:
    """Placeholder audio of realistic length (dry runs and tests)."""

    def __init__(self, wpm: int):
        self.wps = wpm / 60

    def say(self, text: str, speed: float, prev: str, nxt: str) -> np.ndarray:
        return np.zeros(int(SR * max(0.6, len(text.split()) / self.wps / speed)), np.float32)


def _resample(x: np.ndarray, sr: int) -> np.ndarray:
    if sr == SR:
        return x
    n = int(len(x) * SR / sr)
    return np.interp(np.linspace(0, len(x) - 1, n), np.arange(len(x)), x).astype(np.float32)


def narrate(cfg: Config, script_text: str, out_dir: Path, provider: str | None = None,
            speed: float = 0.95, doc_speed: float = 0.9, log=print, say_as: dict | None = None) -> dict:
    """Writes vo.wav, chapters.json, sentences.json and words.json into out_dir.

    say_as maps a written word or phrase to how the voice should say it (e.g. {"Kościuszko": "Koshchooshko"}).
    Subtitles and timings keep the written text."""
    import re
    import soundfile as sf

    def spoken(text: str) -> str:
        for k in sorted(say_as or {}, key=len, reverse=True):
            text = re.sub(r"(?<!\w)" + re.escape(k) + r"(?!\w)", say_as[k], text)
        return text

    provider = provider or cfg.extra.get("narrator", "kokoro")
    if provider == "kokoro":
        tts = _Kokoro(cfg.extra.get("narrator_voice", "am_michael"))
    elif provider == "elevenlabs":
        tts = _ElevenLabs(cfg)
    elif provider == "silent":
        tts = _Silent(cfg.words_per_minute)
    else:
        raise ValueError(f"unknown narrator {provider}")

    sentences, chapters = split_script(script_text)
    chapter_at = {c.before_sentence: c for c in chapters}
    chunks, n = [], 0
    timings, chapter_times, words = [], [], []

    def pad(seconds):
        nonlocal n
        chunks.append(np.zeros(int(SR * seconds), np.float32))
        n += int(SR * seconds)

    for s in sentences:
        if s.index in chapter_at:
            c = chapter_at.pop(s.index)
            chapter_times.append([round(n / SR, 2), c.number, c.title, CHAPTER_PAUSE])
            pad(CHAPTER_PAUSE)
        if s.index % 10 == 0:
            log(f"voice {s.index + 1}/{len(sentences)}")
        prev = sentences[s.index - 1].text if s.index else ""
        nxt = sentences[s.index + 1].text if s.index + 1 < len(sentences) else ""
        audio = tts.say(spoken(s.text), doc_speed if s.documentary else speed, spoken(prev), spoken(nxt))
        start = n / SR
        chunks.append(audio)
        n += len(audio)
        end = n / SR
        timings.append({"i": s.index, "start": round(start, 3), "end": round(end, 3), "text": s.text})
        # approximate word timings (the engine uses them for its total length and cue lookups)
        toks = s.text.split()
        weights = np.array([len(w) + 1 for w in toks], float)
        edges = start + np.concatenate([[0], np.cumsum(weights)]) / weights.sum() * (end - start)
        words += [[round(edges[i], 2), round(edges[i + 1], 2), w] for i, w in enumerate(toks)]
        gaps = (0.42, 0.5, 0.85) if s.documentary else (0.24, 0.32, 0.45)
        pad(gaps[2] if s.last_in_paragraph else gaps[1] if s.text.endswith("?") else gaps[0])
    for c in chapter_at.values():      # a marker after the last sentence
        chapter_times.append([round(n / SR, 2), c.number, c.title, CHAPTER_PAUSE])
        pad(CHAPTER_PAUSE)

    out_dir.mkdir(parents=True, exist_ok=True)
    sf.write(out_dir / "vo.wav", np.concatenate(chunks), SR)
    (out_dir / "chapters.json").write_text(json.dumps(chapter_times))
    (out_dir / "sentences.json").write_text(json.dumps(timings, indent=1))
    (out_dir / "words.json").write_text(json.dumps(words))
    log(f"voice: {n / SR / 60:.1f} min, {len(sentences)} sentences, {len(chapter_times)} chapter cards")
    return {"duration": n / SR, "sentences": timings, "chapters": chapter_times}
