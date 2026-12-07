#!/usr/bin/env python3
"""Faceless Channel Hunter: YouTube Data API v3 research helper.

Handles the mechanical, verifiable parts of the faceless-channel-hunter skill:

  * discovery of candidate channels with search.list (recent-video and new-channel searches)
  * hard gates: channel age <= 15 days, earliest public upload >= 72 hours old
  * full upload-history pagination via the uploads playlist + videos.list
  * per-video and per-channel metrics (views/day, median, outlier ratio, engagement ...)
  * dated subscriber snapshots, so subscriber momentum can be *verified* across runs
  * the quantitative part of the scoring framework (percentile-based, Shorts vs long-form separated)

Things that need human/LLM judgment are NOT automated and are left marked as pending:
faceless verification, creative breakdown, topic demand, monetization potential, production
feasibility, RPM estimates. See ../SKILL.md.

Standard library only. API key is read from the YOUTUBE_API_KEY environment variable
(or a local, untracked .env file). The key is never printed or written to output files.
"""
from __future__ import annotations

import argparse
import csv
import json
import math
import os
import re
import statistics
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Callable, Iterable

API_BASE = "https://www.googleapis.com/youtube/v3/"
QUOTA_COST = {"search": 100, "channels": 1, "playlistItems": 1, "videos": 1}
MAX_CHANNEL_AGE = timedelta(days=15)
MIN_FIRST_VIDEO_AGE = timedelta(hours=72)
SHORT_MAX_SECONDS = 180  # YouTube Shorts may be up to 3 minutes; this is a heuristic, labelled as such.
DEFAULT_OUT_DIR = "fch-data"

# Auto Discovery matrix. High-advertiser-demand topics and languages first; this is a
# prioritisation order, not a restriction.
DEFAULT_QUERIES = [
    # English: education / explainers / finance / tech
    "personal finance explained", "investing for beginners", "AI tools tutorial",
    "how the economy works", "history documentary", "true crime story", "unsolved mysteries",
    "space facts", "science explained animation", "psychology facts", "stoicism",
    "biography documentary", "geography explained", "business case study", "startup story",
    "productivity tips", "excel tutorial", "coding tutorial", "software tutorial screen recording",
    "real estate explained", "crypto explained", "health facts", "nutrition science",
    "animal facts", "ocean documentary", "ancient civilizations", "war history animation",
    "conspiracy theories explained", "luxury lifestyle", "car facts", "aviation stories",
    "bedtime stories animation", "kids animation story", "motivational story",
    "reddit stories", "scary stories", "minecraft gameplay no commentary",
    "gameplay walkthrough no commentary", "ai generated video", "lofi podcast",
    "audiobook summary", "book summary animated",
    # Other languages (examples; extend per Targeted Discovery)
    "finanzen einfach erklärt", "geschichte dokumentation", "dinero explicado",
    "historia documental", "finances personnelles expliquées", "histoire documentaire",
    "financiën uitgelegd", "finanças explicado", "storia documentario", "お金 解説",
    "역사 다큐", "पैसे कैसे कमाए", "इतिहास की कहानी",
]

CSV_COLUMNS = [
    "rank", "channel_title", "channel_url", "country_signal", "language", "niche", "format",
    "channel_age_days", "first_video_age_days", "subscribers", "videos_public", "total_views",
    "top_video_views", "top_video_views_per_day", "breakout_provisional", "faceless_confidence",
    "auto_score", "auto_score_max", "gate_status", "evidence_link",
]


# --------------------------------------------------------------------------- time helpers

def parse_ts(value: str | None) -> datetime | None:
    if not value:
        return None
    v = value.strip().replace("Z", "+00:00")
    # Python <3.11 chokes on >6 fractional digits; trim them.
    v = re.sub(r"\.(\d{6})\d+", r".\1", v)
    dt = datetime.fromisoformat(v)
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


def iso(dt: datetime | None) -> str | None:
    return dt.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ") if dt else None


def days(td: timedelta) -> float:
    return td.total_seconds() / 86400.0


_DUR = re.compile(r"^P(?:(\d+)W)?(?:(\d+)D)?(?:T(?:(\d+)H)?(?:(\d+)M)?(?:(\d+(?:\.\d+)?)S)?)?$")


def parse_duration(value: str | None) -> int | None:
    """ISO-8601 duration (e.g. PT1H2M3S) -> seconds."""
    if not value:
        return None
    m = _DUR.match(value)
    if not m:
        return None
    w, d, h, mi, s = m.groups()
    return int((int(w or 0) * 7 + int(d or 0)) * 86400 + int(h or 0) * 3600 + int(mi or 0) * 60 + float(s or 0))


def _int(v) -> int | None:
    try:
        return int(v)
    except (TypeError, ValueError):
        return None


# --------------------------------------------------------------------------- API client

class QuotaBudgetExhausted(Exception):
    """Local quota budget reached (not necessarily the Google daily quota)."""


class ApiError(Exception):
    def __init__(self, status: int, reason: str, message: str):
        super().__init__(f"HTTP {status} {reason}: {message}")
        self.status, self.reason = status, reason


Transport = Callable[[str, dict], tuple[int, dict]]


