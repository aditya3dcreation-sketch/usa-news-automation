# USA News Video Automation System

A Python + FFmpeg pipeline that turns verified U.S. news stories into
**9:16 YouTube Shorts** and **16:9 long-form YouTube videos** — with American
English voiceover, licensed visuals, and animated captions. **Nothing is ever
published without explicit human approval.**

> Status: **foundation.** Configuration, SQLite storage, video job status
> tracking and a health-check API are done. The pipeline stages aren't built yet.

---

## Guiding principles

| Principle | How it shows up |
|---|---|
| **Free & local first** | No paid APIs. Local LLM (Ollama), local TTS (Piper), local speech alignment (faster-whisper). Free-tier APIs only where unavoidable (Pexels, Pixabay, YouTube Data API). |
| **Accuracy over speed** | A story cannot reach script generation until it passes fact verification (multi-source corroboration + trusted-source allowlist). |
| **Licensing is tracked** | Every visual asset carries license metadata and attribution into a ledger; unlicensed assets are rejected by QC. |
| **Human in the loop** | Pipeline stops at `AWAITING_APPROVAL`. Publishing only runs for jobs a human approved. |
| **Secrets in env vars** | All keys come from environment variables (`.env` locally, never committed). |
| **Mobile-friendly** | A REST API + responsive web dashboard so stories can be reviewed and approved from a phone. |
| **Scalable** | Each stage is an independent module with clear inputs/outputs, so stages can later run as separate workers. |

---

## Pipeline overview

```
 RSS feeds ─► 1 Research ─► 2 Verification ─► 3 Script ─► 4 Voiceover
                                                              │
       ┌──────────────────────────────────────────────────────┘
       ▼
 5 Visuals ─► 7 Captions & headlines ─► 6 FFmpeg render ─┬─► 8 Shorts (9:16)
                                                          └─► 9 Long-form (16:9)
                                                                   │
                         10 Quality control ◄──────────────────────┘
                                 │
                       HUMAN APPROVAL (mobile dashboard)
                                 │  approved only
                                 ▼
                         Publishing (YouTube)
```

Job states (`src/news_automation/core/job_status.py`):

```
discovered → researching → scripting → voiceover → editing → quality_check
          → awaiting_approval → approved → completed
```

- `quality_check` can send a job back to `editing` for a re-render.
- `awaiting_approval` can only be left by a **named human reviewer**
  (`approved` or `rejected`). The pipeline's `system` actor can't approve or reject.
- `completed` is only reachable from `approved`.
- Any working state can go to `failed`, and a failed job can be retried from `discovered`.
- `completed` and `rejected` are final. Every change is recorded in an audit table
  (`job_status_changes`) with who made it, when, and why.

---

## Project structure

```
usa-news-automation/
├── config/
│   ├── feeds/               # RSS feed lists by category (politics, economy, weather…)
│   ├── sources/             # trusted-source allowlist & credibility tiers
│   ├── render_presets/      # resolution, bitrate, fps for 9:16 and 16:9
│   └── prompts/             # LLM prompt templates for news scripts
│
├── src/news_automation/
│   ├── core/                # settings (env vars), logging, shared types, job states
│   ├── research/            # (1) News research & RSS
│   │   ├── feeds/           #     feed polling, dedup, scheduling
│   │   ├── extractors/      #     full-article text extraction
│   │   └── ranking/         #     newsworthiness / trend scoring
│   ├── verification/        # (2) Fact verification
│   │   ├── claims/          #     key-claim extraction from articles
│   │   └── cross_check/     #     multi-source corroboration, source tiers
│   ├── scripting/           # (3) AI news script generation
│   │   ├── llm/             #     local LLM client (Ollama)
│   │   └── templates/       #     Shorts vs long-form script structures
│   ├── voiceover/           # (4) American English voiceover
│   │   ├── engines/         #     Piper TTS (en_US voices); pluggable engines
│   │   └── postprocess/     #     loudness normalization, silence trimming
│   ├── visuals/             # (5) Licensed news visuals
│   │   ├── providers/       #     Pexels, Pixabay, Wikimedia Commons, U.S. gov public domain
│   │   └── licensing/       #     license checks, attribution, asset ledger
│   ├── rendering/           # (6) FFmpeg video editing
│   │   ├── ffmpeg/          #     command builders, filtergraphs, ffprobe helpers
│   │   └── timeline/        #     scene/timeline model (clips, durations, transitions)
│   ├── captions/            # (7) Animated captions & headlines
│   │   ├── alignment/       #     word-level timing (faster-whisper)
│   │   ├── styles/          #     ASS caption styles (word highlight, pop-in)
│   │   └── headlines/       #     lower thirds, title cards, "BREAKING" banners
│   ├── formats/
│   │   ├── shorts/          # (8) 9:16, 1080×1920, ≤ 60 s, safe-area layout
│   │   └── longform/        # (9) 16:9, 1920×1080, chapters, intro/outro
│   ├── quality_control/     # (10) Video quality control
│   │   ├── checks/          #     duration, resolution, audio LUFS, black/frozen frames,
│   │   │                    #     caption sync, license completeness
│   │   └── reports/         #     QC report generation (JSON + human-readable)
│   ├── approval/            # human approval workflow & audit trail
│   ├── publishing/
│   │   └── youtube/         # YouTube Data API upload (approved jobs only)
│   ├── pipeline/            # orchestration: runs stages, tracks job state
│   ├── api/                 # FastAPI backend for the mobile dashboard
│   │   ├── routes/
│   │   └── schemas/
│   └── storage/             # database models & migrations (SQLite by default)
│       ├── models/
│       └── migrations/
│
├── dashboard/               # mobile-first approval UI (responsive, installable PWA)
│   ├── templates/
│   └── static/{css,js,icons}/
│
├── assets/
│   ├── fonts/               # open-license fonts only
│   ├── branding/            # logo, intro/outro stingers, color palette
│   ├── music/               # royalty-free background beds
│   ├── sfx/                 # whooshes, transitions
│   └── licenses/            # license texts / receipts for bundled assets
│
├── data/                    # runtime working files (to be git-ignored)
│   ├── raw_feeds/  articles/  verified/  scripts/  audio/  visuals/
│   ├── captions/   renders/{shorts,longform}/  qc_reports/  approved/  logs/
│
├── tests/{unit,integration,fixtures}/
├── scripts/                 # CLI helpers (run pipeline, download voice models…)
└── docs/                    # architecture notes, runbooks, editorial policy
```

