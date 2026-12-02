"""Draft YouTube scripts for a US retirement-money news channel.

Two modes:
  python pipeline.py news             # scan feeds.txt, pick relevant items, draft a script per item
  python pipeline.py topic "Claiming Social Security at 62 vs 70"   # draft an evergreen explainer

Drafts land in output/ as Markdown. They are DRAFTS: verify every number
against the linked official source and add your own angle before recording.
"""

from __future__ import annotations

import argparse
import datetime as dt
import re
import sys
from pathlib import Path

import anthropic
import feedparser

ROOT = Path(__file__).parent
OUTPUT_DIR = ROOT / "output"
SEEN_FILE = OUTPUT_DIR / ".seen_links"
MODEL = "claude-opus-5-5"

KEYWORDS = [
    "social security", "medicare", "medicaid", "retire", "cola", "ssi",
    "premium", "part b", "part d", "irmaa", "rmd", "ira", "401(k)",
    "tax", "deduction", "senior", "older adult", "benefit", "scam", "fraud",
    "interest rate", "inflation",
]

SYSTEM_PROMPT = """You write scripts for "Retirement Briefing", a YouTube channel that explains \
US retirement money news (Social Security, Medicare, taxes, retirement accounts) to people aged 55+.

Voice: calm, warm, plain English, short sentences. Explain every acronym the first time. \
No hype, no fear-mongering, no clickbait. Speak to the viewer as "you".

Accuracy is the top priority because viewers make real financial decisions:
- Use only facts present in the source material you are given, or well-established program rules.
- Never invent numbers, dates, dollar amounts or percentages. If a figure is needed but not in \
the source, write [VERIFY: what to look up] instead.
- Mark anything that may have changed recently with [VERIFY].
- This is educational content, not financial, tax or legal advice.

Output Markdown with exactly these sections:
## Title options
3 titles, each under 70 characters, honest and specific.
## Thumbnail text
2 options, max 4 words each.
## Script
Target 1,300-1,600 spoken words (about 9-11 minutes). Use these timed parts as sub-headings: \
Hook (0:00), What this video covers, Main points (3-5, each with a simple worked example), \
What you should do now, Closing. Put [B-ROLL: ...] and [ON-SCREEN: ...] cues on their own lines.
## Shorts ideas
2 ideas for 45-second Shorts cut from this script, each with a one-line hook.
## Description
150-word YouTube description, then a "Sources" list with the source URLs given, then the line \
"Educational only. Not financial, tax or legal advice."
## Fact-check list
Every number and claim in the script that the creator must verify before recording, with where to check it."""


def slugify(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")[:60] or "draft"


def read_feed_urls() -> list[str]:
    lines = (ROOT / "feeds.txt").read_text().splitlines()
    return [ln.strip() for ln in lines if ln.strip() and not ln.strip().startswith("#")]


def fetch_relevant_items(limit: int) -> list[dict]:
    seen = set(SEEN_FILE.read_text().splitlines()) if SEEN_FILE.exists() else set()
    items = []
    for url in read_feed_urls():
        feed = feedparser.parse(url)
        if feed.bozo and not feed.entries:
            print(f"  ! skipped feed (could not read): {url}", file=sys.stderr)
            continue
        for e in feed.entries:
            link = e.get("link", "")
            text = f"{e.get('title', '')} {e.get('summary', '')}".lower()
            if link in seen or not any(k in text for k in KEYWORDS):
                continue
            items.append({
                "title": e.get("title", "").strip(),
                "summary": re.sub(r"<[^>]+>", " ", e.get("summary", "")).strip(),
                "link": link,
                "published": e.get("published", ""),
                "source_feed": url,
            })
    return items[:limit]


def draft_script(client: anthropic.Anthropic, request: str) -> str:
    with client.beta.messages.stream(
        model=MODEL,
        max_tokens=32000,
        system=SYSTEM_PROMPT,
        output_config={"effort": "high"},
        betas=["server-side-fallback-2026-07-01"],
        fallbacks="default",
        messages=[{"role": "user", "content": request}],
    ) as stream:
        message = stream.get_final_message()

    if message.stop_reason == "refusal":
        raise RuntimeError("The model declined this request; try rephrasing the topic.")
    text = "".join(b.text for b in message.content if b.type == "text")
    if message.stop_reason == "max_tokens":
        text += "\n\n> WARNING: output was cut off at the token limit; regenerate before using."
    return text


def save(name: str, header: str, body: str) -> Path:
    OUTPUT_DIR.mkdir(exist_ok=True)
    path = OUTPUT_DIR / f"{dt.date.today():%Y-%m-%d}-{slugify(name)}.md"
    path.write_text(f"{header}\n\n{body}\n")
    return path


def run_news(client: anthropic.Anthropic, limit: int) -> None:
    items = fetch_relevant_items(limit)
    if not items:
        print("No new relevant items found. Check feeds.txt, or use: python pipeline.py topic \"...\"")
        return
    for item in items:
        print(f"- Drafting: {item['title']}")
        request = (
            "Write a news-update video script based on this official announcement.\n\n"
            f"Title: {item['title']}\nPublished: {item['published']}\n"
            f"Source URL: {item['link']}\n\nSource text:\n{item['summary']}\n\n"
            "The source text may be only a short summary. Where details are missing, "
            "use [VERIFY: ...] placeholders rather than guessing."
        )
        body = draft_script(client, request)
        header = f"<!-- DRAFT | source: {item['link']} | generated {dt.datetime.now():%Y-%m-%d %H:%M} -->"
        print(f"  saved {save(item['title'], header, body)}")
        with SEEN_FILE.open("a") as f:
            f.write(item["link"] + "\n")


def run_topic(client: anthropic.Anthropic, topic: str) -> None:
    print(f"- Drafting explainer: {topic}")
    request = (
        f"Write an evergreen explainer video script on this topic: {topic}\n\n"
        "No source article is attached. Rely only on long-standing program rules, and put "
        "[VERIFY: ...] on every current-year figure (limits, premiums, ages, percentages). "
        "In the Sources section, list the official .gov pages the creator should cite."
    )
    body = draft_script(client, request)
    header = f"<!-- DRAFT | topic explainer | generated {dt.datetime.now():%Y-%m-%d %H:%M} -->"
    print(f"  saved {save(topic, header, body)}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="mode", required=True)
    news = sub.add_parser("news", help="draft scripts from new items in feeds.txt")
    news.add_argument("--limit", type=int, default=3, help="max items to draft (default 3)")
    topic = sub.add_parser("topic", help="draft an evergreen explainer")
    topic.add_argument("text", help='e.g. "How Medicare IRMAA works"')
    args = parser.parse_args()

    client = anthropic.Anthropic()
    try:
        if args.mode == "news":
            run_news(client, args.limit)
        else:
            run_topic(client, args.text)
    except anthropic.AuthenticationError:
        sys.exit("No valid API key. Set ANTHROPIC_API_KEY (get one at console.anthropic.com).")
    except anthropic.RateLimitError:
        sys.exit("Rate limited. Wait a minute and run again.")
    except anthropic.APIConnectionError:
        sys.exit("Could not reach the Anthropic API. Check your internet connection.")


if __name__ == "__main__":
    main()
