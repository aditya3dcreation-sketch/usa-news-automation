"""Script generation: outline -> chapter scripts (with visual cues) -> fact-check."""

from __future__ import annotations

import json
import re
from pathlib import Path

from .config import Config
from .llm import INT, STR, arr, generate_json, obj

SYSTEM = """You are the head writer of {channel}, an English-language YouTube channel of \
long-form history documentaries (35-50 minutes) narrated by a single voice over maps, \
paintings, photos and archival imagery.

House style:
- Spoken English for the ear: short-to-medium sentences, concrete nouns, active verbs, \
numbers written as they are spoken ("about two hundred thousand").
- Story first. Every chapter turns on people, decisions and consequences, not lists of dates.
- Open loops: end chapters on a question or a turn that pulls the viewer into the next one.
- Be accurate. Use dates and figures that are well established. When historians disagree \
or numbers are estimates, say so in the narration ("perhaps", "historians estimate"). \
Never invent quotes; only quote words that are well attested, and attribute them.
- Treat violence, colonialism and atrocities seriously and without sensationalism.
- No filler ("in this video", "let's dive in", "buckle up"). No calls to subscribe \
inside chapters; the outro may have one short line.
"""

VISUAL = obj(
    {
        "kind": {"type": "string", "enum": ["image", "map"]},
        "query": STR,
        "regions": arr(STR),
        "caption": STR,
    }
)

SCENE = obj({"narration": STR, "visual": VISUAL})

OUTLINE_SCHEMA = obj(
    {
        "video_title": STR,
        "hook": STR,
        "recurring_device": STR,
        "home_region": arr(STR),
        "thumbnail_text": STR,
        "tags": arr(STR),
        "chapters": arr(obj({"title": STR, "summary": STR, "key_events": arr(STR), "target_words": INT})),
    }
)

SECTION_SCHEMA = obj({"scenes": arr(SCENE)})

FACTCHECK_SCHEMA = obj(
    {
        "issues": arr(
            obj(
                {
                    "scene_id": STR,
                    "claim": STR,
                    "problem": STR,
                    "suggested_fix": STR,
                    "severity": {"type": "string", "enum": ["high", "medium", "low"]},
                }
            )
        ),
        "overall_assessment": STR,
    }
)

VISUAL_RULES = """Split the narration into scenes of 2-4 sentences (roughly 35-80 words each). \
Each scene gets one visual shown full screen while it is narrated:
- kind "map": a map that highlights `regions`, a list of ISO 3166-1 alpha-3 codes of \
present-day countries (e.g. ["ITA"], ["SAU","YEM","OMN"]). Use maps for geography, \
borders, campaigns, migrations, trade routes. `query` is "".
- kind "image": `query` is a short Wikimedia Commons search (3-6 words) likely to find a \
real public-domain or CC-licensed painting, photo, engraving, artifact or site photo, \
e.g. "Battle of Lepanto painting", "Cahokia Monks Mound aerial", "Meiji Emperor portrait". \
Prefer specific named works, people, places and artifacts over abstract ideas. \
`regions` is [].
- `caption`: optional on-screen label of at most 6 words (a place, a name, a year), or "".
Vary the visuals: no more than two maps in a row."""


