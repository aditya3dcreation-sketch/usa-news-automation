"""Thin wrapper around the Claude API for structured JSON generation."""

from __future__ import annotations

import json

import anthropic

MODEL = "claude-opus-5-5"


class GenerationError(RuntimeError):
    pass


def generate_json(
    system: str,
    prompt: str,
    schema: dict,
    *,
    effort: str = "high",
    max_tokens: int = 64000,
) -> dict:
    """Ask Claude for a JSON object matching `schema` and return it parsed.

    Streams the response (long outputs would otherwise hit HTTP timeouts) and
    enables server-side refusal fallbacks so a classifier false positive on
    e.g. a war history chapter is retried on another model instead of failing.
    """
    client = anthropic.Anthropic()
    with client.beta.messages.stream(
        model=MODEL,
        max_tokens=max_tokens,
        system=system,
        messages=[{"role": "user", "content": prompt}],
        thinking={"type": "adaptive"},
        output_config={
            "effort": effort,
            "format": {"type": "json_schema", "schema": schema},
        },
        betas=["server-side-fallback-2026-07-01"],
        fallbacks="default",
    ) as stream:
        message = stream.get_final_message()

    if message.stop_reason == "refusal":
        raise GenerationError(f"Claude declined the request: {message.stop_details}")
    if message.stop_reason == "max_tokens":
        raise GenerationError("Response hit max_tokens before finishing")

    text = next((b.text for b in message.content if b.type == "text"), None)
    if text is None:
        raise GenerationError(f"No text in response (stop_reason={message.stop_reason})")
    return json.loads(text)


def obj(properties: dict, required: list[str] | None = None) -> dict:
    """JSON-schema object helper: every property required, no extras."""
    return {
        "type": "object",
        "properties": properties,
        "required": required if required is not None else list(properties),
        "additionalProperties": False,
    }


def arr(items: dict) -> dict:
    return {"type": "array", "items": items}


STR = {"type": "string"}
INT = {"type": "integer"}
