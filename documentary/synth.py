"""Generate Hindi voiceover per scene with Piper TTS and write build/timeline.json."""
import json, subprocess, wave, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
BUILD = os.path.join(HERE, "build")
LEAD_IN = 0.5   # silence before each scene's narration (s)
TAIL = 0.6      # silence after each scene's narration (s)

def main():
    script = json.load(open(os.path.join(HERE, "script.json"), encoding="utf-8"))
    os.makedirs(BUILD, exist_ok=True)
    voice = os.path.join(HERE, script["voice"])
    t = 0.0
    timeline = []
    for i, sc in enumerate(script["scenes"]):
        wav = os.path.join(BUILD, f"vo_{i:02d}_{sc['id']}.wav")
        subprocess.run([sys.executable, "-m", "piper", "-m", voice, "-f", wav,
                        "--length-scale", "0.9", "--sentence-silence", "0.25"],
                       input=sc["narration"].encode("utf-8"), check=True,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        with wave.open(wav) as w:
            dur = w.getnframes() / w.getframerate()
        length = LEAD_IN + dur + TAIL
        timeline.append({**sc, "start": round(t, 3), "duration": round(length, 3),
                         "voStart": round(t + LEAD_IN, 3), "voDuration": round(dur, 3), "wav": wav})
        t += length
    out = {"title": script["title"], "total": round(t, 3), "scenes": timeline}
    json.dump(out, open(os.path.join(BUILD, "timeline.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=2)
    for s in timeline:
        print(f"{s['id']:10s} start {s['start']:6.2f}s  len {s['duration']:5.2f}s")
    print(f"TOTAL {t:.2f}s")

if __name__ == "__main__":
    main()
