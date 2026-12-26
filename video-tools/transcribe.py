"""Word timings for captions: python3 transcribe.py AUDIO_OR_VIDEO OUT.json [MODEL]"""
import json
import sys

from faster_whisper import WhisperModel

model = WhisperModel(sys.argv[3] if len(sys.argv) > 3 else "base.en", device="cpu", compute_type="int8")
segments, _ = model.transcribe(sys.argv[1], word_timestamps=True)
words = [
    {"text": w.word.strip(), "start": round(float(w.start), 2), "end": round(float(w.end), 2)}
    for s in segments
    for w in s.words
]
with open(sys.argv[2], "w") as f:
    json.dump(words, f, indent=1, ensure_ascii=False)
print(" ".join(w["text"] for w in words))
