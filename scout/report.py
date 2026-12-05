"""Write the ranked topics as Markdown (for people) and JSON (for the next pipeline step)."""
from __future__ import annotations

import json
from dataclasses import asdict
from datetime import datetime

from .models import Topic

RESEARCH_CHECKLIST = [
    "Exact price, date and % below the 52-week high",
    "Latest 10-Q/10-K: revenue, free cash flow, debt, capex, customer concentration, risk factors",
    "Analyst consensus: how many analysts, average target, buy/hold/sell split",
    "13F changes: which well-known funds bought or sold",
    "A history parallel with numbers (e.g. P/E then vs now)",
    "Simple DCF with bust / base / bull value per share",
    "The 2 numbers to watch over the next 3 months (the ending)",
]


def _fmt_date(d: datetime | None) -> str:
    return d.strftime("%b %d %H:%M UTC") if d else "?"


def to_markdown(topics: list[Topic], generated: datetime, stats: dict) -> str:
    lines = [
        f"# Topic scout: {generated:%Y-%m-%d}",
        "",
        f"Generated {generated:%Y-%m-%d %H:%M UTC}. "
        f"Signals: {stats.get('news', 0)} headlines, {stats.get('sec', 0)} SEC filings, "
        f"{stats.get('13f', 0)} fund 13Fs, {stats.get('price', 0)} price moves.",
        "",
        "Scores follow the topic filter in `docs/channel-breakdown-hedge-fund-explained.md`. "
        "Check every fact at the linked source before it goes in a script.",
        "",
        "| # | Topic | Score | Evidence |",
        "|---|---|---|---|",
    ]
    for i, t in enumerate(topics, 1):
        lines.append(f"| {i} | {t.label.replace('|', '/')} | {t.score:g} | {len(t.signals)} |")
    lines.append("")

    for i, t in enumerate(topics, 1):
        lines += [f"## {i}. {t.label}  (score {t.score:g})", ""]
        if t.title_ideas:
            lines.append("**Title ideas**")
            lines += [f"- {x}" for x in t.title_ideas]
            lines.append("")
        if t.thumbnail_ideas:
            lines.append("**Thumbnail text** (line 1 black / line 2 red)")
            lines += [f"- {x}" for x in t.thumbnail_ideas]
            lines.append("")
        lines.append("**Why it scored**")
        lines += [f"- {r}" for r in t.reasons]
        lines += ["", "**Evidence**"]
        for s in sorted(t.signals, key=lambda s: (s.source != "sec", s.source != "price")):
            src = s.facts.get("publisher") or s.source.upper()
            link = f"[{s.title}]({s.url})" if s.url else s.title
            lines.append(f"- `{s.source}` {link} ({src}, {_fmt_date(s.published)})")
        lines.append("")
    lines += ["---", "", "### Research checklist for the chosen topic", ""]
    lines += [f"- [ ] {x}" for x in RESEARCH_CHECKLIST]
    lines.append("")
    return "\n".join(lines)


def to_json(topics: list[Topic], generated: datetime) -> str:
    def default(o):
        if isinstance(o, datetime):
            return o.isoformat()
        raise TypeError(type(o))

    return json.dumps({"generated": generated, "topics": [asdict(t) for t in topics]},
                      default=default, indent=2)
