"""Read viewer messages from YouTube and Twitch, and filter them."""

import asyncio
import logging
import random
import re
import time
from collections import deque
from dataclasses import dataclass, field

import aiohttp

log = logging.getLogger(__name__)

YOUTUBE_API = "https://www.googleapis.com/youtube/v3"
TWITCH_IRC = "wss://irc-ws.chat.twitch.tv:443"
_LINK = re.compile(r"https?://|www\.|\b[\w-]+\.(?:com|net|org|ru|gg|tv|io|ly)\b", re.I)
_CONTROL = re.compile(r"[\x00-\x1f\x7f]+")
_PRIVMSG = re.compile(r"^:([^!\s]+)!\S+ PRIVMSG #\S+ :(.*)$")


@dataclass
class ChatMessage:
    author: str
    text: str
    received: float = field(default_factory=time.monotonic)


class ChatInbox:
    """Bounded queue that keeps the newest acceptable messages."""

    def __init__(self, config: dict):
        self.cooldown = config["user_cooldown_seconds"]
        self.max_age = config["max_message_age_seconds"]
        words = [w for w in config.get("blocked_words") or [] if w]
        self.blocked = (
            re.compile(r"\b(?:%s)\b" % "|".join(map(re.escape, words)), re.I)
            if words
            else None
        )
        self.messages: deque[ChatMessage] = deque(maxlen=20)
        self.last_accepted: dict[str, float] = {}

    def offer(self, author: str, text: str) -> bool:
        now = time.monotonic()
        author = _CONTROL.sub(" ", author).strip()[:40] or "a viewer"
        text = _CONTROL.sub(" ", text).strip()
        if not 3 <= len(text) <= 300 or text.startswith("!") or _LINK.search(text):
            return False
        if self.blocked and self.blocked.search(f"{author} {text}"):
            return False
        self.last_accepted = {
            a: t for a, t in self.last_accepted.items() if now - t < self.cooldown
        }
        if author in self.last_accepted:
            return False
        self.last_accepted[author] = now
        self.messages.append(ChatMessage(author, text, now))
        return True

    def take(self) -> ChatMessage | None:
        while self.messages:
            message = self.messages.popleft()
            if time.monotonic() - message.received <= self.max_age:
                return message
        return None


async def _youtube_get(session, path: str, api_key: str, **params) -> dict:
    # Key goes in a header, not the URL, so it can't end up in error logs.
    async with session.get(
        f"{YOUTUBE_API}/{path}", params=params, headers={"X-Goog-Api-Key": api_key}
    ) as response:
        if response.status != 200:
            try:
                reason = (await response.json())["error"]["message"]
            except (aiohttp.ClientError, ValueError, KeyError, TypeError):
                reason = response.reason
            raise RuntimeError(f"YouTube API {response.status}: {reason}")
        return await response.json()


async def _youtube_session(session, inbox, video_id, api_key, poll_seconds) -> None:
    data = await _youtube_get(
        session, "videos", api_key, part="liveStreamingDetails", id=video_id
    )
    items = data.get("items") or [{}]
    chat_id = items[0].get("liveStreamingDetails", {}).get("activeLiveChatId")
    if not chat_id:
        raise RuntimeError(f"video {video_id} has no active live chat (is it live?)")
    log.info("Reading YouTube chat for %s", video_id)
    page = None
    while True:
        params = {"pageToken": page} if page else {}
        data = await _youtube_get(
            session,
            "liveChat/messages",
            api_key,
            liveChatId=chat_id,
            part="snippet,authorDetails",
            **params,
        )
        # The first page is chat history from before we joined; ignore it.
        if page:
            for item in data.get("items", []):
                if item["snippet"].get("type") == "textMessageEvent":
                    inbox.offer(
                        item["authorDetails"]["displayName"],
                        item["snippet"].get("displayMessage", ""),
                    )
        page = data.get("nextPageToken") or page
        if data.get("offlineAt"):
            raise RuntimeError("the YouTube stream has ended")
        await asyncio.sleep(max(poll_seconds, data.get("pollingIntervalMillis", 0) / 1000))


async def _twitch_session(session, inbox, channel: str) -> None:
    async with session.ws_connect(TWITCH_IRC, heartbeat=60) as ws:
        # "justinfan" + digits is Twitch's anonymous read-only login.
        await ws.send_str(f"NICK justinfan{random.randint(10000, 99999)}")
        await ws.send_str(f"JOIN #{channel.lower().lstrip('#')}")
        log.info("Reading Twitch chat for %s", channel)
        async for frame in ws:
            if frame.type != aiohttp.WSMsgType.TEXT:
                continue
            for line in frame.data.split("\r\n"):
                if line.startswith("PING"):
                    await ws.send_str("PONG" + line[4:])
                elif match := _PRIVMSG.match(line):
                    inbox.offer(*match.groups())
    raise RuntimeError("connection closed")


async def _forever(name: str, connect) -> None:
    """Chat is optional: a failure is logged and retried, never fatal."""
    while True:
        try:
            await connect()
        except (aiohttp.ClientError, asyncio.TimeoutError, RuntimeError, KeyError) as e:
            log.warning("%s chat: %s. Retrying in 60s", name, e or type(e).__name__)
        await asyncio.sleep(60)


def chat_readers(session, inbox: ChatInbox, config: dict, youtube_key: str | None):
    """Coroutines for every configured platform."""
    readers = []
    if video := config.get("youtube_video_id"):
        if not youtube_key:
            raise SystemExit("youtube_video_id is set but YOUTUBE_API_KEY is not.")
        poll = config["youtube_poll_seconds"]
        readers.append(
            _forever(
                "YouTube",
                lambda: _youtube_session(session, inbox, video, youtube_key, poll),
            )
        )
    if channel := config.get("twitch_channel"):
        readers.append(
            _forever("Twitch", lambda: _twitch_session(session, inbox, channel))
        )
    return readers