def slugify(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")[:80]


def make_outline(cfg: Config, topic: str) -> dict:
    words = cfg.target_words
    prompt = f"""Plan a documentary: "{topic}".

Target length: about {cfg.target_minutes} minutes of narration (~{words} words) in \
{cfg.chapters} chapters, plus a cold open (~250 words) and a short outro (~150 words) \
that are NOT part of the chapter list.

Return:
- video_title: a YouTube title in the proven style of the niche, e.g. "The ENTIRE History \
of Portugal in {{N}} Minutes" or "Norse Mythology Explained in {{N}} Minutes". Keep the \
literal placeholder {{N}}; the real runtime is filled in after rendering.
- hook: 2-3 sentences for the top of the YouTube description; open on one vivid, \
concrete, true scene.
- recurring_device: one framing device used throughout (e.g. "the whole history on a \
24-hour clock", "a running population counter", "one city seen across 3,000 years").
- home_region: ISO alpha-3 codes of the present-day countries that best frame the topic.
- thumbnail_text: 1-3 words, all caps.
- tags: 10-15 YouTube tags.
- chapters: chronological, each with a punchy title (2-6 words), a summary, the key \
events to cover, and target_words (they should add up to about {words - 400})."""
    return generate_json(SYSTEM.format(channel=cfg.channel_name), prompt, OUTLINE_SCHEMA)


def write_section(cfg: Config, outline: dict, kind: str, index: int, previous_tail: str) -> list[dict]:
    chapters_list = "\n".join(
        f"{i + 1}. {c['title']}: {c['summary']}" for i, c in enumerate(outline["chapters"])
    )
    context = f"""Documentary: {outline['video_title']}
Recurring device: {outline['recurring_device']}
Chapters:
{chapters_list}
"""
    if kind == "cold_open":
        task = """Write the COLD OPEN (~250 words). Start in the middle of one dramatic, true \
moment, then pull back to promise the whole sweep of the story and introduce the \
recurring device. End with a line that launches chapter 1."""
    elif kind == "outro":
        task = """Write the OUTRO (~150 words). Bring the story to the present day, close \
the recurring device, and land one memorable final thought. One short, natural line \
inviting viewers to subscribe for the next story is allowed at the very end."""
    else:
        ch = outline["chapters"][index]
        task = f"""Write CHAPTER {index + 1}: "{ch['title']}" (~{ch['target_words']} words).
Summary: {ch['summary']}
Must cover: {'; '.join(ch['key_events'])}
Do not repeat the chapter title as the first line. Pick up naturally from where the \
previous section ended and finish with a turn that leads into the next chapter."""

    prompt = f"""{context}
The previous section ended with:
\"\"\"{previous_tail or '(this is the start of the video)'}\"\"\"

{task}

{VISUAL_RULES}"""
    result = generate_json(SYSTEM.format(channel=cfg.channel_name), prompt, SECTION_SCHEMA)
    return result["scenes"]


def write_script(cfg: Config, topic: str, log=print) -> dict:
    log(f"Outlining: {topic}")
    outline = make_outline(cfg, topic)
    sections = [{"kind": "cold_open", "title": "Cold Open"}]
    sections += [{"kind": "chapter", "title": c["title"]} for c in outline["chapters"]]
    sections += [{"kind": "outro", "title": "Outro"}]

    tail = ""
    chapter_index = 0
    for n, section in enumerate(sections):
        log(f"Writing section {n + 1}/{len(sections)}: {section['title']}")
        idx = chapter_index if section["kind"] == "chapter" else -1
        scenes = write_section(cfg, outline, section["kind"], idx, tail)
        if section["kind"] == "chapter":
            chapter_index += 1
        for i, scene in enumerate(scenes):
            scene["id"] = f"s{n:02d}-{i:02d}"
        section["scenes"] = scenes
        tail = " ".join(s["narration"] for s in scenes[-2:])

    return {
        "topic": topic,
        "slug": slugify(topic),
        **{k: outline[k] for k in ("video_title", "hook", "recurring_device", "home_region", "thumbnail_text", "tags")},
        "chapters_plan": outline["chapters"],
        "sections": sections,
    }


def fact_check(cfg: Config, script: dict) -> dict:
    lines = []
    for section in script["sections"]:
        lines.append(f"## {section['title']}")
        lines += [f"[{s['id']}] {s['narration']}" for s in section["scenes"]]
    prompt = f"""You are a meticulous history fact-checker. Review this documentary \
narration for "{script['topic']}". Flag factual errors, wrong dates or figures, \
anachronisms, invented or misattributed quotes, contested claims presented as settled, \
and statements likely to mislead. Ignore style. Cite the scene id for each issue and give \
a corrected sentence in suggested_fix. If the script is accurate, return no issues.

{chr(10).join(lines)}"""
    return generate_json(
        "You check history scripts for accuracy before publication.", prompt, FACTCHECK_SCHEMA, effort="xhigh"
    )


def iter_scenes(script: dict):
    for section in script["sections"]:
        for scene in section["scenes"]:
            yield section, scene


def word_count(script: dict) -> int:
    return sum(len(s["narration"].split()) for _, s in iter_scenes(script))


def save_script(project: Path, script: dict) -> None:
    project.mkdir(parents=True, exist_ok=True)
    (project / "script.json").write_text(json.dumps(script, indent=2, ensure_ascii=False))
    (project / "script.md").write_text(script_to_markdown(script))


def load_script(project: Path) -> dict:
    return json.loads((project / "script.json").read_text())


def script_to_markdown(script: dict) -> str:
    out = [f"# {script['video_title']}", "", f"*{script['hook']}*", ""]
    for section in script["sections"]:
        out += [f"## {section['title']}", ""]
        for s in section["scenes"]:
            v = s["visual"]
            cue = f"MAP {','.join(v['regions'])}" if v["kind"] == "map" else f"IMAGE \"{v['query']}\""
            out += [f"**[{s['id']}] {cue}**" + (f" (caption: {v['caption']})" if v["caption"] else ""), s["narration"], ""]
    return "\n".join(out)


def factcheck_to_markdown(report: dict) -> str:
    out = ["# Fact-check report", "", report["overall_assessment"], ""]
    order = {"high": 0, "medium": 1, "low": 2}
    for issue in sorted(report["issues"], key=lambda i: order[i["severity"]]):
        out += [
            f"## [{issue['severity'].upper()}] {issue['scene_id']}",
            f"- **Claim:** {issue['claim']}",
            f"- **Problem:** {issue['problem']}",
            f"- **Fix:** {issue['suggested_fix']}",
            "",
        ]
    if not report["issues"]:
        out.append("No issues found.")
    return "\n".join(out)
