# Short-film animation engine

Code-drawn 2D doodle animations for motivational short films (no voiceover:
pictures + subtitles + music). Every character, prop and scene is drawn with code,
so characters always look the same and a new film is just a new script file.

## Render

Requirements: Node + Playwright with Chromium, `ffmpeg`, `python3` + `numpy`.

```bash
# full video -> out/test.mp4 (soundtrack is generated automatically)
NODE_PATH=$(npm root -g) node engine/render.js films/doomscrolling/test.js

# quick still frames for checking a layout -> out/test_2.png, out/test_15.png
NODE_PATH=$(npm root -g) node engine/render.js films/doomscrolling/test.js --still 2,15
```

## Layout

| Path | What |
|---|---|
| `engine/core.js` | palette, easing, glow, text, captions, scene sequencer |
| `engine/props.js` | room, bed, clock, window, phones, feed cards, hourglass meter, steal cable |
| `engine/characters.js` | hero (5 expressions) and the Feed (villain) |
| `engine/render.js` | renders a film in headless Chromium and encodes with ffmpeg |
| `tools/sound.py` | soundtrack: music bed with cuts (tape-stop, hard cut, muffled) + synthesized SFX (ping, swipe, heartbeat, riser, impact, ring, alarm, whoosh, shatter, crowd) |
| `films/<name>/` | one folder per film: script(s) + `SHOTLIST.md` |
| `channel/brand.js` | channel name, profile picture, banner, watermark, thumbnails (render: `node engine/brand.js`) |
| `channel/SETUP.md` | step-by-step YouTube channel setup guide |

## Making a new film
1. Write the beat sheet in `films/<name>/SHOTLIST.md`.
2. Copy `films/doomscrolling/test.js`, change scenes in `FILM.render`, the `CAPS` list and the
   `FILM.audio` cues (music sections + sound effects at exact times).
3. Check layouts with `--still`, then render the full video.

Fonts (SIL Open Font License, see `assets/fonts/`): Patrick Hand (subtitles), Titan One (titles), Caveat Brush (taglines).
