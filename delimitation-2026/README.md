# परिसीमन 2026 — Hindi documentary explainer

- `script_data.py` — Hindi narration + slide plan (edit facts/wording here)
- `template.html` — slide design (1920×1080), `render.js` — renders frames with Playwright
- `build.py` — Kokoro TTS (Hindi voice `hm_omega`) → frames → MP4, SRT, chapters, thumbnail

Build: `NODE_PATH=$(npm root -g) python3 build.py --model-dir <dir with kokoro-v1.0.onnx + voices-v1.0.bin>`
(pip install kokoro-onnx soundfile; models from github.com/thewh1teagle/kokoro-onnx releases)

Outputs in `output/` (MP4 is git-ignored).
