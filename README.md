# History Studio

An automated pipeline for faceless, long-form (35–50 min) English history documentaries for YouTube. It is modelled on the format that works in this niche ("The ENTIRE History of X in N Minutes"), but every script, voice and visual is your own.

Start with the channel research behind it: [docs/CHANNEL_ANALYSIS.md](docs/CHANNEL_ANALYSIS.md).

## What it does

| Step | Tool | Output |
|---|---|---|
| Topic ideas | Claude | ranked list of next videos |
| Script | Claude: outline, then cold open + ~10 chapters + outro, written with a visual cue per scene | `script.json`, `script.md` |
| Fact-check | Claude, as a second, independent pass | `factcheck.md` (stops the run on high-severity issues) |
| Voiceover | ElevenLabs (or `espeak` / `silent` for tests) | one MP3 per scene |
| Visuals | Wikimedia Commons (only public domain, CC0, CC BY, CC BY-SA), Natural Earth maps with the countries highlighted, chapter title cards | one image per scene, `credits.json` |
| Video | ffmpeg: Ken Burns pans and zooms, chapter cards, optional music bed, loudness normalised to -16 LUFS | `final.mp4` (1080p30) |
| Packaging | chapters with real timestamps, auto image credits, tags, SRT captions, thumbnail | `metadata.json`, `subtitles.srt`, `thumbnail.jpg` |
| Upload | YouTube Data API v3, scheduled publishing, thumbnail and captions | video on your channel |

## Setup

```bash
# Python 3.10+ and ffmpeg
pip install -r requirements.txt
cp config.example.yaml config.yaml      # set channel_name, voice id, etc.

ant auth login        # or: export ANTHROPIC_API_KEY=...
export ELEVENLABS_API_KEY=...            # ElevenLabs paid plan (commercial use)
```

For uploads, create a Google Cloud project, enable **YouTube Data API v3**, and create an OAuth client of type **Desktop app**. Save its JSON as `client_secret.json` in the repo root. The first upload opens a browser to sign in to your channel.

## Usage

```bash
python -m history_studio ideas                                   # what to make next
python -m history_studio script "The Entire History of Portugal" # write + fact-check
#   -> read projects/<slug>/factcheck.md, fix narration in projects/<slug>/script.json
python -m history_studio build the-entire-history-of-portugal    # voice, visuals, render
#   -> watch projects/<slug>/final.mp4, check thumbnail.jpg and metadata.json
python -m history_studio upload the-entire-history-of-portugal --publish-at 2026-12-10T15:00:00Z
```

To do everything at once: `python -m history_studio make "Topic" --upload --publish-at ...`. It stops if the fact-check finds high-severity problems unless you pass `--yes`.

For a dry run without any voice API: `build <slug> --voice silent`.

**Re-doing part of a video.** Every step is cached per scene. To redo a scene, delete its files in `audio/`, `visuals/` and `build/clips/`, then run `build` again. To swap a picture, drop your own image in as `visuals/<scene_id>.jpg` and delete the matching clip in `build/clips/`.

## Cost per 40-minute video (rough)

- Claude (outline + 12 sections + fact-check on Opus 5.5): roughly $1–3
- ElevenLabs: ~36,000 characters, which fits within a Creator-tier month for a few videos
- YouTube API: free (one upload uses ~2,000 of the 10,000 daily quota units)

## Staying monetizable

YouTube demonetizes "inauthentic" (mass-produced, repetitive) content. The pipeline's fact-check step and the per-scene manual overrides are there so you can add real editorial work:

- Read every script and fix the fact-check findings.
- Replace weak images.
- Pick a distinctive narrator voice.
- Add your own music and intro.

Publish at a pace you can review properly; start at ~3 per week. Set `contains_synthetic_media: true` if a video shows realistic AI-generated people or events.

## Tests

```bash
python -m pytest -q   # includes an offline end-to-end render (needs ffmpeg)
```
