#!/bin/bash
# Your Town's Dark Secret Studio setup (Claude runs this; the user never types commands)
set -e
cd "$(dirname "$0")"
PY=python3; command -v $PY >/dev/null || { echo "Python 3 is missing: https://www.python.org/downloads/"; exit 1; }
$PY -m pip install --quiet --upgrade skia-python numpy scipy soundfile pillow faster-whisper kokoro-onnx opencv-python-headless 2>/dev/null || \
$PY -m pip install --quiet --break-system-packages --upgrade skia-python numpy scipy soundfile pillow faster-whisper kokoro-onnx opencv-python-headless
command -v ffmpeg >/dev/null || echo "ffmpeg is missing: install it (Mac: download from evermeet.cx/ffmpeg, Windows: winget install ffmpeg)"
# the engine shares its voice model and map cache with Entire History Studio (same folder), so it downloads only once
K="$HOME/.entire-history-studio/kokoro"; mkdir -p "$K"
B=https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0
[ -f "$K/kokoro-v1.0.onnx" ] || curl -sL -o "$K/kokoro-v1.0.onnx" $B/kokoro-v1.0.onnx
[ -f "$K/voices-v1.0.bin" ] || curl -sL -o "$K/voices-v1.0.bin" $B/voices-v1.0.bin
C="$HOME/.entire-history-studio/cache"; mkdir -p "$C"
# optional: the satellite Earth for satmap.SatMap (the series' default map, usmap.case_map, needs no download)
if [ ! -f "$C/bm_world.jpg" ]; then
  echo "Downloading the satellite Earth (NASA Blue Marble, public domain, once)..."
  U=https://upload.wikimedia.org/wikipedia/commons
  for src in "$U/8/8f/Whole_world_-_land_and_oceans_12000.jpg" "$U/thumb/8/8f/Whole_world_-_land_and_oceans_12000.jpg/7680px-Whole_world_-_land_and_oceans_12000.jpg"; do
    curl -sL -A "TownsDarkSecretStudio/1.0 (free video skill)" -o "$C/bm_src.jpg" "$src"
    if $PY -c "import sys; sys.path.insert(0,'engine'); import satmap; satmap.prepare_imagery('$C/bm_src.jpg')" 2>/dev/null; then break; fi
  done
  rm -f "$C/bm_src.jpg"
  [ -f "$C/bm_world.jpg" ] || echo "Satellite map skipped (Wikimedia is busy). The case map still works; run setup.sh again later for satellite shots."
fi
$PY -c "import sys; sys.path.insert(0,'engine'); import history, toon, town, usmap; print('Your Town\'s Dark Secret Studio is ready.')"
