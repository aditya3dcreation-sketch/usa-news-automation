"""Small HTTP helper: one User-Agent, retries, polite delay per host."""
from __future__ import annotations

import json
import os
import time
import urllib.error
import urllib.request
from urllib.parse import urlparse

# SEC asks automated clients to identify themselves with a contact address:
# https://www.sec.gov/os/accessing-edgar-data . Set SCOUT_USER_AGENT to
# "YourProject your-email@example.com" before running against SEC.
DEFAULT_UA = "usa-news-automation-topic-scout/0.1"

# SEC allows 10 requests/second; stay well under it and be gentle everywhere.
MIN_INTERVAL = {"sec.gov": 0.2, "default": 0.5}

_last_call: dict[str, float] = {}


class FetchError(RuntimeError):
    pass


def user_agent() -> str:
    return os.environ.get("SCOUT_USER_AGENT", DEFAULT_UA)


def _throttle(host: str) -> None:
    key = "sec.gov" if host.endswith("sec.gov") else host
    gap = MIN_INTERVAL.get("sec.gov" if key == "sec.gov" else "default")
    wait = _last_call.get(key, 0) + gap - time.monotonic()
    if wait > 0:
        time.sleep(wait)
    _last_call[key] = time.monotonic()


def get(url: str, *, timeout: float = 20, retries: int = 3) -> bytes:
    host = urlparse(url).netloc
    last_err: Exception | None = None
    for attempt in range(retries):
        _throttle(host)
        req = urllib.request.Request(url, headers={"User-Agent": user_agent(), "Accept-Encoding": "identity"})
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                return resp.read()
        except urllib.error.HTTPError as e:
            last_err = e
            # 4xx other than 429 will not get better by retrying.
            if 400 <= e.code < 500 and e.code != 429:
                break
        except (urllib.error.URLError, TimeoutError) as e:
            last_err = e
        time.sleep(1.5 * (attempt + 1))
    raise FetchError(f"{url}: {last_err}")


def get_json(url: str, **kw) -> dict:
    return json.loads(get(url, **kw))