---

## Technology choices (all free)

| Stage | Tool | Cost |
|---|---|---|
| RSS & extraction | `feedparser`, `httpx`, `trafilatura` | Free / OSS |
| Fact verification | Multi-source matching (`rapidfuzz`) + source allowlist | Free / OSS |
| Script generation | [Ollama](https://ollama.com) running a local open-weights model | Free, local |
| Voiceover | [Piper TTS](https://github.com/rhasspy/piper) `en_US` voices | Free, offline |
| Visuals | Pexels API, Pixabay API, Wikimedia Commons, U.S. government public-domain media | Free (API keys) |
| Captions | `faster-whisper` for word timing, `pysubs2` for ASS styling | Free, local |
| Rendering | FFmpeg / ffprobe (system install) | Free / OSS |
| QC | ffprobe + `pyloudnorm` | Free / OSS |
| Dashboard / API | FastAPI, Jinja2, SQLite | Free / OSS |
| Publishing | YouTube Data API v3 | Free (daily quota) |

> **Licensing note:** Wire-service photos and video (AP, Reuters, Getty, network
> footage) are **not** free and must not be used without a license. Each
> visual's source, license and attribution are stored in the asset ledger. Also
> check each Piper voice model's license before using it commercially.

---

## Environment variables

All secrets and settings are read from environment variables using Pydantic
Settings (`src/news_automation/core/config.py`). For local development,
`cp .env.example .env` and fill in values. `.env` is git-ignored. API keys are
held as `SecretStr`, so they're masked in logs and error messages.

| Variable | Purpose |
|---|---|
| `ENVIRONMENT` | `development` \| `test` \| `production` (API docs are hidden in production) |
| `LOG_LEVEL` | `DEBUG` … `CRITICAL` |
| `API_HOST` / `API_PORT` | Defaults to `127.0.0.1:8000` (local only) |
| `PEXELS_API_KEY` | Pexels stock photos/video (free) |
| `PIXABAY_API_KEY` | Pixabay stock photos/video (free) |
| `OLLAMA_HOST` | Local LLM endpoint, default `http://localhost:11434` |
| `OLLAMA_MODEL` | Local model name used for scripts |
| `PIPER_VOICE` | Piper voice model, e.g. `en_US-lessac-medium` |
| `YOUTUBE_CLIENT_SECRETS_FILE` | Path to the OAuth client JSON (never committed) |
| `DATABASE_URL` | Defaults to `sqlite:///data/app.db` (SQLite only) |
| `DASHBOARD_ADMIN_TOKEN` | Protects the approval dashboard |
| `PUBLISHING_ENABLED` | Must be `true` for uploads; default `false` |

---

## Human approval & publishing safety

1. Rendered videos that pass QC move to `AWAITING_APPROVAL`.
2. A reviewer opens the mobile dashboard and sees the video preview, script,
   sources, verification report, QC report and asset licenses.
3. The reviewer chooses **Approve**, **Reject** (with reason), or **Request changes**.
4. Publishing runs only when the job is `APPROVED` **and**
   `PUBLISHING_ENABLED=true`. Every decision goes into an audit log.

---

## Getting started (local)

```bash
# 1. System requirements
#    - Python 3.11+
#    - FFmpeg (ffmpeg + ffprobe on PATH)
#    - Ollama (optional until script generation is built)

# 2. Python environment
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt

# 3. Configuration
cp .env.example .env             # then edit; never commit .env

# 4. Run the API (local only)
uvicorn news_automation.api.main:app --app-dir src
curl http://127.0.0.1:8000/health
# -> {"status":"ok","database":"ok","version":"0.1.0"}

# 5. Run the tests
pytest
```

---

## Roadmap

- [x] Folder structure, README, requirements
- [x] Core: settings (env vars), `.env.example`, `.gitignore`, SQLite, job state
      tracking with audit trail, `/health` endpoint, unit tests
- [ ] Logging setup
- [ ] Stage 1: RSS research
- [ ] Stage 2: Fact verification
- [ ] Stage 3: Script generation
- [ ] Stage 4: Voiceover
- [ ] Stage 5: Licensed visuals
- [ ] Stages 6–9: Rendering, captions, Shorts & long-form
- [ ] Stage 10: Quality control
- [ ] Approval dashboard & API
- [ ] YouTube publishing (approval-gated)

**Not in scope:** deployment, hosting, and paid services.
