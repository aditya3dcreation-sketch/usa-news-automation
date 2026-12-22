"""Fetch US headlines from RSS feeds and hand them out one at a time."""

import asyncio
import calendar
import html
import json
import logging
import re
import time
from dataclasses import dataclass
from pathlib import Path

import aiohttp
import feedparser

log = logging.getLogger(__name__)

_TAG = re.compile(r"<[^>]+>")
_SPACE = re.compile(r"\s+")
SEEN_RETENTION_SECONDS = 7 * 24 * 3600


@dataclass(frozen=True)
class Story:
    title: str
    summary: str
    source: str
    link: str
    published: float

    @property
    def key(self) -> str:
        """Same headline from two feeds (or a changed URL) counts as one story."""
        return re.sub(r"[^a-z0-9]+", " ", self.title.lower()).strip()


def clean(text: str, limit: int) -> str:
    text = _SPACE.sub(" ", html.unescape(_TAG.sub(" ", text or ""))).strip()
    if len(text) <= limit:
        return text
    return text[:limit].rsplit(" ", 1)[0] + "..."


def parse_feed(body: bytes, source: str) -> list[Story]:
    stories = []
    for entry in feedparser.parse(body).entries:
        title = clean(entry.get("title", ""), 300)
        when = entry.get("published_parsed") or entry.get("updated_parsed")
        # Without a date we can't tell news from archive material, so skip it.
        if not title or not when:
            continue
        stories.append(
            Story(
                title=title,
                summary=clean(entry.get("summary", ""), 1200),
                source=source,
                link=entry.get("link", ""),
                published=calendar.timegm(when),
            )
        )
    return stories


class NewsDesk:
    def __init__(self, config: dict, state_file: Path):
        self.feeds = config["feeds"]
        self.refresh_seconds = config["refresh_seconds"]
        self.max_age = config["max_age_hours"] * 3600
        self.skip = [w.lower() for w in config.get("skip_keywords") or []]
        self.state_file = state_file
        self.seen: dict[str, float] = self._load()
        self.stories: list[Story] = []

    def _load(self) -> dict[str, float]:
        try:
            return json.loads(self.state_file.read_text())
        except FileNotFoundError:
            return {}
        except ValueError:
            log.warning("%s is unreadable; starting fresh", self.state_file)
            return {}

    def mark_covered(self, story: Story) -> None:
        now = time.time()
        self.seen[story.key] = now
        self.seen = {
            k: t for k, t in self.seen.items() if now - t < SEEN_RETENTION_SECONDS
        }
        self.state_file.parent.mkdir(parents=True, exist_ok=True)
        tmp = self.state_file.with_suffix(".tmp")
        tmp.write_text(json.dumps(self.seen))
        tmp.replace(self.state_file)

    def next_story(self) -> Story | None:
        """Newest story not yet covered."""
        now = time.time()
        fresh = [
            s
            for s in self.stories
            if s.key not in self.seen
            and now - s.published <= self.max_age
            and not any(w in f"{s.title} {s.summary}".lower() for w in self.skip)
        ]
        return max(fresh, key=lambda s: s.published, default=None)

    async def _fetch(self, session: aiohttp.ClientSession, feed: dict) -> list[Story]:
        try:
            async with session.get(feed["url"]) as response:
                response.raise_for_status()
                stories = parse_feed(await response.read(), feed["name"])
        except (aiohttp.ClientError, asyncio.TimeoutError) as e:
            log.warning("Could not fetch %s: %s", feed["name"], e or type(e).__name__)
            return []
        if not stories:
            log.warning("%s returned no dated stories", feed["name"])
        return stories

    async def refresh(self, session: aiohttp.ClientSession) -> None:
        results = await asyncio.gather(*(self._fetch(session, f) for f in self.feeds))
        stories = [s for batch in results for s in batch]
        if stories:  # on a total outage, keep what we already have
            self.stories = stories
        log.info("News desk has %d stories", len(self.stories))

    async def run(self, session: aiohttp.ClientSession) -> None:
        while True:
            await self.refresh(session)
            await asyncio.sleep(self.refresh_seconds)
