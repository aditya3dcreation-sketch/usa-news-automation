"""Turn a ranking into narration segments.

Every sentence is built only from the fetched numbers, so the script cannot
state anything the data does not support.
"""
from __future__ import annotations

import random
from dataclasses import dataclass

from .fetch import Dataset, Row


@dataclass
class Segment:
    kind: str            # "intro" | "rank" | "outro"
    text: str            # narration
    rank: int | None = None
    row: Row | None = None


def fmt(value: float, kind: str, spoken: bool = False) -> str:
    if kind == "money":
        return f"{round(value):,} dollars" if spoken else f"${round(value):,}"
    if kind == "percent":
        return f"{value:.1f} percent" if spoken else f"{value:.1f}%"
    if kind == "change":
        if spoken:
            return f"{'down' if value < 0 else 'up'} {abs(value):.1f} percent"
        return f"{value:+.1f}%"
    if kind == "years":
        return f"{value:.1f} years" if spoken else f"{value:.1f} yrs"
    return f"{round(value):,}"


def _compare(value: float, national: float | None, fmt_kind: str) -> str:
    if not national:
        return ""
    if fmt_kind in ("percent", "change"):
        diff = value - national
        word = "above" if diff > 0 else "below"
        noun = "rate" if fmt_kind == "percent" else "figure"
        return f"That's {abs(diff):.1f} points {word} the national {noun}."
    ratio = value / national
    if ratio >= 1.05:
        return f"That's {(ratio - 1) * 100:.0f} percent higher than the national figure."
    if ratio <= 0.95:
        return f"That's {(1 - ratio) * 100:.0f} percent lower than the national figure."
    return "That's right around the national figure."


def build(topic: dict, ranked: list[Row], ds: Dataset) -> list[Segment]:
    rnd = random.Random(topic["id"])  # varied wording, but reproducible per topic
    f = topic["format"]
    place = {"state": "states", "city": "big cities", "metro": "major metro areas"}[topic["geo"]]
    n = len(ranked)
    extreme = "highest" if topic["order"] == "desc" else "lowest"

    nat = f" Across the whole country, the {topic['metric']} is {fmt(ds.national, f, True)}." if ds.national else ""
    intro = (
        f"These are the {n} {place} in America with the {extreme} {topic['metric']}, "
        f"according to the latest {ds.source_name} data from {ds.asof_text or ds.year}.{nat} "
        f"Let's count down, starting at number {n}."
    )
    segs = [Segment("intro", intro)]

    openers = [
        "Number {r}: {name}.",
        "Coming in at number {r}, {name}.",
        "At number {r}, it's {name}.",
        "Number {r} is {name}.",
    ]
    for i, row in reversed(list(enumerate(ranked, start=1))):
        if i == 1:
            line = f"And the number one spot goes to {row.name}."
        else:
            line = rnd.choice(openers).format(r=i, name=row.name)
        line += f" The {topic['metric']} here is {fmt(row.value, f, True)}."
        cmp = _compare(row.value, ds.national, f)
        if cmp:
            line += " " + cmp
        segs.append(Segment("rank", line, rank=i, row=row))

    outro = (
        f"So that's the list. Were you surprised by any of these? "
        f"Tell us in the comments where your {'state' if topic['geo'] == 'state' else 'city'} ranks, "
        f"and subscribe for more data-driven rankings of America."
    )
    segs.append(Segment("outro", outro))
    return segs
