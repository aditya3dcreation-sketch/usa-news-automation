"""Subtitles, YouTube metadata (title, description with chapters, credits) and thumbnail."""

from __future__ import annotations

import re
from pathlib import Path

from PIL import Image, ImageDraw

from .config import Config
from .visuals import fit_cover_with_backdrop, load_font

MAX_CAPTION_WORDS = 12


# ---------------------------------------------------------------- subtitles

def _timestamp_srt(seconds: float) -> str:
    ms = round(seconds * 1000)
    h, ms = divmod(ms, 3_600_000)
    m, ms = divmod(ms, 60_000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def caption_chunks(text: str, max_words: int = MAX_CAPTION_WORDS) -> list[str]:
    """Sentence-aware chunks of at most max_words words."""
    chunks = []
    for sentence in re.split(r"(?<=[.!?;])\s+", text.strip()):
        words = sentence.split()
        if not words:
            continue
        parts = -(-len(words) // max_words)  # ceil
        size = -(-len(words) // parts)
        chunks += [" ".join(words[i:i + size]) for i in range(0, len(words), size)]
    return chunks


def build_srt(timeline: list[dict], speech_seconds: dict[str, float]) -> str:
    """Spreads each scene's caption chunks over its speech time, by character count."""
    entries = []
    for item in timeline:
        if item["kind"] != "scene":
            continue
        chunks = caption_chunks(item["text"])
        total_chars = sum(len(c) for c in chunks) or 1
        speech = speech_seconds.get(item["id"], item["duration"])
        t = item["start"]
        for chunk in chunks:
            d = speech * len(chunk) / total_chars
            entries.append((t, t + d, chunk))
            t += d
    return "\n".join(
        f"{i}\n{_timestamp_srt(a)} --> {_timestamp_srt(b)}\n{text}\n"
        for i, (a, b, text) in enumerate(entries, 1)
    )


# ---------------------------------------------------------------- metadata

def _timestamp_yt(seconds: float) -> str:
    s = int(seconds)
    h, rem = divmod(s, 3600)
    m, s = divmod(rem, 60)
    return f"{h}:{m:02d}:{s:02d}" if h else f"{m}:{s:02d}"


def chapter_marks(timeline: list[dict]) -> list[tuple[float, str]]:
    marks, seen, chapter_no = [], set(), 0
    for item in timeline:
        key = (item["section_kind"], item["section"])
        if key in seen:
            continue
        seen.add(key)
        if item["section_kind"] == "chapter":
            chapter_no += 1
            label = f"Chapter {chapter_no}: {item['section']}"
        else:
            label = item["section"]
        marks.append((item["start"], label))
    marks[0] = (0.0, marks[0][1])
    return marks


def build_metadata(cfg: Config, script: dict, timeline: list[dict], credits: list[dict]) -> dict:
    total = timeline[-1]["start"] + timeline[-1]["duration"]
    minutes = max(1, round(total / 60))
    title = script["video_title"].replace("{N}", str(minutes))
    if len(title) > 100:
        title = title[:97].rstrip() + "..."

    lines = [script["hook"], "", "Chapters"]
    lines += [f"{_timestamp_yt(t)} {label}" for t, label in chapter_marks(timeline)]
    lines += ["", "Maps: Natural Earth (public domain)."]
    if credits:
        lines.append("Image credits (Wikimedia Commons):")
        lines += [f"- {c['title']} by {c['artist']} ({c['license']}) {c['page_url']}" for c in credits]
    lines += ["", f"#{re.sub(r'[^A-Za-z0-9]', '', cfg.channel_name)} #History #Documentary"]
    description = "\n".join(lines).replace("<", "(").replace(">", ")")  # YouTube rejects angle brackets
    pinned_comment = ""
    if len(description.encode()) > 5000:
        # YouTube's limit is 5,000 bytes; the full credit list goes in a pinned comment instead.
        description = description.encode()[:4850].decode(errors="ignore").rsplit("\n", 1)[0]
        description += "\n\n(Image credits continue in the pinned comment.)"
        pinned_comment = "Image credits (Wikimedia Commons):\n" + "\n".join(
            f"- {c['title']} by {c['artist']} ({c['license']}) {c['page_url']}" for c in credits
        )

    tags, size = [], 0
    for tag in script["tags"]:
        if size + len(tag) + 1 > 480:
            break
        tags.append(tag)
        size += len(tag) + 1
    return {
        "title": title,
        "description": description,
        "tags": tags,
        "duration_seconds": round(total, 2),
        "pinned_comment": pinned_comment,
        "credits_full": credits,
    }


# ---------------------------------------------------------------- thumbnail

def build_thumbnail(cfg: Config, script: dict, visuals_dir: Path, credits_ids: set[str], out: Path) -> Path:
    candidates = [s["id"] for sec in script["sections"] for s in sec["scenes"] if s["id"] in credits_ids]
    first = next((sec["scenes"][0]["id"] for sec in script["sections"] if sec["scenes"]), None)
    source = visuals_dir / f"{(candidates or [first])[0]}.jpg"
    img = Image.open(source).convert("RGB")
    img = fit_cover_with_backdrop(img, (1280, 720)) if img.size != (1280, 720) else img

    shade = Image.linear_gradient("L").resize((1280, 720)).point(lambda p: int(p * 0.8))
    img = Image.composite(Image.new("RGB", img.size, "black"), img, shade)
    draw = ImageDraw.Draw(img)

    text = script["thumbnail_text"].upper()
    size = 190
    font = load_font(cfg, size)
    while draw.textlength(text, font=font) > 1180 and size > 70:
        size -= 10
        font = load_font(cfg, size)
    y = 720 - size - 80
    draw.text((50, y), text, font=font, fill="white", stroke_width=max(4, size // 22), stroke_fill="black")
    draw.rectangle([50, y - 30, 250, y - 16], fill=cfg.accent_color)
    img.save(out, quality=90)
    return out
