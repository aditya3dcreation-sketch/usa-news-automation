"""News headlines from RSS feeds."""
from __future__ import annotations

import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from urllib.parse import quote_plus

from .. import http
from ..models import Signal

# MarketWatch (Dow Jones) public RSS feeds.
MARKETWATCH_FEEDS = {
    "MarketWatch Top Stories": "https://feeds.content.dowjones.io/public/rss/mw_topstories",
    "MarketWatch Bulletins": "https://feeds.content.dowjones.io/public/rss/mw_bulletins",
    "MarketWatch MarketPulse": "https://feeds.content.dowjones.io/public/rss/mw_marketpulse",
}

# Google News RSS is the richest source, but its feed terms allow only personal,
# non-commercial use, so it is off unless you turn it on with --google-news.
GOOGLE_NEWS_QUERIES = [
    "stock market",
    "stock plunge OR crash OR selloff",
    "Wall Street selling stocks",
    "hedge fund 13F stake",
    "Warren Buffett OR Berkshire",
]


def google_news_url(query: str, days: int) -> str:
    q = quote_plus(f"{query} when:{days}d")
    return f"https://news.google.com/rss/search?q={q}&hl=en-US&gl=US&ceid=US:en"


def parse_rss(xml_bytes: bytes, feed_name: str) -> list[Signal]:
    root = ET.fromstring(xml_bytes)
    out: list[Signal] = []
    for item in root.iter("item"):
        title = (item.findtext("title") or "").strip()
        if not title:
            continue
        published = None
        raw_date = item.findtext("pubDate")
        if raw_date:
            try:
                published = parsedate_to_datetime(raw_date)
                if published.tzinfo is None:
                    published = published.replace(tzinfo=timezone.utc)
            except (TypeError, ValueError):
                published = None
        source_el = item.find("source")
        publisher = source_el.text if source_el is not None and source_el.text else feed_name
        # Google News appends " - Publisher" to titles; strip it.
        if source_el is not None and title.endswith(f" - {publisher}"):
            title = title[: -len(f" - {publisher}")]
        out.append(
            Signal(
                source="news",
                kind="headline",
                title=title,
                url=(item.findtext("link") or "").strip(),
                published=published,
                facts={"publisher": publisher, "feed": feed_name},
            )
        )
    return out


def fetch(days: int = 2, google_news: bool = False, log=print) -> list[Signal]:
    feeds = dict(MARKETWATCH_FEEDS)
    if google_news:
        for q in GOOGLE_NEWS_QUERIES:
            feeds[f"Google News: {q}"] = google_news_url(q, days)

    cutoff = datetime.now(timezone.utc).timestamp() - days * 86400
    seen: set[str] = set()
    signals: list[Signal] = []
    for name, url in feeds.items():
        try:
            items = parse_rss(http.get(url), name)
        except (http.FetchError, ET.ParseError) as e:
            log(f"  ! news feed failed: {name}: {e}")
            continue
        for s in items:
            if s.published and s.published.timestamp() < cutoff:
                continue  # some feeds keep months-old items
            norm = s.title.lower()
            if norm in seen:
                continue
            seen.add(norm)
            signals.append(s)
    return signals
