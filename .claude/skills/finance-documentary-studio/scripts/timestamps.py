"""Word timings for a voiceover: python3 scripts/timestamps.py vo.wav words.json [--lang de]
Writes [[start, end, word], ...] and prints the text with times so shots can be cut on stressed words.
--lang: the narration language (default: en, or the FDS_LANG environment variable). English uses the small English
model; any other language (de for German films) uses the multilingual small model (~480 MB, downloaded once)."""
import sys, os, json, shutil, subprocess, argparse, numpy as np
ap = argparse.ArgumentParser(); ap.add_argument('src'); ap.add_argument('out')
ap.add_argument('--lang', default=os.environ.get('FDS_LANG', 'en')); ap.add_argument('--model', default=None, help='override the whisper model (e.g. medium for a harder recording)')
a = ap.parse_args(); lang = a.lang.lower()[:2]
_B = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'bin')
FF = shutil.which('ffmpeg') or next((os.path.join(_B, n) for n in ('ffmpeg', 'ffmpeg.exe') if os.path.exists(os.path.join(_B, n))), 'ffmpeg')
from faster_whisper import WhisperModel
pcm = subprocess.run([FF, '-loglevel', 'error', '-i', a.src, '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'], capture_output=True, check=True).stdout
x = np.frombuffer(pcm, np.float32)
m = WhisperModel(a.model or ('small.en' if lang == 'en' else 'small'), device='cpu', compute_type='int8')
segs, _ = m.transcribe(x, word_timestamps=True, vad_filter=False, **({} if lang == 'en' and not a.model else {'language': lang}))
w = [[round(t.start, 2), round(t.end, 2), t.word.strip()] for s in segs for t in s.words]
json.dump(w, open(a.out, 'w', encoding='utf-8'), ensure_ascii=False); print(f'duration {len(x) / 16000:.2f}s, {len(w)} words ({lang})')
line = ''
for s_, e_, t in w:
    line += f'{s_:.2f}:{t} '
    if t.endswith(('.', '?', '!')): print(line); line = ''
if line: print(line)
