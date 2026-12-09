#!/usr/bin/env bash
# One-time setup: Hindi TTS voice (Piper, offline) + Python/Node deps.
set -euo pipefail
cd "$(dirname "$0")"
pip install piper-tts
command -v ffmpeg >/dev/null || { echo "ffmpeg install karo (apt install ffmpeg / brew install ffmpeg)"; exit 1; }
node -e "require('playwright')" 2>/dev/null || { npm i playwright && npx playwright install chromium; }
V=assets/voices/hi_IN-pratham-medium
BASE=https://huggingface.co/rhasspy/piper-voices/resolve/main/hi/hi_IN/pratham/medium/hi_IN-pratham-medium
[ -f $V.onnx ] || curl -L -o $V.onnx $BASE.onnx
[ -f $V.onnx.json ] || curl -L -o $V.onnx.json $BASE.onnx.json
echo "✅ setup done. Ab chalao: node build.mjs episodes/chai-tapri"
