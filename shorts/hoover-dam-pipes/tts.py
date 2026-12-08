"""Voice each line with Kokoro (local, offline) and write narration.wav + timings.json.

usage: python tts.py <kokoro.onnx> <voices.bin> <out_dir>
"""
import json
import sys

import numpy as np
import soundfile as sf
from kokoro_onnx import Kokoro

from script import LINES

VOICE = "am_michael"   # US English male
SPEED = 1.15
GAP = 0.14             # silence between lines, seconds
LEAD_IN = 0.15

model, voices, out = sys.argv[1:4]
k = Kokoro(model, voices)
sr = 24000
chunks = [np.zeros(int(LEAD_IN * sr), dtype=np.float32)]
t = LEAD_IN
timings = []
for line in LINES:
    audio, sr = k.create(line["say"], voice=VOICE, speed=SPEED, lang="en-us")
    audio = audio.astype(np.float32)
    # trim leading/trailing near-silence so captions line up
    idx = np.where(np.abs(audio) > 0.01)[0]
    if len(idx):
        audio = audio[max(0, idx[0] - 240): idx[-1] + 480]
    dur = len(audio) / sr
    timings.append(dict(start=t, end=t + dur, **line))
    chunks += [audio, np.zeros(int(GAP * sr), dtype=np.float32)]
    t += dur + GAP

wav = np.concatenate(chunks)
wav = wav / (np.abs(wav).max() + 1e-9) * 0.89
sf.write(f"{out}/narration.wav", wav, sr)
json.dump(dict(total=t + 0.4, lines=timings), open(f"{out}/timings.json", "w"), indent=1)
print(f"narration {t:.1f}s")
