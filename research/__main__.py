"""Build a research pack for one stock.

    python -m research NVDA --title "Nvidia Is Down 43% From Its High. Cheap or a Value Trap?"
    python -m research NVDA --docs     # also download filing text (needs SCOUT_USER_AGENT with a contact)
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

from . import pack, report


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="research")
    ap.add_argument("ticker")
    ap.add_argument("--title", help="the chosen video title")
    ap.add_argument("--docs", action="store_true", help="download filing documents as text")
    ap.add_argument("--out", default="data/research")
    args = ap.parse_args(argv)

    out = Path(args.out) / args.ticker.upper()
    p = pack.build(args.ticker, docs_dir=out / "docs" if args.docs else None,
                   log=lambda m: print(m, file=sys.stderr))
    stem = re.sub(r"[^a-z0-9]+", "-", (args.title or "factsheet").lower()).strip("-")[:60]
    md, js = out / f"{stem}.md", out / f"{stem}.json"
    out.mkdir(parents=True, exist_ok=True)
    md.write_text(report.to_markdown(p, args.title))
    js.write_text(report.to_json(p, args.title))
    print(f"{len(p.facts)} facts, {len(p.flags)} flags, {len(p.filings)} filings, {len(p.headlines)} headlines")
    for f in p.flags:
        print(" -", f)
    print(f"\nFact sheet: {md}\nJSON:       {js}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