def urllib_transport(api_key: str | None) -> Transport:
    def _call(resource: str, params: dict) -> tuple[int, dict]:
        q = dict(params)
        if api_key:
            q["key"] = api_key
        url = API_BASE + resource + "?" + urllib.parse.urlencode(q, doseq=True)
        req = urllib.request.Request(url, headers={"Accept": "application/json", "User-Agent": "fch-research/1.0"})
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                return r.status, json.loads(r.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            try:
                body = json.loads(e.read().decode("utf-8"))
            except Exception:
                body = {"error": {"message": str(e)}}
            return e.code, body
    return _call


@dataclass
class YouTubeClient:
    transport: Transport
    quota_budget: int = 10_000
    units_used: int = 0
    calls: list = field(default_factory=list)
    max_retries: int = 3
    sleep: Callable[[float], None] = time.sleep

    def remaining(self) -> int:
        return self.quota_budget - self.units_used

    def get(self, resource: str, **params) -> dict:
        cost = QUOTA_COST.get(resource, 1)
        if self.units_used + cost > self.quota_budget:
            raise QuotaBudgetExhausted(f"{resource} needs {cost} units; {self.remaining()} left of budget {self.quota_budget}")
        params = {k: v for k, v in params.items() if v is not None}
        for attempt in range(self.max_retries + 1):
            status, body = self.transport(resource, params)
            if status < 500:
                break
            self.sleep(2 ** attempt)
        self.units_used += cost
        self.calls.append({"resource": resource, "params": params, "status": status, "units": cost})
        if status != 200:
            err = (body or {}).get("error", {})
            reason = ((err.get("errors") or [{}])[0]).get("reason", "") or err.get("status", "")
            raise ApiError(status, reason, err.get("message", ""))
        return body


def batched(items: list, n: int = 50) -> Iterable[list]:
    for i in range(0, len(items), n):
        yield items[i:i + n]


# --------------------------------------------------------------------------- discovery

@dataclass
class DiscoveryOptions:
    queries: list[str]
    as_of: datetime
    region: str | None = None
    language: str | None = None
    pages: int = 1
    order: str = "date"
    channel_search: bool = True
    search_unit_budget: int | None = None  # max units discovery may spend


def discover(client: YouTubeClient, opts: DiscoveryOptions, exclude: set[str] | None = None) -> tuple[dict, dict]:
    """Return ({channel_id: lead}, coverage). Leads are clues, not proof of eligibility."""
    exclude = exclude or set()
    published_after = iso(opts.as_of - MAX_CHANNEL_AGE)
    leads: dict[str, dict] = {}
    coverage = {"queries_run": [], "search_calls": 0, "results_seen": 0, "stopped_early": None}
    start_units = client.units_used

    def add(cid, title, src):
        if not cid or cid in exclude:
            return
        lead = leads.setdefault(cid, {"channel_id": cid, "channel_title": title, "discovered_via": []})
        lead["discovered_via"].append(src)

    search_types = ["video"] + (["channel"] if opts.channel_search else [])
    try:
        for q in opts.queries:
            for stype in search_types:
                token = None
                for page in range(opts.pages):
                    if opts.search_unit_budget is not None and client.units_used - start_units + QUOTA_COST["search"] > opts.search_unit_budget:
                        raise QuotaBudgetExhausted("discovery share of the quota budget used")
                    body = client.get(
                        "search", part="snippet", q=q, type=stype, maxResults=50, order=opts.order,
                        publishedAfter=published_after, regionCode=opts.region,
                        relevanceLanguage=opts.language, pageToken=token,
                    )
                    coverage["search_calls"] += 1
                    items = body.get("items", [])
                    coverage["results_seen"] += len(items)
                    for it in items:
                        sn = it.get("snippet", {})
                        idd = it.get("id", {})
                        cid = sn.get("channelId") or idd.get("channelId")
                        add(cid, sn.get("channelTitle") or sn.get("title"), {
                            "query": q, "search_type": stype, "page": page + 1,
                            "video_id": idd.get("videoId"), "published_at": sn.get("publishedAt"),
                        })
                    coverage["queries_run"].append({"query": q, "type": stype, "page": page + 1, "results": len(items)})
                    token = body.get("nextPageToken")
                    if not token:
                        break
    except QuotaBudgetExhausted as e:
        coverage["stopped_early"] = str(e)
    coverage["unique_channels"] = len(leads)
    return leads, coverage


# --------------------------------------------------------------------------- channel input resolution

_UC = re.compile(r"(UC[0-9A-Za-z_-]{22})")


def resolve_channel_refs(client: YouTubeClient, refs: Iterable[str]) -> tuple[list[str], list[dict]]:
    """Accept channel IDs, /channel/ URLs, @handles or /@handle URLs. Returns (ids, unresolved)."""
    ids, unresolved = [], []
    for ref in refs:
        ref = ref.strip()
        if not ref or ref.startswith("#"):
            continue
        m = _UC.search(ref)
        if m:
            ids.append(m.group(1))
            continue
        h = re.search(r"@([\w.\-]+)", ref)
        if h:
            try:
                body = client.get("channels", part="id", forHandle="@" + h.group(1))
            except ApiError as e:
                unresolved.append({"ref": ref, "reason": str(e)})
                continue
            items = body.get("items", [])
            if items:
                ids.append(items[0]["id"])
            else:
                unresolved.append({"ref": ref, "reason": "handle not found"})
            continue
        unresolved.append({"ref": ref, "reason": "not a channel id, channel URL or @handle"})
    return list(dict.fromkeys(ids)), unresolved


# --------------------------------------------------------------------------- fetching

def fetch_channels(client: YouTubeClient, ids: list[str]) -> dict[str, dict]:
    out = {}
    for chunk in batched(ids):
        body = client.get("channels", part="snippet,statistics,contentDetails,topicDetails", id=",".join(chunk), maxResults=50)
        for it in body.get("items", []):
            out[it["id"]] = it
    return out


def fetch_upload_ids(client: YouTubeClient, playlist_id: str, max_videos: int) -> tuple[list[str], bool, str | None]:
    """Paginate the uploads playlist. Returns (video_ids, complete, note)."""
    ids, token = [], None
    while True:
        try:
            body = client.get("playlistItems", part="contentDetails", playlistId=playlist_id, maxResults=50, pageToken=token)
        except ApiError as e:
            if e.status == 404:
                return ids, len(ids) == 0, "uploads playlist not found (no public uploads?)"
            raise
        for it in body.get("items", []):
            vid = it.get("contentDetails", {}).get("videoId")
            if vid:
                ids.append(vid)
        token = body.get("nextPageToken")
        if not token:
            return ids, True, None
        if len(ids) >= max_videos:
            return ids, False, f"stopped after {len(ids)} uploads (--max-videos-per-channel)"


def fetch_videos(client: YouTubeClient, ids: list[str]) -> list[dict]:
    out = []
    for chunk in batched(ids):
        body = client.get("videos", part="snippet,statistics,contentDetails,liveStreamingDetails", id=",".join(chunk), maxResults=50)
        out.extend(body.get("items", []))
    return out


# --------------------------------------------------------------------------- metrics

def video_record(v: dict, as_of: datetime) -> dict:
    sn, st, cd = v.get("snippet", {}), v.get("statistics", {}), v.get("contentDetails", {})
    pub = parse_ts(sn.get("publishedAt"))
    age = as_of - pub if pub else None
    dur = parse_duration(cd.get("duration"))
    views, likes, comments = _int(st.get("viewCount")), _int(st.get("likeCount")), _int(st.get("commentCount"))
    live = sn.get("liveBroadcastContent", "none")
    if "liveStreamingDetails" in v:
        fmt = "live" if live == "live" else ("upcoming_live" if live == "upcoming" else "live_replay")
    elif dur is not None and dur <= SHORT_MAX_SECONDS:
        fmt = "short_likely"
    elif dur is not None:
        fmt = "long_form"
    else:
        fmt = "unknown"
    rec = {
        "video_id": v.get("id"),
        "title": sn.get("title"),
        "url": f"https://www.youtube.com/watch?v={v.get('id')}",
        "published_at": iso(pub),
        "age_hours": round(age.total_seconds() / 3600, 1) if age else None,
        "duration_seconds": dur,
        "format": fmt,
        "format_basis": "duration <= 180s heuristic" if fmt in ("short_likely", "long_form") else "API liveStreamingDetails/liveBroadcastContent",
        "views": views,
        "likes": likes,
        "comments": comments,
        "thumbnail": ((sn.get("thumbnails") or {}).get("high") or (sn.get("thumbnails") or {}).get("default") or {}).get("url"),
        "default_audio_language": sn.get("defaultAudioLanguage") or sn.get("defaultLanguage"),
        "tags": (sn.get("tags") or [])[:15],
        "views_per_day": None,
        "views_per_hour": None,
        "engagement_rate": None,
    }
    if views is not None and age is not None and age.total_seconds() > 0:
        if age >= timedelta(hours=24):
            rec["views_per_day"] = round(views / days(age), 1)
        else:
            rec["views_per_hour"] = round(views / (age.total_seconds() / 3600), 1)
    if views and likes is not None:
        rec["engagement_rate"] = round((likes + (comments or 0)) / views, 4)
    return rec


def classify_breakout(videos: list[dict]) -> dict:
    """Provisional, rule-based breakout label. Final call is a judgment in the report."""
    scored = [v for v in videos if v["views"] is not None and v["format"] != "upcoming_live"]
    if not scored:
        return {"label": "insufficient_evidence", "rule": "no videos with public view counts"}
    ranked = sorted(scored, key=lambda v: v["views"], reverse=True)
    top = ranked[0]
    if len(ranked) == 1:
        return {"label": "single_hit_candidate", "rule": "only one public upload; judge its strength against niche peers"}
    rest = [v["views"] for v in ranked[1:]]
    base = statistics.median(rest)
    ratio = top["views"] / base if base > 0 else (math.inf if top["views"] > 0 else 0.0)
    strong = [v for v in ranked if top["views"] > 0 and v["views"] >= 0.25 * top["views"]]
    if len(strong) >= 3 or (len(strong) >= 2 and len(ranked) <= 3):
        label = "repeatable_candidate"
    elif ratio >= 3:
        label = "single_hit_candidate"
    else:
        label = "emerging_candidate"
    return {
        "label": label,
        "top_to_median_of_rest": None if math.isinf(ratio) else round(ratio, 2),
        "rest_median_zero": math.isinf(ratio),
        "uploads_within_25pct_of_top": len(strong),
        "rule": "repeatable: >=3 uploads (or 2 of <=3) with >=25% of top views; single-hit: top >= 3x median of the rest; else emerging",
    }


def analyse_channel(ch: dict, videos: list[dict], uploads_complete: bool, uploads_note: str | None,
                    as_of: datetime, history: list[dict]) -> dict:
    sn, st = ch.get("snippet", {}), ch.get("statistics", {})
    created = parse_ts(sn.get("publishedAt"))
    channel_age = as_of - created if created else None
    hidden = bool(st.get("hiddenSubscriberCount"))
    subs = None if hidden else _int(st.get("subscriberCount"))

    recs = [video_record(v, as_of) for v in videos]
    public = [r for r in recs if r["format"] != "upcoming_live" and r["published_at"]]
    public.sort(key=lambda r: r["published_at"])
    earliest = public[0] if public else None
    first_age = as_of - parse_ts(earliest["published_at"]) if earliest else None

    # ---- hard gates
    reasons, anomalies = [], []
    if channel_age is None:
        reasons.append("channel_creation_timestamp_unavailable")
    elif channel_age > MAX_CHANNEL_AGE:
        reasons.append(f"channel_older_than_15_days ({days(channel_age):.2f} d)")
    elif channel_age < timedelta(0):
        anomalies.append("channel creation timestamp is after research_as_of")
    if not public:
        reasons.append("no_public_uploads_found")
    elif first_age < MIN_FIRST_VIDEO_AGE:
        reasons.append(f"earliest_public_video_younger_than_72h ({first_age.total_seconds() / 3600:.1f} h)")
    if created and earliest and parse_ts(earliest["published_at"]) < created:
        anomalies.append("earliest video predates channel creation (migration/re-upload/metadata anomaly); inspect manually")
    if reasons:
        gate_status = "rejected"
    elif not uploads_complete:
        gate_status = "first_upload_age_unverified"
    elif anomalies:
        gate_status = "needs_manual_review"
    else:
        gate_status = "passed"

    # ---- performance
    with_views = [r for r in public if r["views"] is not None]
    views = [r["views"] for r in with_views]
    total_inspected = sum(views) if views else 0
    top = max(with_views, key=lambda r: r["views"]) if with_views else None
    top_vpd = None
    if top:
        top_vpd = top["views_per_day"] if top["views_per_day"] is not None else (
            round(top["views_per_hour"] * 24, 1) if top["views_per_hour"] is not None else None)
    eng = [r["engagement_rate"] for r in with_views if r["engagement_rate"] is not None]

    perf = {
        "videos_inspected": len(public),
        "uploads_history_complete": uploads_complete,
        "uploads_note": uploads_note,
        "median_views": statistics.median(views) if views else None,
        "mean_views": round(statistics.mean(views), 1) if views else None,
        "total_views_inspected": total_inspected,
        "top_video": top,
        "top_video_views_per_day": top_vpd,
        "top_video_concentration": round(top["views"] / total_inspected, 3) if top and total_inspected else None,
        "median_engagement_rate": round(statistics.median(eng), 4) if eng else None,
        "views_to_subscribers_top_video": round(top["views"] / subs, 2) if top and subs else None,
        "views_to_subscribers_channel": round(_int(st.get("viewCount")) / subs, 2) if subs and _int(st.get("viewCount")) is not None else None,
        "dominant_format": _dominant_format(public),
        "breakout": classify_breakout(public),
        "last_10_uploads": list(reversed(public))[:10],
    }

    observed = {"observed_at": iso(as_of), "subscriber_count": subs, "hidden": hidden,
                "view_count": _int(st.get("viewCount")), "video_count": _int(st.get("videoCount"))}
    momentum = subscriber_momentum(history + [observed])

    return {
        "channel_id": ch["id"],
        "channel_title": sn.get("title"),
        "channel_url": f"https://www.youtube.com/channel/{ch['id']}",
        "custom_url": ("https://www.youtube.com/" + sn["customUrl"]) if sn.get("customUrl") else None,
        "description": (sn.get("description") or "")[:500],
        "country_signal": sn.get("country") or "Unknown",
        "country_signal_note": "snippet.country is the channel's self-declared setting, not audience geography",
        "language_signal": sn.get("defaultLanguage") or _majority([r["default_audio_language"] for r in public]) or "Unknown",
        "topic_categories": (ch.get("topicDetails") or {}).get("topicCategories", []),
        "thumbnail": ((sn.get("thumbnails") or {}).get("high") or {}).get("url"),
        "created_at": iso(created),
        "created_at_source": "YouTube Data API channels.list snippet.publishedAt",
        "channel_age_days": round(days(channel_age), 2) if channel_age is not None else None,
        "earliest_public_video": {k: earliest[k] for k in ("video_id", "title", "url", "published_at")} if earliest else None,
        "first_video_age_days": round(days(first_age), 2) if first_age is not None else None,
        "subscribers": subs,
        "subscribers_hidden": hidden,
        "subscriber_note": "API subscriber counts are rounded to 3 significant figures above 1,000" if subs and subs >= 1000 else None,
        "total_views": _int(st.get("viewCount")),
        "videos_public": _int(st.get("videoCount")),
        "metrics_collected_at": iso(as_of),
        "gate_status": gate_status,
        "gate_reasons": reasons,
        "anomalies": anomalies,
        "performance": perf,
        "subscriber_momentum": momentum,
        "videos": public,
        "inspection_sample": _inspection_sample(public, top),
        # Judgment fields, to be filled after manual inspection (see SKILL.md Phase 3 & 6).
        "faceless_confidence": "pending_inspection",
        "faceless_observations": None,
        "niche": None,
        "format_category": None,
    }


def _dominant_format(recs: list[dict]) -> str | None:
    return _majority([r["format"] for r in recs if r["format"] != "upcoming_live"])


def _majority(values: list) -> str | None:
    vals = [v for v in values if v]
    if not vals:
        return None
    return max(set(vals), key=vals.count)


def _inspection_sample(recs: list[dict], top: dict | None) -> list[dict]:
    """Top, latest and one earlier upload, for direct faceless inspection."""
    picks = []
    if top:
        picks.append(("top_performer", top))
    if recs:
        picks.append(("latest", recs[-1]))
        picks.append(("earliest", recs[0]))
        if len(recs) > 3:
            picks.append(("middle", recs[len(recs) // 2]))
    seen, out = set(), []
    for why, r in picks:
        if r["video_id"] in seen:
            continue
        seen.add(r["video_id"])
        out.append({"why": why, "title": r["title"], "url": r["url"], "thumbnail": r["thumbnail"]})
    return out


# --------------------------------------------------------------------------- subscriber snapshots

def subscriber_momentum(observations: list[dict]) -> dict:
    obs = [o for o in observations if o.get("subscriber_count") is not None and not o.get("hidden")]
    obs.sort(key=lambda o: o["observed_at"])
    if any(o.get("hidden") for o in observations[-1:]):
        return {"status": "hidden", "observations": len(observations)}
    if len(obs) < 2:
        return {"status": "not_directly_measurable", "observations": len(obs),
                "note": "needs >= 2 dated observations; run `fch.py snapshot` again later"}
    first, last = obs[0], obs[-1]
    span = parse_ts(last["observed_at"]) - parse_ts(first["observed_at"])
    if span < timedelta(hours=1):
        return {"status": "not_directly_measurable", "observations": len(obs), "note": "observations less than 1h apart"}
    delta = last["subscriber_count"] - first["subscriber_count"]
    return {
        "status": "verified_self_collected",
        "observations": len(obs),
        "first": {"at": first["observed_at"], "subscribers": first["subscriber_count"]},
        "last": {"at": last["observed_at"], "subscribers": last["subscriber_count"]},
        "delta": delta,
        "per_day": round(delta / days(span), 1),
        "note": "rounded public counts; deltas below the rounding step are not meaningful",
    }


class SnapshotStore:
    def __init__(self, path: Path):
        self.path = path

    def load(self) -> dict[str, list[dict]]:
        out: dict[str, list[dict]] = {}
        if self.path.exists():
            for line in self.path.read_text(encoding="utf-8").splitlines():
                if line.strip():
                    o = json.loads(line)
                    out.setdefault(o["channel_id"], []).append(o)
        return out

    def append(self, rows: list[dict]) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self.path.open("a", encoding="utf-8") as f:
            for r in rows:
                f.write(json.dumps(r, ensure_ascii=False) + "\n")


def snapshot_row(ch: dict, as_of: datetime) -> dict:
    st = ch.get("statistics", {})
    hidden = bool(st.get("hiddenSubscriberCount"))
    return {"channel_id": ch["id"], "observed_at": iso(as_of), "subscriber_count": None if hidden else _int(st.get("subscriberCount")),
            "hidden": hidden, "view_count": _int(st.get("viewCount")), "video_count": _int(st.get("videoCount")),
            "source": "YouTube Data API channels.list statistics"}


# --------------------------------------------------------------------------- scoring

def _percentiles(values: dict[str, float]) -> dict[str, float]:
    """Rank-based percentile in [0,1] (ties averaged). A single value gets 0.5."""
    items = sorted(values.items(), key=lambda kv: kv[1])
    n = len(items)
    if n == 0:
        return {}
    if n == 1:
        return {items[0][0]: 0.5}
    out, i = {}, 0
    while i < n:
        j = i
        while j + 1 < n and items[j + 1][1] == items[i][1]:
            j += 1
        p = ((i + j) / 2) / (n - 1)
        for k in range(i, j + 1):
            out[items[k][0]] = p
        i = j + 1
    return out


def score_channels(channels: list[dict]) -> None:
    """Fill the quantitative categories of references/scoring-framework.md in place.

    Percentiles are computed within the comparison group (Shorts-led vs long-form-led) so the two
    distribution mechanics are never compared directly. Judgment categories stay null.
    """
    groups: dict[str, list[dict]] = {}
    for c in channels:
        top = c["performance"]["top_video"]
        g = "shorts" if top and top["format"] == "short_likely" else "long_form_or_live"
        c["comparison_group"] = g
        groups.setdefault(g, []).append(c)

    for members in groups.values():
        vel = {c["channel_id"]: math.log10(1 + c["performance"]["top_video_views_per_day"])
               for c in members if c["performance"]["top_video_views_per_day"] is not None}
        vsub = {c["channel_id"]: c["performance"]["views_to_subscribers_top_video"]
                for c in members if c["performance"]["views_to_subscribers_top_video"] is not None}
        mom = {c["channel_id"]: c["subscriber_momentum"]["per_day"]
               for c in members if c["subscriber_momentum"]["status"] == "verified_self_collected"}
        eng = {c["channel_id"]: c["performance"]["median_engagement_rate"]
               for c in members if c["performance"]["median_engagement_rate"] is not None}
        p_vel, p_vsub, p_mom, p_eng = map(_percentiles, (vel, vsub, mom, eng))

        for c in members:
            cid, perf = c["channel_id"], c["performance"]
            br = perf["breakout"]
            s: dict[str, dict] = {}
            if cid in p_vel:
                ratio = br.get("top_to_median_of_rest")
                if br.get("rest_median_zero"):
                    outlier = 1.0
                elif ratio is None:  # single upload: neutral, single-hit pathway preserved
                    outlier = 0.5
                else:  # 10x the channel's own baseline = full marks
                    outlier = min(1.0, max(0.0, math.log10(ratio))) if ratio > 0 else 0.0
                pts = 25 * (0.75 * p_vel[cid] + 0.25 * outlier)
                s["early_view_velocity"] = {"points": round(pts), "max": 25, "basis": f"views/day percentile {p_vel[cid]:.2f} in {c['comparison_group']} group; outlier ratio {ratio}"}
            else:
                s["early_view_velocity"] = {"points": None, "max": 25, "basis": "no public view data"}
            s["views_to_subscriber_signal"] = ({"points": round(10 * p_vsub[cid]), "max": 10, "basis": "reach signal, not growth"}
                                               if cid in p_vsub else {"points": None, "max": 10, "basis": "subscribers hidden or zero"})
            s["subscriber_momentum"] = ({"points": round(15 * p_mom[cid]), "max": 15, "basis": "self-collected dated snapshots"}
                                        if cid in p_mom else {"points": None, "max": 15, "basis": "unverified: no dated snapshot history"})
            n = perf["videos_inspected"]
            if n <= 1:
                s["repeatability"] = {"points": None, "max": 10, "basis": "single upload: not penalised (single-hit pathway)"}
            else:
                strong = br.get("uploads_within_25pct_of_top", 1)
                s["repeatability"] = {"points": round(10 * min(1.0, (strong - 1) / 3)), "max": 10, "basis": f"{strong} of {n} uploads within 25% of top views"}
            s["engagement"] = ({"points": round(5 * p_eng[cid]), "max": 5, "basis": "median (likes+comments)/views percentile"}
                               if cid in p_eng else {"points": None, "max": 5, "basis": "likes/comments hidden"})
            conf = 1  # exact creation timestamp from API
            conf += 1 if perf["uploads_history_complete"] else 0
            conf += 1 if c["subscribers"] is not None else 0
            conf += 1 if c["subscriber_momentum"]["status"] == "verified_self_collected" else 0
            s["evidence_confidence"] = {"points": conf, "max": 5, "basis": "API-derived part (4/5); +1 after direct faceless inspection"}
            for k in ("topic_demand", "monetization_potential", "production_feasibility"):
                s[k] = {"points": None, "max": 10, "basis": "requires_judgment"}
            c["score"] = s
            c["auto_score"] = sum(v["points"] for v in s.values() if v["points"] is not None)
            c["auto_score_max"] = sum(v["max"] for v in s.values() if v["points"] is not None)


# --------------------------------------------------------------------------- pipeline

def verify(client: YouTubeClient, channel_ids: list[str], as_of: datetime, store: SnapshotStore | None,
           max_videos: int = 500, log: Callable[[str], None] = lambda m: None) -> tuple[list[dict], list[dict]]:
    """Run the hard gates and collect evidence. Returns (analysed channels, errors)."""
    history = store.load() if store else {}
    channels = fetch_channels(client, channel_ids)
    errors = [{"channel_id": cid, "reason": "channel not returned by API (deleted, terminated or private)"}
              for cid in channel_ids if cid not in channels]
    if store:
        store.append([snapshot_row(ch, as_of) for ch in channels.values()])

    results = []
    for cid, ch in channels.items():
        created = parse_ts(ch.get("snippet", {}).get("publishedAt"))
        if created and as_of - created > MAX_CHANNEL_AGE:
            # Cheap gate first: skip upload crawling for channels that are too old.
            results.append({
                "channel_id": cid, "channel_title": ch["snippet"].get("title"),
                "channel_url": f"https://www.youtube.com/channel/{cid}", "created_at": iso(created),
                "channel_age_days": round(days(as_of - created), 2), "gate_status": "rejected",
                "gate_reasons": [f"channel_older_than_15_days ({days(as_of - created):.2f} d)"],
            })
            continue
        uploads = (ch.get("contentDetails", {}).get("relatedPlaylists") or {}).get("uploads")
        try:
            if uploads:
                vids, complete, note = fetch_upload_ids(client, uploads, max_videos)
            else:
                vids, complete, note = [], True, "no uploads playlist"
            videos = fetch_videos(client, vids) if vids else []
        except QuotaBudgetExhausted as e:
            errors.append({"channel_id": cid, "reason": f"not verified: {e}"})
            continue
        log(f"  {ch['snippet'].get('title')!r}: {len(videos)} videos")
        results.append(analyse_channel(ch, videos, complete, note, as_of, history.get(cid, [])))
    return results, errors


def rank(results: list[dict]) -> list[dict]:
    eligible = [r for r in results if r["gate_status"] == "passed"]
    score_channels(eligible)
    eligible.sort(key=lambda r: (r["auto_score"] / r["auto_score_max"]) if r["auto_score_max"] else 0, reverse=True)
    for i, r in enumerate(eligible, 1):
        r["provisional_rank"] = i
    return eligible


def to_row(r: dict, rank_no: int | None) -> dict:
    perf = r.get("performance") or {}
    top = perf.get("top_video") or {}
    return {
        "rank": rank_no or "",
        "channel_title": r.get("channel_title"),
        "channel_url": r.get("channel_url"),
        "country_signal": r.get("country_signal", "Unknown"),
        "language": r.get("language_signal", "Unknown"),
        "niche": r.get("niche") or "pending",
        "format": r.get("format_category") or perf.get("dominant_format") or "",
        "channel_age_days": r.get("channel_age_days"),
        "first_video_age_days": r.get("first_video_age_days"),
        "subscribers": "hidden" if r.get("subscribers_hidden") else r.get("subscribers"),
        "videos_public": r.get("videos_public"),
        "total_views": r.get("total_views"),
        "top_video_views": top.get("views"),
        "top_video_views_per_day": perf.get("top_video_views_per_day"),
        "breakout_provisional": (perf.get("breakout") or {}).get("label"),
        "faceless_confidence": r.get("faceless_confidence"),
        "auto_score": r.get("auto_score"),
        "auto_score_max": r.get("auto_score_max"),
        "gate_status": r.get("gate_status"),
        "evidence_link": top.get("url"),
    }


def write_outputs(run_dir: Path, meta: dict, leads: dict, results: list[dict], ranked: list[dict], errors: list[dict], client: YouTubeClient) -> None:
    run_dir.mkdir(parents=True, exist_ok=True)
    (run_dir / "candidates.json").write_text(json.dumps(leads, indent=2, ensure_ascii=False), encoding="utf-8")
    (run_dir / "evidence.json").write_text(json.dumps({"meta": meta, "ranked": ranked,
        "not_ranked": [r for r in results if r["gate_status"] != "passed"], "errors": errors}, indent=2, ensure_ascii=False), encoding="utf-8")
    with (run_dir / "ranked.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=CSV_COLUMNS)
        w.writeheader()
        for r in ranked:
            w.writerow(to_row(r, r["provisional_rank"]))
    with (run_dir / "rejected.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["channel_title", "channel_url", "gate_status", "reasons", "anomalies"])
        for r in results:
            if r["gate_status"] != "passed":
                w.writerow([r.get("channel_title"), r.get("channel_url"), r["gate_status"], "; ".join(r.get("gate_reasons", [])), "; ".join(r.get("anomalies", []))])
        for e in errors:
            w.writerow(["", f"https://www.youtube.com/channel/{e['channel_id']}", "error", e["reason"], ""])
    (run_dir / "api_log.json").write_text(json.dumps({"units_used": client.units_used, "quota_budget": client.quota_budget,
                                                      "calls": client.calls}, indent=2, ensure_ascii=False), encoding="utf-8")
    (run_dir / "summary.md").write_text(render_summary(meta, ranked), encoding="utf-8")


def render_summary(meta: dict, ranked: list[dict]) -> str:
    f = meta["funnel"]
    lines = [
        "# Faceless Channel Hunter: automated evidence summary",
        "",
        f"- Research run timestamp (UTC): {meta['research_as_of']}",
        f"- Mode: {meta['mode']}",
        f"- Region / language bias: {meta.get('region') or 'global'} / {meta.get('language') or 'any'}",
        "- Source: YouTube Data API v3 (search.list, channels.list, playlistItems.list, videos.list)",
        f"- Quota units used: {meta['units_used']} of budget {meta['quota_budget']}",
        f"- Discovery stopped early: {meta['coverage'].get('stopped_early') or 'no'}",
        "",
        "## Funnel",
        "",
        f"- Candidates discovered (search results seen): {f['search_results_seen']}",
        f"- Unique channels after deduplication by channel ID: {f['unique_channels']}",
        f"- Passing 15-day channel-age gate: {f['passed_age_gate']}",
        f"- Passing 72-hour first-upload gate (with complete upload history): {f['passed_both_gates']}",
        f"- Needing manual review (anomalies / incomplete history): {f['needs_review']}",
        "- Faceless-verified: pending manual inspection (see `inspection_sample` in evidence.json)",
        "",
        "## Provisional ranking (quantitative only; faceless inspection and judgment categories pending)",
        "",
        "| # | Channel | Age (d) | First video (d) | Subs | Videos | Top views | Top views/day | Breakout | Auto score |",
        "|---:|---|---:|---:|---:|---:|---:|---:|---|---:|",
    ]
    for r in ranked[:50]:
        row = to_row(r, r["provisional_rank"])
        lines.append(f"| {row['rank']} | [{row['channel_title']}]({row['channel_url']}) | {row['channel_age_days']} | {row['first_video_age_days']} | "
                     f"{row['subscribers']} | {row['videos_public']} | {row['top_video_views']} | {row['top_video_views_per_day']} | "
                     f"{row['breakout_provisional']} | {row['auto_score']}/{row['auto_score_max']} |")
    lines += ["", "Metrics collected at the run timestamp. Coverage is limited to the queries, pages and quota listed in",
              "api_log.json; this is not an exhaustive scan of YouTube.", ""]
    return "\n".join(lines)


# --------------------------------------------------------------------------- CLI

def load_dotenv(path: Path) -> None:
    if not path.exists():
        return
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            k, v = line.split("=", 1)
            os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))


def make_client(args) -> YouTubeClient:
    load_dotenv(Path(".env"))
    key = os.environ.get("YOUTUBE_API_KEY")
    if not key and not args.no_key:
        sys.exit("YOUTUBE_API_KEY is not set. Put it in the environment or a local untracked .env file "
                 "(never in chat or git). Use --no-key only if a proxy injects credentials for googleapis.com.")
    return YouTubeClient(transport=urllib_transport(key), quota_budget=args.quota_budget)


def read_lines(path: str | None) -> list[str]:
    if not path:
        return []
    return [l.strip() for l in Path(path).read_text(encoding="utf-8").splitlines() if l.strip() and not l.startswith("#")]


def load_exclusions(paths: list[str]) -> set[str]:
    out: set[str] = set()
    for p in paths or []:
        text = Path(p).read_text(encoding="utf-8")
        out.update(_UC.findall(text))
    return out


def as_of_from(args) -> datetime:
    return parse_ts(args.as_of) if args.as_of else datetime.now(timezone.utc).replace(microsecond=0)


def cmd_run(args, discover_only: bool = False) -> int:
    client = make_client(args)
    as_of = as_of_from(args)
    out_dir = Path(args.out_dir)
    queries = (args.query or []) + read_lines(args.queries_file)
    mode = "Targeted Discovery" if queries else "Auto Discovery"
    if not queries and not args.channel:
        queries = DEFAULT_QUERIES
    exclude = load_exclusions(args.exclude)

    print(f"research_as_of={iso(as_of)} mode={mode} queries={len(queries)} budget={args.quota_budget}", file=sys.stderr)
    seeds, unresolved = resolve_channel_refs(client, (args.channel or []) + read_lines(args.channels_file))
    leads, coverage = {}, {"queries_run": [], "search_calls": 0, "results_seen": 0, "stopped_early": None}
    if queries:
        share = None if discover_only else int(args.quota_budget * args.discovery_share)
        leads, coverage = discover(client, DiscoveryOptions(queries=queries, as_of=as_of, region=args.region,
                                   language=args.language, pages=args.pages, channel_search=not args.no_channel_search,
                                   search_unit_budget=share), exclude)
    for s in seeds:
        if s not in exclude:
            leads.setdefault(s, {"channel_id": s, "channel_title": None, "discovered_via": [{"seed": True}]})
    coverage["unresolved_refs"] = unresolved
    print(f"discovered {len(leads)} unique channels with {coverage['search_calls']} searches", file=sys.stderr)

    run_dir = out_dir / "runs" / as_of.strftime("%Y%m%dT%H%M%SZ")
    if discover_only:
        run_dir.mkdir(parents=True, exist_ok=True)
        (run_dir / "candidates.json").write_text(json.dumps({"research_as_of": iso(as_of), "coverage": coverage, "leads": leads},
                                                            indent=2, ensure_ascii=False), encoding="utf-8")
        print(run_dir / "candidates.json")
        return 0

    store = SnapshotStore(out_dir / "snapshots.jsonl")
    results, errors = verify(client, list(leads), as_of, store, args.max_videos_per_channel,
                             log=lambda m: print(m, file=sys.stderr))
    ranked = rank(results)
    meta = _meta(as_of, mode, args, client, coverage, leads, results, ranked)
    write_outputs(run_dir, meta, leads, results, ranked, errors, client)
    print(f"{len(ranked)} channels passed both gates; outputs in {run_dir}", file=sys.stderr)
    print(run_dir)
    return 0


def _meta(as_of, mode, args, client, coverage, leads, results, ranked) -> dict:
    return {
        "research_as_of": iso(as_of), "mode": mode, "region": getattr(args, "region", None),
        "language": getattr(args, "language", None), "units_used": client.units_used,
        "quota_budget": client.quota_budget, "coverage": coverage,
        "hard_filters": {"max_channel_age_days": 15, "min_first_video_age_hours": 72,
                         "max_video_count": None, "min_views": None, "min_subscribers": None},
        "funnel": {
            "search_results_seen": coverage.get("results_seen", 0),
            "unique_channels": len(leads),
            "passed_age_gate": sum(1 for r in results if not any(x.startswith("channel_older") for x in r.get("gate_reasons", []))),
            "passed_both_gates": len(ranked),
            "needs_review": sum(1 for r in results if r["gate_status"] in ("needs_manual_review", "first_upload_age_unverified")),
        },
    }


def cmd_verify(args) -> int:
    client = make_client(args)
    as_of = as_of_from(args)
    out_dir = Path(args.out_dir)
    refs = (args.channel or []) + read_lines(args.channels_file)
    for p in args.candidates or []:
        data = json.loads(Path(p).read_text(encoding="utf-8"))
        refs += list(data.get("leads", data))
    ids, unresolved = resolve_channel_refs(client, refs)
    leads = {i: {"channel_id": i} for i in ids}
    results, errors = verify(client, ids, as_of, SnapshotStore(out_dir / "snapshots.jsonl"), args.max_videos_per_channel,
                             log=lambda m: print(m, file=sys.stderr))
    ranked = rank(results)
    coverage = {"results_seen": len(ids), "unresolved_refs": unresolved, "stopped_early": None}
    meta = _meta(as_of, "Verification of supplied channels", args, client, coverage, leads, results, ranked)
    run_dir = out_dir / "runs" / as_of.strftime("%Y%m%dT%H%M%SZ")
    write_outputs(run_dir, meta, leads, results, ranked, errors, client)
    print(run_dir)
    return 0


def cmd_snapshot(args) -> int:
    client = make_client(args)
    as_of = as_of_from(args)
    store = SnapshotStore(Path(args.out_dir) / "snapshots.jsonl")
    ids, _ = resolve_channel_refs(client, (args.channel or []) + read_lines(args.channels_file))
    if args.all_known:
        ids = list(dict.fromkeys(ids + list(store.load())))
    channels = fetch_channels(client, ids)
    store.append([snapshot_row(ch, as_of) for ch in channels.values()])
    hist = store.load()
    for cid, ch in channels.items():
        m = subscriber_momentum(hist.get(cid, []))
        print(f"{cid}\t{ch['snippet'].get('title')}\t{m['status']}\t{m.get('per_day', '')}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="fch.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)

    def common(sp):
        sp.add_argument("--out-dir", default=DEFAULT_OUT_DIR, help="where runs/ and snapshots.jsonl go (default: ./fch-data)")
        sp.add_argument("--quota-budget", type=int, default=9000, help="max API units this invocation may spend (daily default quota is 10,000)")
        sp.add_argument("--as-of", help="override research timestamp (ISO-8601, UTC); default now")
        sp.add_argument("--no-key", action="store_true", help="send requests without a key (only if a proxy injects credentials)")
        sp.add_argument("--channel", action="append", help="channel id, URL or @handle (repeatable)")
        sp.add_argument("--channels-file", help="file with one channel id/URL/@handle per line")
        sp.add_argument("--max-videos-per-channel", type=int, default=500)

    for name, help_ in (("run", "discover + verify + rank"), ("discover", "discovery only (writes candidates.json)")):
        sp = sub.add_parser(name, help=help_)
        common(sp)
        sp.add_argument("--query", "-q", action="append", help="search query (repeatable); none = Auto Discovery matrix")
        sp.add_argument("--queries-file")
        sp.add_argument("--region", help="regionCode bias, e.g. US (bias only; not a country filter)")
        sp.add_argument("--language", help="relevanceLanguage bias, e.g. en")
        sp.add_argument("--pages", type=int, default=1, help="result pages per query and search type (50 results, 100 units each)")
        sp.add_argument("--no-channel-search", action="store_true", help="skip type=channel searches (halves search cost)")
        sp.add_argument("--discovery-share", type=float, default=0.7, help="share of quota budget discovery may use (run only)")
        sp.add_argument("--exclude", action="append", help="file(s) with previously reported channel IDs to skip (e.g. earlier evidence.json)")

    sp = sub.add_parser("verify", help="apply gates and collect evidence for given channels")
    common(sp)
    sp.add_argument("--candidates", action="append", help="candidates.json from a discover run")

    sp = sub.add_parser("snapshot", help="record dated subscriber snapshots (1 unit per 50 channels)")
    common(sp)
    sp.add_argument("--all-known", action="store_true", help="include every channel already in snapshots.jsonl")

    sub.add_parser("default-queries", help="print the Auto Discovery query matrix")
    return p


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        if args.cmd == "run":
            return cmd_run(args)
        if args.cmd == "discover":
            return cmd_run(args, discover_only=True)
        if args.cmd == "verify":
            return cmd_verify(args)
        if args.cmd == "snapshot":
            return cmd_snapshot(args)
        if args.cmd == "default-queries":
            print("\n".join(DEFAULT_QUERIES))
            return 0
    except ApiError as e:
        print(f"YouTube API error: {e}", file=sys.stderr)
        return 2
    return 1


if __name__ == "__main__":
    sys.exit(main())
