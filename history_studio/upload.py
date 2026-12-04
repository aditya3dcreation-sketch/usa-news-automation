"""YouTube upload via the YouTube Data API v3 (OAuth, resumable upload)."""

from __future__ import annotations

import json
from pathlib import Path

from .config import Config

SCOPES = [
    "https://www.googleapis.com/auth/youtube.upload",
    "https://www.googleapis.com/auth/youtube.force-ssl",  # thumbnails + captions
]


def _youtube(cfg: Config):
    from google.auth.transport.requests import Request
    from google.oauth2.credentials import Credentials
    from google_auth_oauthlib.flow import InstalledAppFlow
    from googleapiclient.discovery import build

    creds = None
    if cfg.token_file.exists():
        creds = Credentials.from_authorized_user_file(str(cfg.token_file), SCOPES)
    if creds and creds.expired and creds.refresh_token:
        creds.refresh(Request())
    if not creds or not creds.valid:
        if not cfg.client_secrets_file.exists():
            raise RuntimeError(
                f"Missing {cfg.client_secrets_file}. Create an OAuth client (Desktop app) in Google "
                "Cloud Console with the YouTube Data API v3 enabled and save its JSON there."
            )
        flow = InstalledAppFlow.from_client_secrets_file(str(cfg.client_secrets_file), SCOPES)
        creds = flow.run_local_server(port=0)
        cfg.token_file.write_text(creds.to_json())
    return build("youtube", "v3", credentials=creds)


def upload(cfg: Config, project: Path, publish_at: str | None = None, log=print) -> str:
    """Uploads final.mp4 with metadata, thumbnail and captions. Returns the video id.

    publish_at: RFC 3339 time (e.g. 2026-12-10T15:00:00Z). The video stays private
    until then and YouTube publishes it automatically.
    """
    from googleapiclient.http import MediaFileUpload

    meta = json.loads((project / "metadata.json").read_text())
    yt = _youtube(cfg)

    status = {
        "privacyStatus": "private" if publish_at else cfg.privacy_status,
        "selfDeclaredMadeForKids": False,
        "containsSyntheticMedia": cfg.contains_synthetic_media,
    }
    if publish_at:
        status["publishAt"] = publish_at
    body = {
        "snippet": {
            "title": meta["title"],
            "description": meta["description"],
            "tags": meta["tags"],
            "categoryId": cfg.category_id,
            "defaultLanguage": "en",
            "defaultAudioLanguage": "en",
        },
        "status": status,
    }
    video = next((project / n for n in ("episode_final.mp4", "final.mp4") if (project / n).exists()), None)
    if video is None:
        raise FileNotFoundError(f"No rendered video in {project}")
    media = MediaFileUpload(str(video), mimetype="video/mp4", chunksize=16 * 1024 * 1024,
                            resumable=True)
    request = yt.videos().insert(part="snippet,status", body=body, media_body=media)
    response = None
    while response is None:
        progress, response = request.next_chunk()
        if progress:
            log(f"Uploading: {progress.progress() * 100:.0f}%")
    video_id = response["id"]
    log(f"Uploaded: https://youtu.be/{video_id}")

    thumb = project / "thumbnail.jpg"
    if thumb.exists():
        yt.thumbnails().set(videoId=video_id, media_body=MediaFileUpload(str(thumb))).execute()
        log("Thumbnail set")
    srt = project / "subtitles.srt"
    if srt.exists():
        yt.captions().insert(
            part="snippet",
            body={"snippet": {"videoId": video_id, "language": "en", "name": "English", "isDraft": False}},
            media_body=MediaFileUpload(str(srt), mimetype="application/octet-stream"),
        ).execute()
        log("Captions uploaded")
    if meta.get("pinned_comment"):
        log("Note: post pinned_comment.txt as a comment and pin it (the description was too long for all credits).")
    (project / "upload.json").write_text(json.dumps({"video_id": video_id, "publish_at": publish_at}, indent=2))
    return video_id
