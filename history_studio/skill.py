"""Bridge to the Complete History Studio skill (.claude/skills/complete-history-studio).

The skill owns the look (engine/), the house rules (references/) and the assets. This module
finds it, exposes its engine for import, and holds the script-splitting rules shared by the
narrator and the shot planner so sentence numbers always line up.
"""

from __future__ import annotations

import os
import re
import sys
from dataclasses import dataclass
from pathlib import Path

from .config import ROOT

SKILL_DIR = Path(os.environ.get("CHS_SKILL", ROOT / ".claude" / "skills" / "complete-history-studio"))
ENGINE_DIR = Path(os.environ.get("CHS_ENGINE", SKILL_DIR / "engine"))
FONTS_DIR = SKILL_DIR / "assets" / "fonts"

CHAPTER_RE = re.compile(r"^\s*\[CHAPTER:\s*(.+?)\s*\|\s*(.+?)\s*\]\s*$", re.M)
SENTENCE_SPLIT = re.compile(r"(?<=[.!?])\s+")


def reference(name: str) -> str:
    """Text of references/<name>.md, the skill's house rules."""
    return (SKILL_DIR / "references" / f"{name}.md").read_text(encoding="utf-8")


def import_engine():
    """Put the engine on sys.path (doc, film, history, audio)."""
    if str(ENGINE_DIR) not in sys.path:
        sys.path.insert(0, str(ENGINE_DIR))


@dataclass
class Sentence:
    index: int
    text: str
    paragraph: int          # global paragraph number
    last_in_paragraph: bool
    documentary: bool       # True once the first chapter marker has passed (slower read)


@dataclass
class Chapter:
    number: str             # "PART ONE"
    title: str              # "THE KINGS"
    before_sentence: int    # index of the first sentence after the marker


def split_script(text: str) -> tuple[list[Sentence], list[Chapter]]:
    """The skill's voice.py rules: chapter lines are pauses, blank lines split paragraphs,
    sentences end at . ! or ?. Returns sentences in reading order and the chapter markers."""
    sentences: list[Sentence] = []
    chapters: list[Chapter] = []
    pos, documentary, para_no = 0, False, 0
    blocks = []
    for m in CHAPTER_RE.finditer(text):
        blocks.append(("text", text[pos:m.start()]))
        blocks.append(("chapter", (m.group(1), m.group(2))))
        pos = m.end()
    blocks.append(("text", text[pos:]))
    for kind, val in blocks:
        if kind == "chapter":
            chapters.append(Chapter(val[0], val[1], len(sentences)))
            documentary = True
            continue
        paras = [p.strip() for p in re.split(r"\n\s*\n", val.strip()) if p.strip()]
        for pi, para in enumerate(paras):
            sents = [s.strip() for s in SENTENCE_SPLIT.split(para) if s.strip()]
            for si, s in enumerate(sents):
                sentences.append(Sentence(len(sentences), s, para_no, si == len(sents) - 1 and pi < len(paras) - 1,
                                          documentary))
            para_no += 1
    return sentences, chapters


def numbered_script(text: str) -> str:
    """The script with [S12] before every sentence, for the shot planner."""
    sentences, chapters = split_script(text)
    marks = {c.before_sentence: c for c in chapters}
    out, para = [], -1
    for s in sentences:
        if s.index in marks:
            c = marks.pop(s.index)
            out.append(f"\n[CHAPTER: {c.number} | {c.title}]\n")
        if s.paragraph != para:
            out.append("\n")
            para = s.paragraph
        out.append(f"[S{s.index}] {s.text} ")
    for c in marks.values():
        out.append(f"\n[CHAPTER: {c.number} | {c.title}]\n")
    return "".join(out).strip()


def preview_cut(text: str, min_words: int = 190) -> str:
    """Cold open + promise + the start of the film, about 60-90 seconds.

    Cuts at a paragraph break once min_words are reached and at least one chapter
    marker (so the preview shows a chapter card) is included."""
    parts = re.split(r"\n\s*\n", text.strip())
    out, words, saw_chapter = [], 0, False
    for part in parts:
        out.append(part)
        if CHAPTER_RE.search(part):
            saw_chapter = True
            continue
        words += len(part.split())
        if saw_chapter and words >= min_words:
            break
    return "\n\n".join(out) + "\n"


def humanize(text: str) -> str:
    """Mechanical clean-up of the skill's banned patterns (the rest is in the prompt)."""
    text = re.sub(r"\s*[—–]\s*", ", ", text)          # no em/en dashes
    text = re.sub(r",\s*,", ",", text)
    return text
