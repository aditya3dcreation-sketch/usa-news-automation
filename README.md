# History Studio

Makes faceless "The ENTIRE History of X" documentaries for YouTube in the **Complete History Studio** look:
- public-domain paintings, statues and manuscripts full screen with slow pushes and honest captions
- a parchment atlas where real historical borders spread and shrink through the centuries
- ink-and-wash drawings, chapter cards in Cinzel, year titles, timelines and name cards
- a free house narrator (Kokoro `am_michael`) at documentary pace
- a generated epic score, so there are no copyright claims

The skill itself (engine, house rules, fonts, maps, the Rome reference film) lives in [`.claude/skills/complete-history-studio/`](.claude/skills/complete-history-studio/SKILL.md). This repo automates its workflow with Claude.

Channel research behind the format: [docs/CHANNEL_ANALYSIS.md](docs/CHANNEL_ANALYSIS.md).

## Workflow

```bash
python -m history_studio ideas                                      # 10 subjects with cold-open hooks
python -m history_studio script "The Entire History of Rome" --minutes 20
#  -> projects/<slug>/sources.md, script.txt, factcheck.md, kit.json
#     Read them, fix script.txt (it is what the narrator reads).
python -m history_studio preview the-entire-history-of-rome        # 60-90 s preview
#  -> projects/<slug>/preview/episode_final.mp4 (+ contact sheets in build/stills)
python -m history_studio approve the-entire-history-of-rome
python -m history_studio film the-entire-history-of-rome           # the full documentary
python -m history_studio upload the-entire-history-of-rome --publish-at 2026-12-10T15:00:00Z
```

These steps follow the skill:

| Skill step | What happens |
|---|---|
| 1. Subject | `ideas` follows `references/research.md`. View counts are never invented; demand is marked "unverified". |
| 2. Research | `sources.md`: every date, number, name and quote with a source, legends marked, a "Historians disagree" section (`references/legal.md`). |
| 3. Script | Cold open, the promise, one `[CHAPTER: PART ONE \| THE KINGS]` per era, legend vs. evidence, a callback ending, ~145 words a minute (`references/script.md`). Then a separate fact-check pass. **You approve the script before anything is rendered.** |
| 4. Voice | Kokoro `am_michael`: 0.95 speed for the cold open, 0.9 with longer breaths from the first chapter, 2.2 s silence per chapter card. Every sentence's timing is recorded, so shots land on the right words. |
| 5. Art & maps | Claude plans every shot by sentence (`plan.json`): art, map moments with border keys, ink drawings, captions, name cards, year titles, timelines and music cues (`references/doc.md`). Border names are checked against the historical-basemaps snapshots. For each painting, Claude looks at the free-licence candidates from Wikimedia Commons, picks the one that really shows the subject (or none), and writes the caption from the actual picture. |
| 6-7. Render | The skill's engine renders contact sheets first, then the film at -14 LUFS with the voice leading and music 8-10 dB under. **Preview first; the full film only after `approve`.** |
| Deliver | `upload.md` (3 titles, description with chapters, art credits, the borders credit, sources line, tags, 3 thumbnail ideas), `metadata.json`, `subtitles.srt`, `thumbnail.jpg`. |

## Editing a film

Each of `preview/` and `film/` is an engine project:
- **Change a shot:** edit `plan.json`. For example, change a `push`, a map `views` key or an overlay. To re-pick a painting, delete that shot's `"chosen"` entry and run the command again.
- **Use your own picture:** put it in `media/` and point the shot's `chosen.file` at it.
- **Check frames:** `python3 episode.py stills 12 40 95` writes contact sheets to `build/stills/`.
- **Re-render a segment:** `python3 episode.py redo doc_03`, then `audio` and `final`.
- **Use your own music:** drop a licensed track into `music/` (see `references/music.md`). It replaces the generated score.
- **Change the narration:** edit `script.txt` in the project. The next `preview`/`film` run re-narrates and re-plans automatically.

## Setup

```bash
pip install -r requirements.txt        # Python 3.10-3.13, plus ffmpeg
# Linux only: sudo apt-get install libegl1   (needed by skia)
cp config.example.yaml config.yaml     # channel name, narrator, YouTube settings
ant auth login                         # or: export ANTHROPIC_API_KEY=...
```

The first narration downloads the Kokoro model (~350 MB) to `~/.hds/kokoro`, and the first map downloads its border snapshots to `~/.hds/borders`. For uploads, put a Google OAuth "Desktop app" client with the YouTube Data API v3 enabled in `client_secret.json`.

## Time and cost

- **Rendering:** about 2x real time on 4 cores here (21 s of film in 39 s). The skill's guide is 10-15 min per 90 s on a laptop, so a 20-minute film takes roughly 1-3 hours. Start with 15-20 minute films.
- **Claude:** research, script, fact-check, shot plan and one image check per painting come to roughly $2-6 per 20-minute film on Opus 5.5.
- **Everything else is free:** voice, music, maps and public-domain art.

## Classic pipeline

The earlier slideshow pipeline (ElevenLabs voice, flat maps, Ken Burns stills) is still available as `classic-script`, `classic-build` and `classic-make`.

## Tests

```bash
python -m pytest -q    # includes engine stills, timing, credits, and mocked art picking
```
