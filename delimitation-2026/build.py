# -*- coding: utf-8 -*-
"""Build the documentary: TTS -> frames -> MP4 + SRT + thumbnail.

Usage: python3 build.py [--model-dir DIR] [--voice hm_omega] [--out output]
Needs: kokoro-onnx, soundfile, numpy, ffmpeg, node + playwright.
"""
import argparse, json, os, subprocess, sys
import numpy as np
import soundfile as sf

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from script_data import SCENES, AS_OF  # noqa: E402

SR = 24000
GAP_SENT = 0.35      # pause after each sentence
GAP_SCENE = 0.9      # extra pause at end of a scene
LEAD_IN = 0.6


def ts(t):
    h, r = divmod(t, 3600); m, s = divmod(r, 60)
    return f"{int(h):02d}:{int(m):02d}:{int(s):02d},{int(round((s % 1) * 1000)) % 1000:03d}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model-dir", required=True)
    ap.add_argument("--voice", default="hm_omega")
    ap.add_argument("--speed", type=float, default=1.0)
    ap.add_argument("--out", default=os.path.join(HERE, "output"))
    a = ap.parse_args()
    out = a.out
    work = os.path.join(out, "work")
    os.makedirs(os.path.join(work, "wav"), exist_ok=True)

    # 1. flatten sentences
    items = []
    for si, sc in enumerate(SCENES):
        chapter = f"{sc['kicker']} · {sc['title']}"
        for pi, st in enumerate(sc["steps"]):
            for k, sent in enumerate(st["say"]):
                last_in_scene = pi == len(sc["steps"]) - 1 and k == len(st["say"]) - 1
                items.append(dict(scene=si, step=pi, text=sent, chapter=chapter, last=last_in_scene))

    # 2. TTS (cached by text)
    from kokoro_onnx import Kokoro
    tts = Kokoro(os.path.join(a.model_dir, "kokoro-v1.0.onnx"), os.path.join(a.model_dir, "voices-v1.0.bin"))
    import hashlib
    for i, it in enumerate(items):
        h = hashlib.md5(f"{a.voice}|{a.speed}|{it['text']}".encode()).hexdigest()[:12]
        p = os.path.join(work, "wav", f"{h}.wav")
        if not os.path.exists(p):
            samples, sr = tts.create(it["text"], voice=a.voice, speed=a.speed, lang="hi")
            assert sr == SR
            sf.write(p, samples, SR)
        it["wav"] = p
        it["dur"] = sf.info(p).duration
        print(f"tts {i+1}/{len(items)} {it['dur']:.1f}s", flush=True)

    # 3. timeline
    t = LEAD_IN
    for it in items:
        it["start"] = t
        it["end"] = t + it["dur"]
        t = it["end"] + GAP_SENT + (GAP_SCENE if it["last"] else 0)
    total = t + 1.0

    # audio track
    audio = np.zeros(int(total * SR) + SR, dtype=np.float32)
    for it in items:
        s, _ = sf.read(it["wav"], dtype="float32")
        i0 = int(it["start"] * SR)
        audio[i0:i0 + len(s)] += s
    peak = np.max(np.abs(audio)) or 1
    audio = audio / peak * 0.89
    sf.write(os.path.join(work, "narration.wav"), audio[: int(total * SR)], SR)

    # 4. frames
    frames = []
    for i, it in enumerate(items):
        st = SCENES[it["scene"]]["steps"][it["step"]]
        state = dict(show=st.get("show", 0), bshow=st.get("bshow", 0), res=st.get("res", False),
                     caption=it["text"], progress=it["start"] / total, chapter=it["chapter"], asof=AS_OF)
        frames.append(dict(name=f"f{i:04d}.png", scene=it["scene"], state=state))
    thumb_state = dict(show=3, caption="", thumb=True)
    frames.append(dict(name="thumb_full.png", scene=0, state=thumb_state))
    fj = os.path.join(work, "frames.json")
    json.dump(dict(scenes=SCENES, frames=frames), open(fj, "w", encoding="utf-8"), ensure_ascii=False)
    subprocess.run(["node", os.path.join(HERE, "render.js"), fj, os.path.join(work, "png")], check=True)

    # 5. video via concat demuxer (frame i shown from its start until next start)
    lst = os.path.join(work, "list.txt")
    with open(lst, "w") as f:
        for i, it in enumerate(items):
            t0 = 0 if i == 0 else it["start"]
            t1 = items[i + 1]["start"] if i + 1 < len(items) else total
            f.write(f"file 'png/f{i:04d}.png'\nduration {t1 - t0:.3f}\n")
        f.write(f"file 'png/f{len(items)-1:04d}.png'\n")
    mp4 = os.path.join(out, "parisiman_2026_documentary.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst,
                    "-i", os.path.join(work, "narration.wav"),
                    "-vf", "fps=30,format=yuv420p", "-c:v", "libx264", "-preset", "medium", "-crf", "20",
                    "-tune", "stillimage", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
                    "-shortest", "-movflags", "+faststart", mp4], check=True, cwd=work)

    # 6. SRT + chapters
    with open(os.path.join(out, "parisiman_2026_hindi.srt"), "w", encoding="utf-8") as f:
        for i, it in enumerate(items, 1):
            f.write(f"{i}\n{ts(it['start'])} --> {ts(it['end'])}\n{it['text']}\n\n")
    chapters, seen = [], set()
    for it in items:
        if it["scene"] not in seen:
            seen.add(it["scene"])
            s = 0 if not chapters else int(it["start"])
            chapters.append(f"{s // 60}:{s % 60:02d} {it['chapter']}")
    open(os.path.join(out, "chapters.txt"), "w", encoding="utf-8").write("\n".join(chapters) + "\n")

    # thumbnail 1280x720
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", os.path.join(work, "png", "thumb_full.png"),
                    "-vf", "scale=1280:720", os.path.join(out, "thumbnail.jpg")], check=True)
    print(f"done: {mp4}  duration {total/60:.1f} min, {len(items)} sentences")


if __name__ == "__main__":
    main()
