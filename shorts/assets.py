"""Emoji art (Twemoji SVG -> PNG, cached on disk) and font loading."""
from __future__ import annotations

import urllib.request
from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from .config import EMOJI_DIR, FONT_CANDIDATES, NOTO_EMOJI

TWEMOJI_URL = "https://raw.githubusercontent.com/jdecked/twemoji/main/assets/svg/{}.svg"
BASE = 640  # resolution emoji are rasterised at before scaling


def _codes(emoji: str) -> list[str]:
    cps = [f"{ord(c):x}" for c in emoji]
    full = "-".join(cps)
    stripped = "-".join(c for c in cps if c != "fe0f")
    return list(dict.fromkeys([stripped, full]))


def emoji_svg(emoji: str) -> bytes | None:
    """Return Twemoji SVG bytes, downloading once into assets/emoji/."""
    EMOJI_DIR.mkdir(parents=True, exist_ok=True)
    for code in _codes(emoji):
        path = EMOJI_DIR / f"{code}.svg"
        if path.exists():
            return path.read_bytes()
    for code in _codes(emoji):
        try:
            with urllib.request.urlopen(TWEMOJI_URL.format(code), timeout=15) as r:
                data = r.read()
            (EMOJI_DIR / f"{code}.svg").write_bytes(data)
            return data
        except Exception:
            continue
    return None


def _noto(emoji: str) -> Image.Image | None:
    try:
        font = ImageFont.truetype(NOTO_EMOJI, 109)
    except OSError:
        return None
    img = Image.new("RGBA", (200, 200), (0, 0, 0, 0))
    ImageDraw.Draw(img).text((20, 20), emoji, font=font, embedded_color=True)
    box = img.getbbox()
    if not box:
        return None
    return img.crop(box).resize((BASE, BASE), Image.LANCZOS)


@lru_cache(maxsize=None)
def emoji_base(emoji: str) -> Image.Image | None:
    svg = emoji_svg(emoji)
    if svg:
        import io

        import cairosvg

        png = cairosvg.svg2png(bytestring=svg, output_width=BASE, output_height=BASE)
        return Image.open(io.BytesIO(png)).convert("RGBA")
    return _noto(emoji)


def has_emoji(emoji: str) -> bool:
    return emoji_base(emoji) is not None


@lru_cache(maxsize=4096)
def emoji_sized(emoji: str, px: int, angle: int = 0) -> Image.Image | None:
    base = emoji_base(emoji)
    if base is None or px < 2:
        return None
    img = base.resize((px, px), Image.LANCZOS)
    if angle:
        img = img.rotate(angle, resample=Image.BICUBIC, expand=True)
    return img


@lru_cache(maxsize=None)
def font(kind: str, size: int) -> ImageFont.FreeTypeFont:
    for p in FONT_CANDIDATES[kind]:
        if Path(p).exists():
            return ImageFont.truetype(p, size)
    return ImageFont.load_default(size)
