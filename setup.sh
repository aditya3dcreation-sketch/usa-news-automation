#!/usr/bin/env bash
# One-time setup: system packages, Python packages, and the free voice models (~470 MB).
set -euo pipefail
cd "$(dirname "$0")"

if command -v apt-get >/dev/null; then
  sudo_cmd=$([ "$(id -u)" = 0 ] && echo "" || echo sudo)
  $sudo_cmd apt-get update -q
  $sudo_cmd apt-get install -y -q ffmpeg espeak-ng fonts-noto-color-emoji fonts-inter libcairo2
elif command -v brew >/dev/null; then
  brew install ffmpeg espeak-ng cairo
fi

python3 -m pip install -r requirements.txt

mkdir -p voices
REL=https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0
[ -f voices/kokoro-v1.0.onnx ] || curl -L --fail -o voices/kokoro-v1.0.onnx "$REL/kokoro-v1.0.onnx"
[ -f voices/voices-v1.0.bin ]  || curl -L --fail -o voices/voices-v1.0.bin  "$REL/voices-v1.0.bin"
[ -f voices/en-us-ryan-high.onnx ] || curl -L --fail \
  https://github.com/rhasspy/piper/releases/download/v0.0.2/voice-en-us-ryan-high.tar.gz | tar xz -C voices
echo "Setup done. Try: python3 -m shorts render scripts/umbrella.json"
