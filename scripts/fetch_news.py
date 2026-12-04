#!/usr/bin/env python3
"""IPL aur Indian cricket ki news RSS feeds se laata hai.

- docs/data/news.json me latest news save karta hai (website isi file ko padhti hai)
- Agar TELEGRAM_BOT_TOKEN aur TELEGRAM_CHANNEL_ID set hain, to nayi news
  Telegram channel par post karta hai.

Sirf Python standard library use hoti hai, koi pip install nahi chahiye.
Local test: python scripts/fetch_news.py --from-file sample.xml --dry-run
"""

import argparse
import email.utils
import html
import json
import os
import re
import sys
import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
NEWS_FILE = ROOT / "docs" / "data" / "news.json"
POSTED_FILE = ROOT / "data" / "posted.json"

MAX_ITEMS = 150          # website par kitni news rakhni hai
MAX_POSTS_PER_RUN = 5    # ek run me Telegram par max kitni post (spam se bachne ke liye)


def google_news(query: str, lang: str = "en") -> str:
    ceid = "IN:hi" if lang == "hi" else "IN:en"
    hl = "hi" if lang == "hi" else "en-IN"
    q = urllib.parse.quote(query)
    return f"https://news.google.com/rss/search?q={q}&hl={hl}&gl=IN&ceid={ceid}"


# (feed URL, category, language)
FEEDS = [
    (google_news("IPL cricket when:2d"), "IPL", "en"),
    (google_news("IPL auction OR IPL retention when:7d"), "IPL", "en"),
    (google_news("Team India cricket when:2d"), "Team India", "en"),
    (google_news("BCCI when:3d"), "Team India", "en"),
    (google_news("आईपीएल क्रिकेट when:2d", "hi"), "IPL", "hi"),
    (google_news("टीम इंडिया क्रिकेट when:2d", "hi"), "Team India", "hi"),
]

IPL_WORDS = re.compile(
    r"\b(IPL|Indian Premier League|auction|retention|CSK|MI|RCB|KKR|SRH|DC|PBKS|RR|LSG|GT|"
    r"Chennai Super Kings|Mumbai Indians|Royal Challengers|Kolkata Knight Riders|"
    r"Sunrisers|Delhi Capitals|Punjab Kings|Rajasthan Royals|Lucknow Super Giants|"
    r"Gujarat Titans)\b|आईपीएल",
    re.IGNORECASE,
)


def fetch(url: str) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (cricket-news-bot)"})
    with urllib.request.urlopen(req, timeout=20) as resp:
        return resp.read()


def clean(text: str) -> str:
    text = re.sub(r"<[^>]+>", " ", text or "")
    return re.sub(r"\s+", " ", html.unescape(text)).strip()


def parse_feed(raw: bytes, category: str, lang: str) -> list[dict]:
    items = []
    root = ET.fromstring(raw)
    for it in root.iter("item"):
        title = clean(it.findtext("title", ""))
        link = (it.findtext("link") or "").strip()
        if not title or not link:
            continue
        source = clean(it.findtext("source", ""))
        # Google News title ke end me " - Source" hota hai, use hata do
        if source and title.endswith(f" - {source}"):
            title = title[: -len(source) - 3].strip()
        published = it.findtext("pubDate", "")
        try:
            dt = email.utils.parsedate_to_datetime(published)
            if dt.tzinfo is None:
                dt = dt.replace(tzinfo=timezone.utc)
        except (TypeError, ValueError):
            dt = datetime.now(timezone.utc)
        cat = category
        if cat != "IPL" and IPL_WORDS.search(title):
            cat = "IPL"
        items.append({
            "id": key_for(title),
            "title": title,
            "link": link,
            "source": source,
            "category": cat,
            "lang": lang,
            "published": dt.astimezone(timezone.utc).isoformat(),
        })
    return items


def key_for(title: str) -> str:
    """Duplicate news pehchanne ke liye normalized title."""
    return re.sub(r"[^\w]+", "", title.lower())[:80]


def load_json(path: Path, default):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (FileNotFoundError, json.JSONDecodeError):
        return default


def save_json(path: Path, data) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def post_to_telegram(item: dict, token: str, channel: str) -> bool:
    emoji = "🏏" if item["category"] == "IPL" else "🇮🇳"
    tag = "#IPL" if item["category"] == "IPL" else "#TeamIndia"
    text = (
        f"{emoji} <b>{html.escape(item['title'])}</b>\n\n"
        f"📰 {html.escape(item['source'] or 'News')}\n"
        f"🔗 <a href=\"{html.escape(item['link'])}\">Poori khabar padhein</a>\n\n"
        f"{tag} #Cricket"
    )
    data = urllib.parse.urlencode({
        "chat_id": channel,
        "text": text,
        "parse_mode": "HTML",
        "disable_web_page_preview": "false",
    }).encode()
    url = f"https://api.telegram.org/bot{token}/sendMessage"
    try:
        with urllib.request.urlopen(urllib.request.Request(url, data=data), timeout=20) as r:
            return json.load(r).get("ok", False)
    except Exception as exc:  # noqa: BLE001
        print(f"  Telegram error: {exc}", file=sys.stderr)
        return False


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--from-file", help="Network ke bajaye local RSS file se padhein (testing)")
    ap.add_argument("--dry-run", action="store_true", help="Telegram par post na karein")
    args = ap.parse_args()

    fresh: list[dict] = []
    if args.from_file:
        fresh = parse_feed(Path(args.from_file).read_bytes(), "Team India", "en")
    else:
        for url, cat, lang in FEEDS:
            try:
                got = parse_feed(fetch(url), cat, lang)
                print(f"{cat}/{lang}: {len(got)} items")
                fresh.extend(got)
            except Exception as exc:  # noqa: BLE001
                print(f"Feed fail ({cat}/{lang}): {exc}", file=sys.stderr)

    existing = load_json(NEWS_FILE, {"items": []}).get("items", [])
    by_id = {i["id"]: i for i in existing}
    new_items = []
    for i in fresh:
        if i["id"] not in by_id:
            by_id[i["id"]] = i
            new_items.append(i)

    items = sorted(by_id.values(), key=lambda i: i["published"], reverse=True)[:MAX_ITEMS]
    save_json(NEWS_FILE, {
        "updated": datetime.now(timezone.utc).isoformat(),
        "items": items,
    })
    print(f"Total {len(items)} news saved, {len(new_items)} nayi.")

    token = os.environ.get("TELEGRAM_BOT_TOKEN")
    channel = os.environ.get("TELEGRAM_CHANNEL_ID")
    if args.dry_run or not token or not channel:
        print("Telegram posting skip (dry-run ya token/channel set nahi).")
        return 0

    posted = load_json(POSTED_FILE, [])
    posted_set = set(posted)
    queue = [i for i in sorted(new_items, key=lambda i: i["published"]) if i["id"] not in posted_set]
    for item in queue[-MAX_POSTS_PER_RUN:]:
        if post_to_telegram(item, token, channel):
            posted.append(item["id"])
            print(f"  Posted: {item['title']}")
            time.sleep(3)
    save_json(POSTED_FILE, posted[-1000:])
    return 0


if __name__ == "__main__":
    sys.exit(main())
