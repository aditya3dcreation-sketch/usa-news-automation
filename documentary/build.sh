#!/usr/bin/env bash
# One-shot build: voice model -> Hindi voiceover -> 3D frames -> MP4 (output/us-elections-hindi-3d.mp4)
set -euo pipefail
cd "$(dirname "$0")"
V=voices/hi_IN-pratham-medium
if [ ! -f "$V.onnx" ]; then
  mkdir -p voices
  B=https://huggingface.co/rhasspy/piper-voices/resolve/main/hi/hi_IN/pratham/medium/hi_IN-pratham-medium
  curl -sSL -o "$V.onnx" "$B.onnx"; curl -sSL -o "$V.onnx.json" "$B.onnx.json"
fi
[ -d node_modules ] || npm install
python3 -m piper --help >/dev/null 2>&1 || pip install piper-tts
python3 synth.py
node render.mjs
