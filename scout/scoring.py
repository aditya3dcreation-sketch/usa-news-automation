"""Group signals into topics and score them with the channel's topic filter.

The weights follow docs/channel-breakdown-hedge-fund-explained.md, section 2:
household-name stock, tension between two facts, a big specific number, a
famous investor, a history parallel. "Smart money is moving" stories get the
biggest boost because that format produced the channel's viral videos.
"""
from __future__ import annotations

import re
from datetime import datetime, timezone

from . import config
from .models import Signal, Topic

MARKET_WORDS = ["stock market", "wall street", "s&p 500", "s&p", "nasdaq", "dow ", "stocks", "fed ",
                "treasury", "yields", "chip stocks", "tech stocks", "sox"]
BIG_NUMBER = re.compile(r"\$\s?\d|\d+(\.\d+)?\s?%|\d+\s?(billion|trillion)", re.I)


def _has(text: str, words: list[str]) -> bool:
    t = f" {text.lower()} "
    return any(w in t for w in words)


def is_noise(title: str) -> bool:
    return _has(title, config.NOISE)


def match_tickers(title: str, watchlist: dict[str, list[str]] = config.WATCHLIST) -> list[str]:
    t = f" {title.lower()} "
    found = []
    for ticker, aliases in watchlist.items():
        for a in aliases:
            # word-ish boundary so "amd" doesn't match "amdocs", "meta" alias is "meta platforms"
            if re.search(rf"(?<![a-z]){re.escape(a)}(?![a-z])", t):
                found.append(ticker)
                break
    return found


def display_name(ticker: str, signals: list[Signal]) -> str:
    for s in signals:
        if s.source == "price" and s.facts.get("name"):
            return _tidy(s.facts["name"])
        if s.facts.get("company"):
            return _tidy(s.facts["company"])
    aliases = config.WATCHLIST.get(ticker)
    return aliases[0].title() if aliases else ticker


def _tidy(name: str) -> str:
    name = re.sub(r"\b(corporation|corp|inc|incorporated|ltd|plc|co|class [ab]|company)\b\.?,?", "", name, flags=re.I)
    name = re.sub(r"\s+", " ", name).strip(" ,.")
    return name.title() if name.isupper() else name


def group(signals: list[Signal]) -> list[Topic]:
    topics: dict[str, Topic] = {}

    def add(key: str, label: str, s: Signal):
        topics.setdefault(key, Topic(key=key, label=label)).signals.append(s)

    for s in signals:
        if s.source == "news":
            if is_noise(s.title):
                continue
            s.tickers = s.tickers or match_tickers(s.title)
        if s.source == "13f":
            add(f"FUND:{s.facts['cik']}", s.facts["fund"], s)
        elif s.tickers:
            for t in s.tickers:
                key = "BRK-B" if t.startswith("BRK") else t
                add(key, key, s)
        elif s.source == "price" and s.facts.get("macro"):
            add("MARKET", "The whole market", s)
        elif s.source == "news" and _has(s.title, MARKET_WORDS):
            add("MARKET", "The whole market", s)
        elif s.source == "news":
            add(f"NEWS:{s.title.lower()[:80]}", s.title, s)
        elif s.facts.get("company"):
            add(f"CO:{s.facts['company'].lower()}", _tidy(s.facts["company"]), s)
        else:
            add(f"OTHER:{s.title.lower()[:80]}", s.title, s)

    for key, topic in topics.items():
        if not key.startswith(("MARKET", "FUND:", "NEWS:", "OTHER:", "CO:")):
            topic.label = display_name(key, topic.signals)
    return list(topics.values())


def score(topic: Topic, now: datetime | None = None) -> Topic:
    now = now or datetime.now(timezone.utc)
    pts = 0.0
    why: list[str] = []
    sig = topic.signals
    news = [s for s in sig if s.source == "news"]
    text = " | ".join(s.title for s in news)

    def bump(n: float, reason: str):
        nonlocal pts
        pts += n
        why.append(f"+{n:g} {reason}")

    if topic.key in config.WATCHLIST:
        bump(2, "household-name stock")
    if news:
        bump(min(len(news), 5), f"{len(news)} headline(s) in the window")
    if news and _has(text, config.SMART_MONEY):
        bump(3, "smart-money angle (the viral format)")
    if news and _has(text, config.FAMOUS_INVESTORS):
        bump(2, "famous investor in the story")
    if news and _has(text, config.TENSION):
        bump(1, "built-in tension (but / yet / despite)")
    if news and _has(text, config.FEAR):
        bump(1, "fear angle (crash, drop, delay)")
    if news and BIG_NUMBER.search(text):
        bump(1, "big specific number in a headline")
    if news and _has(text, config.HISTORY):
        bump(1, "history parallel")

    for s in sig:
        if s.kind in config.RED_FLAG_FORMS:
            if topic.key in config.WATCHLIST:
                bump(4, f"SEC red flag: {s.kind}")
            else:
                bump(1, f"SEC red flag: {s.kind} (company not on the watchlist)")
        elif s.kind == "8-K":
            bump(4 if "4.02" in s.facts.get("items", []) else 2, f"8-K: {s.title.split(': ', 1)[-1]}")
        elif s.kind == "13F":
            age = (now - s.published).days if s.published else 99
            if age <= 7:
                bump(4, f"famous fund disclosed holdings {age} day(s) ago")
            else:
                bump(2, f"famous fund disclosed holdings {age} days ago")
        elif s.kind == "drawdown":
            dd = s.facts["drawdown_pct"]
            bump(2 if dd >= 30 else 1, f"{dd:.0f}% below 52-week high")
        elif s.kind == "daily_move":
            bump(2, f"{s.facts['day_pct']:+.1f}% in a day")
        elif s.kind == "weekly_move":
            bump(1, f"{s.facts['week_pct']:+.1f}% in a week")

    kinds = {s.source for s in sig}
    if len(kinds) >= 2:
        bump(2, f"confirmed by {len(kinds)} source types ({', '.join(sorted(kinds))})")

    # A lone headline with nothing else is rarely a full video.
    if topic.key.startswith("NEWS:") and len(sig) == 1:
        pts *= 0.5
        why.append("x0.5 single headline, no other evidence")

    topic.score = round(pts, 1)
    topic.reasons = why
    return topic


def rank(signals: list[Signal], now: datetime | None = None) -> list[Topic]:
    topics = [score(t, now) for t in group(signals)]
    return sorted(topics, key=lambda t: t.score, reverse=True)
