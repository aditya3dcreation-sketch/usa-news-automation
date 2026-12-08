# usa-news-automation

## 3D Hindi news documentary pipeline (`documentary/`)

This pipeline makes a 1080p, 30 fps 3D explainer video with a Hindi voiceover, subtitles and a news-style layout.

| Step | File | What it does |
|---|---|---|
| Script | `documentary/script.json` | Scenes, each with a headline, Hindi narration and a subtitle |
| Voice | `documentary/synth.py` | Piper neural TTS (`hi_IN-pratham`), one WAV per scene, writes `build/timeline.json` |
| 3D scenes | `documentary/scene.html` | Three.js scenes (globe, electoral-college hemicycle, bar chart, Capitol, timeline, ballot box) rendered at any time `t` |
| Render | `documentary/render.mjs` | Headless Chromium captures frames; ffmpeg adds voiceover and a generated music bed, then writes the MP4 |

```bash
cd documentary && ./build.sh        # -> output/us-elections-hindi-3d.mp4
node render.mjs --stills 5,20,40    # quick PNG previews in build/stills
node render.mjs --mux-only          # redo audio/MP4 without re-rendering frames
```

To make a new episode, edit `script.json` and add or adjust a scene in `scene.html` (each scene's `id` matches a key in `S`).

Requirements: Node 18+, Python 3, ffmpeg, Playwright with Chromium.
