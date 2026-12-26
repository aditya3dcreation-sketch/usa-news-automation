# Video generation

Whenever a video is generated for this project, use the toolchain below, unless the user asks for something else.
First run `bash video-tools/setup.sh`; it installs whatever is missing and prints versions.
Projects live in `~/video-machine` (or `$VIDEO_HOME`), not in this repo.

Work in this order:

1. **Piper**: generate the voiceover from the script. The default voice is English; for another language, download a matching voice.
2. **Auto-Editor**: cut the pauses in the voiceover, e.g. `auto-editor vo_raw.wav --margin 0.12s -o vo.wav`. Do this before captioning: cutting the finished video breaks its animation and length.
3. **Faster-Whisper**: get word timings from the cut audio with `python3 video-tools/transcribe.py vo.wav words.json` (for non-English, pass a multilingual model such as `small`). Compare the words with the script and correct names, spelling and punctuation in the captions.
4. **Hyperframes + GSAP**: build and render the video by default. Animate titles and captions with GSAP on a paused timeline, using a local copy of `gsap.min.js`. Run `npx hyperframes check` before `npx hyperframes render`.
5. **Remotion**: use it instead of Hyperframes when the video needs React components or data-driven templates, or when the user asks. Read the relevant Remotion Skills in `~/video-machine/remotion-project/.agents/skills` first.
6. **FFmpeg**: final conversion, resizing and checks (duration, resolution, audio present). Look at a few frames before delivering.

Send the user the finished file, and say so if any tool was skipped or failed.
