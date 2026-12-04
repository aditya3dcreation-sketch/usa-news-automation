# Building the video

`build_video.py` turns this production package into the finished 1080×1920, 30 fps, 5:00 vertical video.

```bash
pip install kokoro-onnx soundfile numpy pillow      # plus ffmpeg with libass
mkdir -p models && cd models
for f in kokoro-v1.0.onnx voices-v1.0.bin; do
  curl -LO https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/$f
done
cd .. && python3 tools/build_video.py          # voice, music, cards, assemble
```

Output:
- `output/the_passenger_seat_animatic.mp4` while any shot is still a storyboard card.
- `output/the_passenger_seat_final.mp4` once all 37 shots have real clips.

## Replacing placeholders with real footage

| Drop in | Effect |
|---|---|
| `clips/shot01.mp4` … `clips/shot37.mp4` (or `.mov`) | Generate each clip from the matching prompt in `PRODUCTION_PACKAGE.md` (Section E). Each clip is scaled and cropped to 9:16, then trimmed to its exact slot, or held on its last frame if too short. |
| `audio/narration.wav` | A real voice-over (5:00, starting at 0:00) replaces the synthetic voice. Subtitles fall back to estimated timing, so nudge them in your editor. |
| `audio/music.wav` or `.mp3` | Licensed music replaces the synthesized placeholder bed. It is automatically ducked under the narration. |
| `audio/sfx.wav` or `.mp3` | A full-length 5:00 sound-effects stem gets mixed in. |

After adding files, re-run only what changed, for example `python3 tools/build_video.py assemble`.

The narration text and its timing windows are in `narration.json`, and the shot timing and descriptions are in `shots.json`. The `voice` step writes subtitles timed to the actual synthesized speech, at `build/subtitles.srt`. `../subtitles.srt` is a copy of that file.

Voice: `am_michael` (Kokoro, Apache-2.0). Pick a different one with `TTS_VOICE=am_adam`.
