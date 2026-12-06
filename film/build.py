"""Build a finished video from a scene script.

    python -m film.build films/nvda-2026-12

The folder needs script.json (scenes: narration + visual) and any data files the
visuals reference. Output goes to <folder>/out/: video.mp4, subtitles.srt,
thumbnail.png, description.txt and factcheck.txt.

Steps: fact-check numbers -> voiceover per scene (Kokoro, local) -> render frames
per scene in parallel -> join clips -> add the narration track.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import re
import subprocess
import sys
import wave
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from num2words import num2words

from . import engine

MODEL = "/home/user/models/kokoro-v1.0.onnx"
VOICES = "/home/user/models/voices-v1.0.bin"
SR = 24000
PAD_AFTER = 0.45  # silence after each scene's narration


# ---------------------------------------------------------------- narration text -> speakable text
def _n(x: str) -> str:
    v = float(x.replace(",", ""))
    s = num2words(int(v)) if v == int(v) and "." not in x else num2words(v)
    return s.replace(" and ", " ")


def speakable(text: str) -> str:
    t = text
    t = t.replace("12b-25", "twelve b twenty-five").replace("—", ", ").replace("–", "-")
    t = re.sub(r"\$(\d[\d,]*(?:\.\d+)?)\s*(billion|trillion|million)", lambda m: f"{_n(m[1])} {m[2]} dollars", t)
    t = re.sub(r"\$(\d[\d,]*)\.(\d\d)\b", lambda m: f"{_n(m[1])} dollars and {_n(m[2])} cents", t)
    t = re.sub(r"\$(\d[\d,]*)", lambda m: f"{_n(m[1])} dollars", t)
    t = re.sub(r"(\d+(?:\.\d+)?)%", lambda m: f"{_n(m[1])} percent", t)
    t = re.sub(r"\b(19\d\d|20\d\d)\b", lambda m: num2words(int(m[1]), to="year"), t)
    t = re.sub(r"\b(\d+)(st|nd|rd|th)\b", lambda m: num2words(int(m[1]), to="ordinal"), t)
    t = re.sub(r"\d[\d,]*(?:\.\d+)?", lambda m: _n(m[0]), t)
    return t


# ---------------------------------------------------------------- fact check
def allowed_numbers(folder: Path) -> set[str]:
    """Every number that appears in the fact sheet / DCF, in the roundings a script might use."""
    vals: list[float] = []

    def walk(o):
        if isinstance(o, bool):
            return
        if isinstance(o, (int, float)):
            vals.append(float(o))
        elif isinstance(o, dict):
            for v in o.values():
                walk(v)
        elif isinstance(o, list):
            for v in o:
                walk(v)
        elif isinstance(o, str):
            for m in re.findall(r"\d[\d,]*\.?\d*", o):
                try:
                    vals.append(float(m.replace(",", "").rstrip(".")))
                except ValueError:
                    pass

    for name in ("facts.json", "dcf.json"):
        p = folder / name
        if p.exists():
            walk(json.loads(p.read_text()))
    out = set()
    for v in vals:
        for x in (v, v * 100):  # ratios stored as 0.18 appear as 18%
            for nd in (0, 1, 2):
                out.add(f"{round(x, nd):.{nd}f}")
            if abs(x) >= 1000:  # $2,420B -> $2.4 trillion
                out.add(f"{x / 1000:.1f}")
    return out


def factcheck(script: dict, folder: Path) -> list[str]:
    ok = allowed_numbers(folder) | {str(x) for x in script.get("allowed_numbers", [])}
    problems = []
    for i, sc in enumerate(script["scenes"], 1):
        for m in re.findall(r"\d[\d,]*(?:\.\d+)?", sc["say"]):
            num = m.replace(",", "")
            if re.fullmatch(r"(19|20)\d\d", num) or num in ok:
                continue
            try:
                f = float(num)
            except ValueError:
                continue
            if any(f"{f:.{nd}f}" in ok for nd in (0, 1, 2)):
                continue
            problems.append(f"scene {i}: '{m}' is not in the fact sheet or DCF  ->  {sc['say'][:90]}...")
    return problems


# ---------------------------------------------------------------- voiceover
def tts_scene(text: str, voice: str, speed: float, cache: Path) -> Path:
    key = hashlib.sha1(f"{voice}|{speed}|{text}".encode()).hexdigest()[:16]
    out = cache / f"{key}.wav"
    if out.exists():
        return out
    from kokoro_onnx import Kokoro
    global _KOKORO
    try:
        k = _KOKORO
    except NameError:
        k = _KOKORO = Kokoro(MODEL, VOICES)
    samples, sr = k.create(speakable(text), voice=voice, speed=speed, lang="en-us")
    assert sr == SR
    _write_wav(out, samples)
    return out


def _write_wav(path: Path, samples: np.ndarray) -> None:
    pcm = (np.clip(samples, -1, 1) * 32767).astype(np.int16)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())


def _read_wav(path: Path) -> np.ndarray:
    with wave.open(str(path)) as w:
        return np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16)


# ---------------------------------------------------------------- video
def render_clip(args) -> str:
    spec, frames, data, out = args
    dur = frames / engine.FPS
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s",
           f"{engine.W}x{engine.H}", "-r", str(engine.FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast",
           "-crf", "20", "-pix_fmt", "yuv420p", "-threads", "1", out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(frames):
        p.stdin.write(engine.render_frame(spec, i / engine.FPS, dur, data).tobytes())
    p.stdin.close()
    if p.wait() != 0:
        raise RuntimeError(f"ffmpeg failed for {out}")
    return out


def srt_time(s: float) -> str:
    ms = int(round(s * 1000))
    return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"


def build(folder: Path, only_check: bool = False, preview: int | None = None) -> None:
    script = json.loads((folder / "script.json").read_text())
    out = folder / "out"
    cache = folder / ".tts"
    out.mkdir(exist_ok=True)
    cache.mkdir(exist_ok=True)

    problems = factcheck(script, folder)
    (out / "factcheck.txt").write_text("\n".join(problems) or "All numbers in the narration match the fact sheet/DCF.\n")
    print(f"Fact check: {len(problems)} number(s) to review" + ("".join(f'\n  {p}' for p in problems)))
    if only_check:
        return

    scenes = script["scenes"][:preview] if preview else script["scenes"]
    voice, speed = script.get("voice", "am_michael"), script.get("speed", 1.0)
    data = {k: json.loads((folder / v).read_text()) for k, v in script.get("data", {}).items()}

    print("Voiceover...")
    audio, frames_per_scene = [], []
    for i, sc in enumerate(scenes, 1):
        wav = _read_wav(tts_scene(sc["say"], voice, speed, cache))
        dur = len(wav) / SR + PAD_AFTER + sc.get("hold", 0)
        frames = math.ceil(dur * engine.FPS)
        total = int(frames / engine.FPS * SR)
        audio.append(np.concatenate([wav, np.zeros(total - len(wav), dtype=np.int16)]))
        frames_per_scene.append(frames)
        print(f"  {i:>2}/{len(scenes)} {frames / engine.FPS:5.1f}s  {sc['say'][:60]}")
    full = np.concatenate(audio)
    with wave.open(str(out / "narration.wav"), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(full.tobytes())

    print("Rendering...")
    clipdir = out / "clips"
    clipdir.mkdir(exist_ok=True)
    jobs = []
    for i, (sc, fr) in enumerate(zip(scenes, frames_per_scene)):
        spec = dict(sc["visual"], chapter=sc.get("chapter_label", sc["visual"].get("chapter")),
                    source=sc["visual"].get("source"))
        spec["_fade_in"] = i == 0
        spec["_fade_out"] = i == len(scenes) - 1
        jobs.append((spec, fr, data, str(clipdir / f"{i:03d}.mp4")))
    with ProcessPoolExecutor(max_workers=4) as ex:
        for k, done in enumerate(ex.map(render_clip, jobs), 1):
            if k % 5 == 0 or k == len(jobs):
                print(f"  {k}/{len(jobs)} clips")

    (clipdir / "list.txt").write_text("".join(f"file '{Path(j[3]).name}'\n" for j in jobs))
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(clipdir / "list.txt"),
                    "-i", str(out / "narration.wav"), "-c:v", "copy", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
                    "-shortest", "-movflags", "+faststart", str(out / "video.mp4")], check=True)

    # subtitles: split each scene's narration by sentence, time by length
    lines, t0 = [], 0.0
    for sc, fr in zip(scenes, frames_per_scene):
        speak = (fr / engine.FPS) - PAD_AFTER - sc.get("hold", 0)
        sents = [s for s in re.split(r"(?<=[.!?])\s+", sc["say"].strip()) if s]
        total = sum(len(s) for s in sents)
        t = t0
        for s in sents:
            d = speak * len(s) / total
            lines.append((t, t + d, s))
            t += d
        t0 += fr / engine.FPS
    (out / "subtitles.srt").write_text(
        "".join(f"{i}\n{srt_time(a)} --> {srt_time(b)}\n{s}\n\n" for i, (a, b, s) in enumerate(lines, 1)))

    # description with chapters
    chapters, t0 = [], 0.0
    for sc, fr in zip(scenes, frames_per_scene):
        if sc.get("chapter"):
            m, s = divmod(int(t0), 60)
            chapters.append(f"{m}:{s:02d} {sc['chapter']}")
        t0 += fr / engine.FPS
    desc = script.get("description", "").strip() + "\n\nChapters\n" + "\n".join(chapters) + "\n\n" + \
        script.get("description_footer", "").strip() + "\n"
    (out / "description.txt").write_text(desc)

    th = script.get("thumbnail")
    if th:
        rows = data[th["series"]]["rows"]
        series = [r[1] for r in rows if r[0] >= th.get("from", "")]
        engine.thumbnail([tuple(x) for x in th["lines"]], series, th["badge"], str(out / "thumbnail.png"))
    print(f"\nDone: {out / 'video.mp4'}  ({t0 / 60:.1f} min)")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="film.build")
    ap.add_argument("folder")
    ap.add_argument("--check", action="store_true", help="only run the fact check")
    ap.add_argument("--preview", type=int, help="build only the first N scenes")
    args = ap.parse_args(argv)
    build(Path(args.folder), args.check, args.preview)
    return 0


if __name__ == "__main__":
    sys.exit(main())
