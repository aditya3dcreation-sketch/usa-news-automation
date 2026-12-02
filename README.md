# "How you invented ___" Shorts generator

Makes 30–40 second vertical (1080×1920) explainer Shorts in the **"How you invented the ___!"** format:

> **The problem** → **Try #1** → *nope* ❌ → **Try #2** → *nope* ❌ → **the real invention** ✅ → *"Congratulations. You just invented the umbrella."*

Everything runs **free and offline**:

| Piece | Tool |
|---|---|
| Voiceover | [Kokoro](https://github.com/thewh1teagle/kokoro-onnx) neural TTS (falls back to Piper, then espeak-ng) |
| Art | [Twemoji](https://github.com/jdecked/twemoji) vector emoji, animated (pop-in, bob, shake, stamp) |
| Captions | Bold word-by-word captions with the spoken word highlighted |
| Music + SFX | Generated in code (plucked arpeggio, pops, whooshes, buzzer, ding) — no licensing worries |
| Video | Pillow frames → ffmpeg (H.264, AAC, loudness-normalised for YouTube) |
| Scripts | Hand-written JSON in `scripts/`, or written by Claude from `topics.txt` (optional, needs an API key) |

## Setup

```bash
./setup.sh        # ffmpeg, espeak-ng, fonts, Python packages, ~470 MB of voice models
```

## Make videos

```bash
python3 -m shorts render scripts/umbrella.json      # -> output/umbrella.mp4 + output/umbrella.txt (title/description)
python3 -m shorts render scripts/*.json             # all of them
python3 -m shorts preview scripts/door.json         # fast contact sheet of every scene (PNG)
python3 -m shorts next                              # next video that hasn't been made yet
```

Voice options: `--voice am_michael` (default), `am_adam`, `am_eric`, `af_heart`, `af_bella`, `bm_george` (British)…
`--speed 1.1` (default), `--engine kokoro|piper|espeak`.

A 35 s Short renders in about 30 s on 4 CPU cores.

## Write new scripts with Claude (optional)

```bash
export ANTHROPIC_API_KEY=sk-ant-...
python3 -m shorts write "the stapler" "the zipper"   # -> scripts/stapler.json, scripts/zipper.json
```

`python -m shorts next` does this automatically: once every script in `scripts/` has been rendered it writes the
next topic from `topics.txt`. Always read a generated script before publishing — it's meant to be playful,
but it should not state wrong facts.

## Script format

```jsonc
{
  "object": "the umbrella",                       // header: "HOW YOU INVENTED THE UMBRELLA"
  "title": "How you invented the umbrella! ☔",   // YouTube title
  "description": "...", "hashtags": ["#shorts"],
  "scenes": [
    {"say": "It's raining. Again.", "props": ["🧍", "🌧️"], "tag": "The problem", "fx": "rain"},
    {"say": "It works! For about four seconds.", "props": ["🍃", "💨"], "result": "fail"},
    {"say": "Add a handle in the middle...", "props": ["☂️"], "result": "win"},
    {"say": "Congratulations. You just invented the umbrella.", "props": ["☂️", "😎"], "fx": "confetti", "outro": true}
  ]
}
```

- `props`: 1–4 emoji shown on stage (any emoji Twemoji has).
- `tag`: label pill (`Try #2`…). Fail/win scenes default to **NOPE.** / **IT WORKS!**
- `result`: `fail` (red scene, ❌ stamp, buzzer) or `win` (green scene, ✅ stamp, ding).
- `fx`: `rain`, `snow`, `wind`, `sparkle`, `confetti`, `heat`, `night`, or `none`.

## Daily automation (GitHub Actions)

`.github/workflows/daily-short.yml` runs every day (or on demand from the Actions tab): it renders the next Short,
uploads the MP4 + title/description as a build artifact, and commits `rendered.txt` so the next run moves on.
Add an `ANTHROPIC_API_KEY` repository secret if you want it to keep writing new scripts from `topics.txt`
after the hand-written ones run out.

## Make it yours

Channel branding lives in `shorts/config.py` (`CHANNEL_NAME`, `CTA_TEXT`, colour palette). The format is inspired by
"how you invented" explainer Shorts; keep your own name, look and voice rather than copying another channel's.

Emoji art: Twemoji by Twitter/X and contributors, [CC-BY 4.0](https://creativecommons.org/licenses/by/4.0/) —
credit it in your channel description (e.g. "Emoji graphics: Twemoji, CC-BY 4.0").
