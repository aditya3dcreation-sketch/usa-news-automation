#!/usr/bin/env bash
# Full build: frames -> audio (mastered to -14 LUFS) -> 1080x1920 MP4. Watermark is drawn by ui.overlay().
set -euo pipefail
cd "$(dirname "$0")"
WORK=${WORK:-$(mktemp -d)}
OUT=${1:-keyboard_switch_short.mp4}
python3 render.py "$WORK/frames"
python3 audio.py "$WORK/raw.wav"
ffmpeg -hide_banner -loglevel error -y -i "$WORK/raw.wav" -af "lowpass=f=9000,acompressor=threshold=-20dB:ratio=4:attack=1:release=60,volume=13.3dB,aresample=192000,alimiter=limit=0.48:attack=0.5:release=30:level=disabled,aresample=48000" "$WORK/master.wav"
ffmpeg -hide_banner -loglevel error -y -framerate 30 -i "$WORK/frames/f%04d.png" -i "$WORK/master.wav" \
  -vf "scale=1080:1920:flags=neighbor,format=yuv420p" -c:v libx264 -preset slow -crf 16 -tune animation -r 30 \
  -c:a aac -b:a 320k -ar 48000 -movflags +faststart -shortest "$OUT"
ffmpeg -hide_banner -i "$OUT" -af ebur128=peak=true -f null - 2>&1 | grep -E "^\s+(I:|Peak:)"
echo "wrote $OUT"
