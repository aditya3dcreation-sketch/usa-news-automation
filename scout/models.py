from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime


@dataclass
class Signal:
    """One piece of evidence that something is worth a video."""

    source: str  # "news", "sec", "price", "13f"
    kind: str  # e.g. "headline", "NT 10-Q", "8-K", "drawdown", "daily_move"
    title: str
    url: str = ""
    published: datetime | None = None
    tickers: list[str] = field(default_factory=list)
    facts: dict = field(default_factory=dict)


@dataclass
class Topic:
    """Signals grouped around one subject (a ticker, a fund, or a market theme)."""

    key: str
    label: str
    signals: list[Signal] = field(default_factory=list)
    score: float = 0.0
    reasons: list[str] = field(default_factory=list)
    title_ideas: list[str] = field(default_factory=list)
    thumbnail_ideas: list[str] = field(default_factory=list)
