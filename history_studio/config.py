"""Loads config.yaml and environment variables."""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent


@dataclass
class Config:
    channel_name: str = "My History Channel"
    projects_dir: Path = ROOT / "projects"
    cache_dir: Path = ROOT / ".cache"

    # Script
    words_per_minute: int = 150
    target_minutes: int = 40
    chapters: int = 10

    # Voice
    voice_provider: str = "elevenlabs"  # elevenlabs | espeak | silent
    elevenlabs_voice_id: str = ""
    elevenlabs_model: str = "eleven_multilingual_v2"

    # Visuals
    user_agent: str = "HistoryStudio/0.1 (https://github.com/aditya3dcreation-sketch/usa-news-automation; documentary pipeline)"
    font_path: str = ""
    accent_color: str = "#E8B04B"
    background_music: str = ""  # path to a royalty-free track, optional
    music_volume: float = 0.07

    # Video
    width: int = 1920
    height: int = 1080
    fps: int = 30

    # Upload
    privacy_status: str = "private"
    category_id: str = "27"  # Education
    contains_synthetic_media: bool = False
    client_secrets_file: Path = ROOT / "client_secret.json"
    token_file: Path = ROOT / "youtube_token.json"

    extra: dict = field(default_factory=dict)

    @property
    def target_words(self) -> int:
        return self.words_per_minute * self.target_minutes

    @property
    def elevenlabs_api_key(self) -> str:
        return os.environ.get("ELEVENLABS_API_KEY", "")


_PATH_FIELDS = {"projects_dir", "cache_dir", "client_secrets_file", "token_file"}


def load_config(path: Path | None = None) -> Config:
    path = path or ROOT / "config.yaml"
    data: dict = {}
    if path.exists():
        data = yaml.safe_load(path.read_text()) or {}
    cfg = Config()
    for key, value in data.items():
        if not hasattr(cfg, key):
            cfg.extra[key] = value
            continue
        if key in _PATH_FIELDS:
            value = Path(value)
            if not value.is_absolute():
                value = ROOT / value
        setattr(cfg, key, value)
    if os.environ.get("ELEVENLABS_VOICE_ID"):
        cfg.elevenlabs_voice_id = os.environ["ELEVENLABS_VOICE_ID"]
    return cfg
