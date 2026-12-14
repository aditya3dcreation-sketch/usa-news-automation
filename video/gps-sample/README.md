# GPS sample: 3D explainer pipeline

- `script.txt`: Hindi narration, one line per scene (TTS: Piper `hi_IN-rohan-medium`)
- `timing.json`: per-scene narration durations and lines
- `index.html`: Three.js scene with a deterministic `renderAt(t)` and an HTML overlay for labels and subtitles
- `render.js`: Playwright frame renderer (`node render.js full <outdir> <startFrame> <endFrame>`)

Serve this folder over HTTP with `three` and `@fontsource/{inter,noto-sans-devanagari}` installed in `node_modules`. Render the frames, then mux them with the narration mix using ffmpeg.
Output: `samples/gps-kaise-kaam-karta-hai.mp4`
