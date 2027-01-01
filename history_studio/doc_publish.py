"""Upload kit in the skill's format (upload.md) + metadata.json, subtitles and a thumbnail."""

from __future__ import annotations

import json
import re
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from .doc_plan import credits
from .publish_assets import _timestamp_srt, _timestamp_yt, caption_chunks
from .skill import FONTS_DIR

BORDERS_LINE = ("Maps: Natural Earth. Borders: historical-basemaps by A. Ourednik (GPL-3.0); "
                "borders are approximate.")


def _chapters(kit: dict, chapters: list) -> list[tuple[float, str]]:
    marks = [(0.0, kit["cold_open_label"] or "Cold open")]
    for t, num, title, _ in chapters:
        marks.append((t, f"{num.title()}: {title.title()}"))
    return marks


def build_kit(project: Path, kit: dict, plan: dict, duration: float) -> dict:
    chapters = json.loads((project / "chapters.json").read_text())
    art = credits(plan)
    art_line = "; ".join(f"{c['artist_and_date'] or c['artist']}, {c['line']} ({c['license']})" for c in art)
    desc = [kit["hook"], "", "Chapters"]
    desc += [f"{_timestamp_yt(t)} {label}" for t, label in _chapters(kit, chapters)]
    desc += ["", kit["sources_line"], BORDERS_LINE, f"Art (via Wikimedia Commons): {art_line}." if art else ""]
    tags_line = " ".join(kit.get("hashtags", [])[:3])
    if tags_line:
        desc += ["", tags_line]
    description = "\n".join(x for x in desc if x is not None).replace("<", "(").replace(">", ")")
    if art:
        # Channel rule: credits stay at the end of the description, in compact form.
        def who(c):
            a = re.sub(r"<[^>]+>", "", c["artist_and_date"] or c["artist"] or "").strip()
            return "" if (" · " in c["line"] or not a or "ublic domain" in a or a.startswith("Photo:")) else f" ({a})"
        free = sorted({c["line"] + who(c) for c in art if c["license"] in ("Public domain", "CC0")})
        lic = [f"{c['line'].split(' · ')[0]} ({re.sub(r'<[^>]+>', '', c['artist']).strip()}, {c['license']})" for c in art
               if c["license"] not in ("Public domain", "CC0", "own work")]
        compact = "Art (Wikimedia Commons). Public domain: " + "; ".join(free) + ". Licensed: " + "; ".join(lic) + "."
        description = description.replace(f"Art (via Wikimedia Commons): {art_line}.", compact)
    # Channel rule: the pinned comment is a question to the viewer, not credits.
    pinned = kit.get("pinned_question", "")

    md = [f"# Upload kit: {kit['titles'][0]}", "", "## Titles"]
    md += [f"{i}. {t}" for i, t in enumerate(kit["titles"][:3], 1)]
    md += ["", "## Description", description, "", "## Tags", ", ".join(kit["tags"]), "", "## Thumbnail ideas"]
    md += [f"{i}. {t}" for i, t in enumerate(kit["thumbnail_ideas"][:3], 1)]
    md += ["", "## Art credits (full)"]
    md += [f"- {c['artist_and_date'] or c['artist']}, {c['line']}: {c['license']}, {c['page_url']}" for c in art]
    (project / "upload.md").write_text("\n".join(md))

    meta = {"title": kit["titles"][0][:100], "description": description, "tags": kit["tags"],
            "duration_seconds": round(duration, 2), "pinned_comment": pinned}
    (project / "metadata.json").write_text(json.dumps(meta, indent=2, ensure_ascii=False))
    if pinned:
        (project / "pinned_comment.txt").write_text(pinned)
    return meta


def build_subtitles(project: Path) -> None:
    entries = []
    for s in json.loads((project / "sentences.json").read_text()):
        chunks = caption_chunks(s["text"])
        total = sum(len(c) for c in chunks) or 1
        t = s["start"]
        for c in chunks:
            d = (s["end"] - s["start"]) * len(c) / total
            entries.append((t, t + d, c))
            t += d
    (project / "subtitles.srt").write_text("\n".join(
        f"{i}\n{_timestamp_srt(a)} --> {_timestamp_srt(b)}\n{txt}\n" for i, (a, b, txt) in enumerate(entries, 1)))


def _cinzel(size: int) -> ImageFont.FreeTypeFont:
    f = ImageFont.truetype(str(FONTS_DIR / "Cinzel-Variable.ttf"), size)
    try:
        f.set_variation_by_axes([800])
    except Exception:
        pass
    return f


def build_thumbnail(project: Path, plan: dict, text: str) -> Path | None:
    first = next((s["chosen"]["file"] for s in plan["shots"] if (s.get("chosen") or {}).get("file")), None)
    if not first:
        return None
    from .visuals import fit_cover_with_backdrop

    img = fit_cover_with_backdrop(Image.open(project / "media" / first).convert("RGB"), (1280, 720))
    shade = Image.linear_gradient("L").resize((1280, 720)).point(lambda p: int(p * .85))
    img = Image.composite(Image.new("RGB", img.size, "#140C04"), img, shade)
    draw = ImageDraw.Draw(img)
    text = text.upper()
    size = 150
    while size > 60 and draw.textlength(text, font=_cinzel(size)) > 1180:
        size -= 8
    font = _cinzel(size)
    y = 720 - size - 70
    draw.text((50, y), text, font=font, fill="#F6EFDF", stroke_width=max(3, size // 30), stroke_fill="#140C04")
    draw.line([(54, y - 24), (330, y - 24)], fill="#A8823A", width=6)
    out = project / "thumbnail.jpg"
    img.save(out, quality=90)
    return out
