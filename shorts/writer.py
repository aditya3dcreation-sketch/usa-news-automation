"""Write a new script with Claude (needs ANTHROPIC_API_KEY or `ant auth login`)."""
from __future__ import annotations

import json

from .assets import has_emoji
from .script import FX, Script

MODEL = "claude-opus-5-5"

SYSTEM = """You write scripts for a YouTube Shorts series called "How you invented ___".

FORMAT
- Second person: the viewer is the inventor, a regular person stuck with an everyday problem.
- Arc: THE PROBLEM -> 2 or 3 failed attempts (each followed by a scene where it goes wrong) -> the working invention -> outro.
- Each failed attempt must fix the previous attempt's flaw but create a new, funny flaw. The final design combines the lessons.
- Base the attempts on how the object really evolved where you can (earlier real versions make the best "tries"), but keep it playful. Never state specific dates, names, or numbers you are not sure of.
- 8 to 10 scenes, 95-125 words in total. Each "say" is 1-2 punchy spoken sentences, max 22 words, no emoji, no hashtags.
- The first scene is the hook: the problem in the first 3 seconds, vivid and relatable.
- The last scene says "Congratulations. You just invented <object>." and has outro=true.

SCENE FIELDS
- tag: short label shown on screen: "The problem", "Try #1", "Try #2", "Try #3", or "" (empty for consequence scenes and outro).
- props: 1-3 standard Unicode emoji that visually show the scene (objects, people, animals, weather). No flags, no skin-tone modifiers, no text symbols. Prefer common emoji.
- fx: one of {fx}. Use it when it helps (rain for wet problems, night for sleep, heat for hot, wind for blowing, confetti for the outro).
- result: "fail" on the scene where an attempt goes wrong, "win" on the scene where the final invention works, otherwise "".

Also return a one-sentence YouTube description and 4-6 hashtags (include #shorts).""".format(fx=", ".join(FX))

SCENE_SCHEMA = {
    "type": "object",
    "properties": {
        "say": {"type": "string"},
        "tag": {"type": "string"},
        "props": {"type": "array", "items": {"type": "string"}},
        "fx": {"type": "string", "enum": FX},
        "result": {"type": "string", "enum": ["", "fail", "win"]},
        "outro": {"type": "boolean"},
    },
    "required": ["say", "tag", "props", "fx", "result", "outro"],
    "additionalProperties": False,
}

SCHEMA = {
    "type": "object",
    "properties": {
        "object": {"type": "string", "description": "e.g. 'the umbrella', 'toilet paper'"},
        "title": {"type": "string", "description": "e.g. 'How you invented the umbrella! ☔' (one emoji at the end)"},
        "description": {"type": "string"},
        "hashtags": {"type": "array", "items": {"type": "string"}},
        "scenes": {"type": "array", "items": SCENE_SCHEMA},
    },
    "required": ["object", "title", "description", "hashtags", "scenes"],
    "additionalProperties": False,
}


def write_script(topic: str, avoid: list[str] | None = None) -> Script:
    import anthropic

    client = anthropic.Anthropic()
    prompt = f"Write the script for: {topic}"
    if avoid:
        prompt += "\nThese emoji are not available, do not use them: " + " ".join(avoid)
    response = client.beta.messages.create(
        model=MODEL,
        max_tokens=16000,
        betas=["server-side-fallback-2026-07-01"],
        fallbacks="default",
        system=SYSTEM,
        output_config={"effort": "medium", "format": {"type": "json_schema", "schema": SCHEMA}},
        messages=[{"role": "user", "content": prompt}],
    )
    if response.stop_reason == "refusal":
        raise RuntimeError(f"Claude declined to write a script for {topic!r}")
    if response.stop_reason == "max_tokens":
        raise RuntimeError("Response was cut off (max_tokens)")
    text = next(b.text for b in response.content if b.type == "text")
    script = Script.from_dict(json.loads(text))

    missing = sorted({p for s in script.scenes for p in s.props if not has_emoji(p)})
    if missing and not avoid:
        return write_script(topic, avoid=missing)
    return script
