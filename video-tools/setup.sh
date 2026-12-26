#!/usr/bin/env bash
# Installs the video toolchain. Safe to re-run: finished steps are skipped.
# Projects and voices go in $VIDEO_HOME (default ~/video-machine), outside this repo.
set -euo pipefail
VIDEO_HOME="${VIDEO_HOME:-$HOME/video-machine}"
VOICE="${PIPER_VOICE:-en_US-lessac-medium}"
mkdir -p "$VIDEO_HOME/voices" "$VIDEO_HOME/hyperframes-video"
cd "$VIDEO_HOME"

if ! command -v ffmpeg >/dev/null; then
  if command -v brew >/dev/null; then brew install ffmpeg
  else
    SUDO=""; [ "$(id -u)" = 0 ] || SUDO=sudo
    $SUDO apt-get update -qq && $SUDO apt-get install -y ffmpeg
  fi
fi
command -v hyperframes >/dev/null || npm install -g hyperframes
[ -f remotion-project/package.json ] || npx --yes create-video@latest --yes --blank remotion-project </dev/null
[ -d remotion-project/.agents/skills ] || (cd remotion-project && npx --yes skills add remotion-dev/skills --yes </dev/null)
[ -d hyperframes-video/node_modules/gsap ] || (cd hyperframes-video && npm init -y >/dev/null && npm i gsap)
# av<17: faster-whisper 1.2.1 crashes on audio with av 19.1.0
python3 -m pip install -q piper-tts faster-whisper auto-editor "av<17"
[ -f "voices/$VOICE.onnx.json" ] || (cd voices && python3 -m piper.download_voices "$VOICE")

echo "--- versions"
ffmpeg -version | sed -n 1p
echo "hyperframes $(hyperframes --version)"
node -p "'remotion ' + require('$VIDEO_HOME/remotion-project/node_modules/remotion/package.json').version"
echo "remotion skills: $(find remotion-project/.agents/skills -name SKILL.md | wc -l)"
node -p "'gsap ' + require('$VIDEO_HOME/hyperframes-video/node_modules/gsap/package.json').version"
piper --version
python3 -c "import faster_whisper; print('faster-whisper', faster_whisper.__version__)"
echo "auto-editor $(auto-editor --version)"
