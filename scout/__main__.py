"""Run the topic scout.

    python -m scout                 # MarketWatch + SEC + prices, last 2 days
    python -m scout --google-news   # also Google News (personal use only, see sources/news.py)
    python -m scout --top 10 --days 3
"""
from __future__ import annotations

import argparse
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

from . import config, report, scoring, titles
from .sources import news, prices, sec


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="scout", description="Find video topics for the channel.")
    ap.add_argument("--days", type=int, default=2, help="how far back to look for news and filings")
    ap.add_argument("--top", type=int, default=15, help="how many topics to keep")
    ap.add_argument("--min-score", type=float, default=4, help="drop topics below this score")
    ap.add_argument("--out", default="output", help="folder for the report files")
    ap.add_argument("--google-news", action="store_true", help="also read Google News RSS (personal, non-commercial use only)")
    ap.add_argument("--no-news", action="store_true")
    ap.add_argument("--no-sec", action="store_true")
    ap.add_argument("--no-prices", action="store_true")
    args = ap.parse_args(argv)

    def log(msg: str) -> None:
        print(msg, file=sys.stderr)

    watch = list(config.WATCHLIST)
    signals = []
    if not args.no_news:
        log("Reading news feeds...")
        signals += news.fetch(days=args.days, google_news=args.google_news, log=log)
    if not args.no_sec:
        log("Searching SEC EDGAR...")
        signals += sec.fetch(days=max(args.days, 3), log=log)
    if not args.no_prices:
        log(f"Checking prices for {len(watch) + len(config.MACRO_TICKERS)} tickers...")
        signals += prices.fetch(watch, config.MACRO_TICKERS, log=log)

    if not signals:
        log("No signals collected. Check the network or the source errors above.")
        return 1

    topics = [titles.suggest(t) for t in scoring.rank(signals) if t.score >= args.min_score][: args.top]

    now = datetime.now(timezone.utc)
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    md_path = out / f"topics-{now:%Y-%m-%d}.md"
    json_path = out / f"topics-{now:%Y-%m-%d}.json"
    stats = Counter(s.source for s in signals)
    md_path.write_text(report.to_markdown(topics, now, stats))
    json_path.write_text(report.to_json(topics, now))

    log(f"\n{len(signals)} signals -> {len(topics)} topics\n")
    for i, t in enumerate(topics, 1):
        print(f"{i:>2}. [{t.score:>4g}] {t.label}")
        if t.title_ideas:
            print(f"      {t.title_ideas[0]}")
    log(f"\nReport: {md_path}\nJSON:   {json_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
