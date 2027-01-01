"""Research, script and fact-check in the skill's format ("The ENTIRE History of X")."""

from __future__ import annotations

from .config import Config
from .llm import STR, arr, generate_json, obj
from .skill import humanize, reference, split_script

WPM = 145


def _system(cfg: Config) -> str:
    return f"""You are the head writer and researcher of {cfg.channel_name}, a YouTube channel of \
"The ENTIRE History of X" documentaries. Follow the channel's house rules exactly.

<legal_and_trust_rules>
{reference('legal')}
</legal_and_trust_rules>

<script_formula>
{reference('script')}
</script_formula>

Humanizer rules (the script must not read as machine-written): no em or en dashes; no \
"not just X but Y"; no "let's dive in", "little did they know", "buckle up", "in this video"; \
no rhetorical triplets in every paragraph; vary sentence length; plain words over grand ones."""


SOURCES_SCHEMA = obj({
    "sources_md": STR,
    "eras": arr(obj({"title": STR, "dates": STR, "summary": STR})),
})

SCRIPT_SCHEMA = obj({
    "script": STR,
    "titles": arr(STR),
    "hook": STR,
    "cold_open_label": STR,
    "tags": arr(STR),
    "thumbnail_text": STR,
    "thumbnail_ideas": arr(STR),
    "sources_line": STR,
})

CHECK_SCHEMA = obj({
    "issues": arr(obj({
        "quote": STR, "problem": STR, "fix": STR,
        "severity": {"type": "string", "enum": ["high", "medium", "low"]},
    })),
    "overall": STR,
})


def research(cfg: Config, topic: str, minutes: int) -> dict:
    prompt = f"""Subject: {topic}. Planned length: {minutes} minutes.

Do the research step. Write `sources_md`, a Markdown research file: every date, number, \
name and quote the film could use, each with its source (ancient author and work, or modern \
historian and book). Mark traditional dates and legends as such. Add a "Historians disagree" \
section for contested points; those become on-screen tags. Only include sources you are \
confident exist; if unsure of a citation, describe the scholarly consensus instead of \
inventing a title.

Also return `eras`: the chapter plan, one era per chapter, about one chapter every 2 to 3 \
minutes (so about {max(2, round(minutes / 2.5))} eras), in time order, each with a 1-3 word \
title in capitals, its dates, and a summary."""
    return generate_json(_system(cfg), prompt, SOURCES_SCHEMA, effort="high")


def write(cfg: Config, topic: str, minutes: int, research_result: dict) -> dict:
    words = minutes * WPM
    eras = "\n".join(f"- {e['title']} ({e['dates']}): {e['summary']}" for e in research_result["eras"])
    prompt = f"""Write the full narration for "{topic}": about {words} words ({minutes} minutes \
at {WPM} words a minute).

Use only facts from this research file:
<sources>
{research_result['sources_md']}
</sources>

Chapter plan:
{eras}

Format of `script` (plain text, it is read aloud by a voice engine):
- Paragraphs of 2 to 4 sentences, separated by a blank line.
- Each chapter marker on its own line between paragraphs: [CHAPTER: PART ONE | THE KINGS]. \
Numbers in words (PART ONE, PART TWO...). The cold open and the promise come before the first marker.
- Every sentence ends with . ! or ? (the narrator pauses there).
- Dates and numbers written the way they are spoken.

Also return:
- titles: 3 titles in the "The ENTIRE History of X" family, true to what the film covers.
- hook: 2 sentences for the top of the YouTube description.
- cold_open_label: a 1-3 word label for the 0:00 chapter in the description (often the opening year).
- tags: 10-15 YouTube tags.
- thumbnail_text: 2-4 words; thumbnail_ideas: 3 ideas (one striking painting or map, 2-4 words, a year).
- sources_line: a one-line "Sources:" list of the main works for the description."""
    result = generate_json(_system(cfg), prompt, SCRIPT_SCHEMA, effort="high")
    result["script"] = humanize(result["script"]).strip() + "\n"
    return result


def fact_check(cfg: Config, script: str, sources_md: str) -> dict:
    prompt = f"""Check this documentary narration line by line against the research file and \
your own knowledge. Flag: wrong dates, numbers or names; legends or later inventions stated \
as fact; ancient numbers given without "about" or a range; quotes without a real source; \
contested points presented as settled; anything a historian would object to. For each issue \
quote the exact words, explain the problem and give a corrected sentence. Ignore style.

<sources>
{sources_md}
</sources>

<script>
{script}
</script>"""
    return generate_json("You are a meticulous history fact-checker.", prompt, CHECK_SCHEMA, effort="xhigh")


def check_markdown(report: dict) -> str:
    order = {"high": 0, "medium": 1, "low": 2}
    out = ["# Fact-check", "", report["overall"], ""]
    for i in sorted(report["issues"], key=lambda x: order[x["severity"]]):
        out += [f"## [{i['severity'].upper()}] \"{i['quote']}\"", f"- Problem: {i['problem']}", f"- Fix: {i['fix']}", ""]
    if not report["issues"]:
        out.append("No issues found.")
    return "\n".join(out)


def script_stats(script: str) -> tuple[int, int, float]:
    sentences, chapters = split_script(script)
    words = sum(len(s.text.split()) for s in sentences)
    return words, len(chapters), words / WPM
