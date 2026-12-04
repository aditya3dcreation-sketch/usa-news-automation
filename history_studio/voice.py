"""Text-to-speech: one audio file per scene."""

from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

import requests

from .config import Config
from .media import probe_duration
from .script import iter_scenes


def synthesize_all(cfg: Config, script: dict, out_dir: Path, log=print) -> dict[str, float]:
    """Writes out_dir/<scene_id>.mp3 for every scene; returns {scene_id: seconds}."""
    out_dir.mkdir(parents=True, exist_ok=True)
    scenes = [s for _, s in iter_scenes(script)]
    durations: dict[str, float] = {}
    for i, scene in enumerate(scenes):
        path = out_dir / f"{scene['id']}.mp3"
        if not path.exists() or path.stat().st_size == 0:
            log(f"Voice {i + 1}/{len(scenes)} ({cfg.voice_provider}): {scene['id']}")
            prev_text = scenes[i - 1]["narration"] if i else ""
            next_text = scenes[i + 1]["narration"] if i + 1 < len(scenes) else ""
            tmp = path.with_suffix(".part.mp3")
            _synthesize(cfg, scene["narration"], prev_text, next_text, tmp)
            tmp.rename(path)
        durations[scene["id"]] = probe_duration(path)
    return durations


def _synthesize(cfg: Config, text: str, prev_text: str, next_text: str, out: Path) -> None:
    provider = cfg.voice_provider
    if provider == "elevenlabs":
        _elevenlabs(cfg, text, prev_text, next_text, out)
    elif provider == "espeak":
        _espeak(text, out)
    elif provider == "silent":
        _silent(len(text.split()) / (cfg.words_per_minute / 60), out)
    else:
        raise ValueError(f"Unknown voice_provider: {provider}")


def _elevenlabs(cfg: Config, text: str, prev_text: str, next_text: str, out: Path) -> None:
    if not cfg.elevenlabs_api_key or not cfg.elevenlabs_voice_id:
        raise RuntimeError("Set ELEVENLABS_API_KEY and elevenlabs_voice_id (config.yaml or ELEVENLABS_VOICE_ID)")
    resp = requests.post(
        f"https://api.elevenlabs.io/v1/text-to-speech/{cfg.elevenlabs_voice_id}",
        params={"output_format": "mp3_44100_128"},
        headers={"xi-api-key": cfg.elevenlabs_api_key, "Content-Type": "application/json"},
        json={
            "text": text,
            "model_id": cfg.elevenlabs_model,
            # Neighbouring text keeps intonation continuous across scene boundaries.
            "previous_text": prev_text,
            "next_text": next_text,
            "voice_settings": {"stability": 0.5, "similarity_boost": 0.75, "style": 0.15},
        },
        timeout=180,
    )
    resp.raise_for_status()
    out.write_bytes(resp.content)


def _espeak(text: str, out: Path) -> None:
    exe = shutil.which("espeak-ng") or shutil.which("espeak")
    if not exe:
        raise RuntimeError("espeak-ng is not installed")
    wav = out.with_suffix(".wav")
    subprocess.run([exe, "-v", "en-us", "-s", "155", "-w", str(wav), text], check=True)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(wav), str(out)], check=True)
    wav.unlink()


def _silent(seconds: float, out: Path) -> None:
    """Placeholder audio of realistic length, for dry runs without a TTS key."""
    subprocess.run(
        ["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo",
         "-t", f"{max(seconds, 1.0):.2f}", "-c:a", "libmp3lame", "-b:a", "128k", str(out)],
        check=True,
    )
