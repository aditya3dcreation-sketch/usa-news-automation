"""Write the research pack as a fact sheet (Markdown) and facts.json for the script writer."""
from __future__ import annotations

import json
from dataclasses import asdict

from .pack import Pack
from .xbrl import LABELS

TABLE_METRICS = ["revenue", "gross_profit", "operating_income", "net_income", "investment_gains",
                 "operating_cash_flow", "capex", "free_cash_flow", "buybacks", "receivables", "inventory",
                 "long_term_debt", "backlog", "purchase_commitments", "equity_investments", "private_stakes"]


def to_markdown(p: Pack, title: str | None = None) -> str:
    L = [f"# Research pack: {p.company} ({p.ticker})", ""]
    if title:
        L += [f"**Video:** {title}", ""]
    L += [f"Generated {p.generated:%Y-%m-%d %H:%M UTC}. Every number below has a source. "
          "The script may use only these numbers; anything else must be added here with a source first.", ""]

    if p.flags:
        L += ["## Tensions and red flags (hook material)", ""]
        L += [f"- {x}" for x in p.flags] + [""]

    L += ["## Key facts", "", "| Fact | Value | Source |", "|---|---|---|"]
    for f in p.facts:
        extra = f" ({f.note})" if f.note and f.note != "signed" else ""
        L.append(f"| {f.label} | **{f.show()}**{extra} | {f.source} |")
    L.append("")

    ends = sorted({e for k in TABLE_METRICS for e, _, _ in p.quarters.get(k, [])})[-8:]
    if ends:
        L += ["## Quarter by quarter ($ billions)", "", "| Metric | " + " | ".join(ends) + " |",
              "|---|" + "---|" * len(ends)]
        for k in TABLE_METRICS:
            row = {e: v for e, v, _ in p.quarters.get(k, [])}
            if row:
                L.append(f"| {LABELS[k]} | " + " | ".join(f"{row[e]:.1f}" if e in row else "" for e in ends) + " |")
        L += ["", "Source: SEC XBRL company facts (10-Q/10-K). Quarters rebuilt from year-to-date totals where needed.", ""]

    L += ["## Filings in the last 120 days", ""]
    for f in p.filings:
        doc = f" · text: `{f.text_file}`" if f.text_file else ""
        ex = "".join(f" · exhibit: `{e}`" for e in f.exhibits)
        L.append(f"- {f.filed}: [{f.what}]({f.url}){doc}{ex}")
    L.append("")

    if p.headlines:
        L += ["## Recent headlines", ""]
        for h in sorted(p.headlines, key=lambda h: h.published or p.generated, reverse=True):
            when = h.published.strftime("%b %d") if h.published else ""
            L.append(f"- {when}: [{h.title}]({h.url}) ({h.facts.get('publisher', '')})")
        L.append("")

    L += ["## Still missing (fill before writing the script)", ""]
    L += [f"- [ ] {g}" for g in p.gaps] + [""]
    return "\n".join(L)


def to_json(p: Pack, title: str | None = None) -> str:
    return json.dumps({
        "ticker": p.ticker, "company": p.company, "title": title, "generated": p.generated.isoformat(),
        "facts": [asdict(f) for f in p.facts], "flags": p.flags, "gaps": p.gaps,
        "quarters": p.quarters,
        "filings": [asdict(f) | {"what": f.what} for f in p.filings],
        "headlines": [{"title": h.title, "url": h.url, "published": h.published.isoformat() if h.published else None,
                       "publisher": h.facts.get("publisher")} for h in p.headlines],
    }, indent=2)
