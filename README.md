# usa-news-automation

A live AI news host. An animated avatar reads US headlines aloud and answers
viewers from YouTube or Twitch chat.

```
RSS feeds ─┐
           ├─► newscaster (this repo) ─► Open-LLM-VTuber ─► browser page ─► OBS ─► stream
live chat ─┘     picks what's next        writes and speaks    shows the avatar
```

The avatar is [Open-LLM-VTuber](https://github.com/Open-LLM-VTuber/Open-LLM-VTuber),
downloaded unmodified at a pinned version into `vendor/`.

## Setup

You need git, ffmpeg, [uv](https://docs.astral.sh/uv/) and an
[Anthropic API key](https://platform.claude.com/). The scripts run on macOS and
Linux; on Windows, use WSL.

```bash
cp .env.example .env        # then add ANTHROPIC_API_KEY
uv run --no-project --with pyyaml python scripts/setup_avatar.py
```

Setup options (re-run it any time):

- `--model NAME`: the default is `claude-opus-5-6`. Every story and reply is a
  paid request, so for long streams consider `claude-haiku-5-5`, which costs far
  less.
- `--llm ollama_llm --model NAME`: use a free local model through Ollama.
- `--voice NAME`: any Edge TTS voice.

## Run

1. Start the avatar: `scripts/run_avatar.sh`
2. Open <http://localhost:12393>. The first time only, open Settings (gear icon)
   and set **WebSocket URL** to `ws://localhost:12393/proxy-ws`. Click the page
   once so the browser allows sound, and leave its microphone off.
3. Start the show: `scripts/run_newscaster.sh`

To stream, capture that browser window and its sound in OBS. Collapse the
page's side and bottom panels first: they show the raw prompts.

## Settings

`config.yaml` holds the news feeds, chat, filters and pacing. `persona.txt` holds
the host's character and editorial rules; re-run setup after changing it.

- **YouTube chat**: set `youtube_video_id`, and put a YouTube Data API v3 key in
  `.env`. Polling uses your daily API quota, so raise `youtube_poll_seconds` for
  long streams.
- **Twitch chat**: set `twitch_channel`. No key needed.

## Before you go live

- **Watch it.** The host is told to state only what the feed says, but a language
  model can still get facts wrong or be provoked by chat. Nobody approves lines
  before they air. Fill in `blocked_words` and `skip_keywords`.
- **Rights.** Check each feed's terms before using it on a monetised stream. The
  bundled Live2D characters have [their own licence](https://github.com/Open-LLM-VTuber/Open-LLM-VTuber/blob/main/LICENSE-Live2D.md),
  separate from the MIT code.
- **Disclosure.** Check your platform's rules on labelling AI-generated content.

## Tests

```bash
uv venv --python 3.12 && uv pip install -r requirements-dev.txt
.venv/bin/python -m pytest
```
