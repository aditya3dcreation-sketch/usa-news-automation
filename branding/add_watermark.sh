#!/usr/bin/env bash
# Stamp the @RPMPixels watermark on any vertical Short: ./add_watermark.sh in.mp4 out.mp4
# Scales the video to 1080x1920 (pads if not 9:16) and keeps the audio untouched.
set -euo pipefail
IN=$1; OUT=${2:-${1%.*}_rpm.mp4}
WM="$(dirname "$0")/watermark_1080x1920.png"
ffmpeg -hide_banner -loglevel error -y -i "$IN" -i "$WM" -filter_complex \
  "[0:v]scale=1080:1920:force_original_aspect_ratio=decrease,pad=1080:1920:(ow-iw)/2:(oh-ih)/2:color=black,setsar=1[v];[v][1:v]overlay=0:0,format=yuv420p" \
  -c:v libx264 -preset slow -crf 16 -c:a copy -movflags +faststart "$OUT"
echo "wrote $OUT"
