"""Voiceover. Uses Microsoft Edge neural voices (free, via edge-tts).

If TTS is unavailable (no network), falls back to silent audio of the
estimated reading length so the video can still be previewed.
"""
from __future__ import annotations

import asyncio
import subprocess
from pathlib import Path

DEFAULT_VOICE = "en-US-AndrewNeural"
WORDS_PER_SEC = 2.6


def duration(path: Path) -> float:
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
        capture_output=True, text=True, check=True,
    )
    return float(out.stdout.strip())


async def _edge(text: str, out: Path, voice: str) -> None:
    import edge_tts
    await edge_tts.Communicate(text, voice, rate="+5%").save(str(out))


def _silence(text: str, out: Path) -> None:
    secs = max(1.5, len(text.split()) / WORDS_PER_SEC)
    subprocess.run(
        ["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", "anullsrc=r=24000:cl=mono",
         "-t", f"{secs:.2f}", "-q:a", "9", str(out)],
        check=True,
    )


def speak(text: str, out: Path, voice: str = DEFAULT_VOICE, allow_silent: bool = False) -> float:
    """Write narration for `text` to `out` (mp3) and return its length in seconds."""
    try:
        asyncio.run(_edge(text, out, voice))
        if out.stat().st_size == 0:
            raise RuntimeError("empty audio")
    except Exception as e:  # noqa: BLE001
        if not allow_silent:
            raise RuntimeError(f"TTS failed ({e}). Use --silent-ok to render a silent preview.") from e
        _silence(text, out)
    return duration(out)
