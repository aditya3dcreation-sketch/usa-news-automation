"""Thumbnail, YouTube metadata, and upload."""
from __future__ import annotations

import json
import os
from pathlib import Path

from PIL import Image, ImageDraw

from .render import ACCENT, BG, PANEL, TEXT, fit_font, font, wrap
from .script import fmt


# ---------------- thumbnail ----------------
def thumbnail(topic: dict, ranked, out: Path) -> Path:
    W, H = 1280, 720
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, 16], fill=ACCENT)
    headline = topic["title"].split(" (")[0].upper()
    size = 92
    while True:
        lines = wrap(d, headline, font(size), 700)
        if len(lines) <= 4 or size <= 48:
            break
        size -= 6
    y = 70
    for ln in lines:
        d.text((50, y), ln, font=font(size), fill=TEXT)
        y += int(size * 1.15)
    # #3 and #2 shown, #1 kept hidden: the video reveals it
    y = 90
    for i in (3, 2, 1):
        d.rounded_rectangle([790, y, 1240, y + 170], radius=24, fill=PANEL)
        d.text((820, y + 85), f"#{i}", font=font(80), fill=ACCENT, anchor="lm")
        if i == 1:
            d.text((1100, y + 85), "?", font=font(120), fill=ACCENT, anchor="mm")
        else:
            r = ranked[i - 1]
            d.text((960, y + 58), r.name, font=fit_font(d, r.name, 270, 40), fill=TEXT, anchor="lm")
            d.text((960, y + 118), fmt(r.value, topic["format"]), font=font(40), fill=ACCENT, anchor="lm")
        y += 195
    d.text((50, H - 80), "CAN YOU GUESS #1?", font=font(52), fill=ACCENT)
    img.save(out, quality=92)
    return out


# ---------------- metadata ----------------
def metadata(topic: dict, ranked, ds, short: bool) -> dict:
    n = len(ranked)
    title = f"Top {n} {topic['title']} ({ds.asof_text or ds.year} Data)"
    if short:
        title = f"{topic['title']} #shorts"
    title = title[:100]
    lines = [
        f"The {n} {dict(state='states', city='big U.S. cities', metro='major U.S. metro areas')[topic['geo']]} "
        f"ranked by {topic['metric']}, using {ds.source_name} data.",
        "",
    ]
    if ds.national:
        lines.append(f"U.S. overall: {fmt(ds.national, topic['format'])}")
        lines.append("")
    for i, r in enumerate(ranked, start=1):
        lines.append(f"{i}. {r.name} - {fmt(r.value, topic['format'])}")
    lines += [
        "",
        f"Data source: {ds.source_url}",
        "Estimates have margins of error; small differences between places may not be significant.",
        "",
        "Comment where your " + ("state" if topic["geo"] == "state" else "city") + " ranks!",
        "#USA #Rankings #America #Data",
    ]
    tags = ["usa", "united states", "america", "ranking", "top 10", "census data",
            topic["metric"], "states" if topic["geo"] == "state" else "cities",
            *[r.name.split(",")[0] for r in ranked[:5]]]
    return {
        "title": title,
        "description": "\n".join(lines)[:4900],
        "tags": tags[:30],
        "categoryId": "27",  # Education
    }


# ---------------- upload ----------------
def upload(video: Path, meta: dict, thumb: Path | None, privacy: str = "private") -> str:
    """Upload to YouTube with the Data API v3.

    Needs YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_TOKEN (see README).
    Videos go up as `private` by default so you can review them first.
    """
    from google.oauth2.credentials import Credentials
    from googleapiclient.discovery import build
    from googleapiclient.http import MediaFileUpload

    creds = Credentials(
        token=None,
        refresh_token=os.environ["YT_REFRESH_TOKEN"],
        client_id=os.environ["YT_CLIENT_ID"],
        client_secret=os.environ["YT_CLIENT_SECRET"],
        token_uri="https://oauth2.googleapis.com/token",
        scopes=["https://www.googleapis.com/auth/youtube.upload"],
    )
    yt = build("youtube", "v3", credentials=creds)
    body = {
        "snippet": {k: meta[k] for k in ("title", "description", "tags", "categoryId")},
        "status": {
            "privacyStatus": privacy,
            "selfDeclaredMadeForKids": False,
            # Voice is synthetic but the content is factual charts, not realistic
            # depictions of people or events, so this is not "altered content".
            "containsSyntheticMedia": False,
        },
    }
    req = yt.videos().insert(part="snippet,status", body=body,
                             media_body=MediaFileUpload(str(video), chunksize=-1, resumable=True))
    resp = None
    while resp is None:
        _, resp = req.next_chunk()
    vid = resp["id"]
    if thumb:
        try:
            yt.thumbnails().set(videoId=vid, media_body=MediaFileUpload(str(thumb))).execute()
        except Exception as e:  # custom thumbnails need a verified channel
            print(f"  thumbnail not set: {e}")
    return vid


def save_meta(meta: dict, out: Path) -> None:
    out.write_text(json.dumps(meta, indent=2))
