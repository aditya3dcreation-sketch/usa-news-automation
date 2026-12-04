"""Assembles the final video: Ken Burns clips + narration + chapter cards + music."""

from __future__ import annotations

import json
import os
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from .config import Config
from .media import run_ffmpeg

SAMPLE_RATE = 44100
SCENE_PAD = 0.35   # breath between scenes, seconds
CARD_SECONDS = 3.0

# (zoom start, zoom end, pan x start, pan x end) - pan is 0..1 across the spare width
MOTIONS = [
    (1.00, 1.10, 0.5, 0.5),   # slow push in
    (1.10, 1.00, 0.5, 0.5),   # slow pull out
    (1.08, 1.08, 0.0, 1.0),   # pan left -> right
    (1.08, 1.08, 1.0, 0.0),   # pan right -> left
]


def build_timeline(cfg: Config, script: dict, durations: dict[str, float], visuals_dir: Path,
                   audio_dir: Path) -> list[dict]:
    timeline, t, chapter_no = [], 0.0, 0
    for section in script["sections"]:
        if section["kind"] == "chapter":
            chapter_no += 1
            frames = round(CARD_SECONDS * cfg.fps)
            timeline.append({
                "kind": "card", "id": f"card-{chapter_no:02d}", "section": section["title"],
                "section_kind": section["kind"], "start": t, "frames": frames,
                "duration": frames / cfg.fps, "image": str(visuals_dir / f"card-{chapter_no:02d}.jpg"),
                "audio": None, "text": "",
            })
            t += frames / cfg.fps
        for scene in section["scenes"]:
            frames = round((durations[scene["id"]] + SCENE_PAD) * cfg.fps)
            timeline.append({
                "kind": "scene", "id": scene["id"], "section": section["title"],
                "section_kind": section["kind"], "start": t, "frames": frames,
                "duration": frames / cfg.fps, "image": str(visuals_dir / f"{scene['id']}.jpg"),
                "audio": str(audio_dir / f"{scene['id']}.mp3"), "text": scene["narration"],
            })
            t += frames / cfg.fps
    return timeline


def _video_clip(cfg: Config, item: dict, index: int, out: Path) -> None:
    z0, z1, x0, x1 = MOTIONS[index % len(MOTIONS)] if item["kind"] == "scene" else (1.0, 1.04, 0.5, 0.5)
    n = max(item["frames"] - 1, 1)
    zoom = f"{z0}+({z1 - z0})*on/{n}"
    pan_x = f"({x0}+({x1 - x0})*on/{n})*(iw-iw/zoom)"
    W, H = cfg.width, cfg.height
    vf = (
        f"scale={W * 2}:{H * 2}:force_original_aspect_ratio=increase,crop={W * 2}:{H * 2},"
        f"zoompan=z='{zoom}':x='{pan_x}':y='(ih-ih/zoom)/2':d={item['frames']}:s={W}x{H}:fps={cfg.fps},"
        f"format=yuv420p"
    )
    if item["kind"] == "scene":
        fade = min(0.25, item["duration"] / 4)
        vf += f",fade=t=in:st=0:d={fade:.2f}"
    run_ffmpeg([
        "-loop", "1", "-i", item["image"], "-vf", vf, "-frames:v", str(item["frames"]),
        "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-r", str(cfg.fps), "-an", str(out),
    ])


def _audio_segment(item: dict, out: Path) -> None:
    samples = round(item["duration"] * SAMPLE_RATE)
    if item["audio"]:
        inputs = ["-i", item["audio"]]
    else:
        inputs = ["-f", "lavfi", "-i", f"anullsrc=r={SAMPLE_RATE}:cl=stereo"]
    run_ffmpeg([
        *inputs, "-af", f"aresample={SAMPLE_RATE},apad,atrim=end_sample={samples}",
        "-ac", "2", "-ar", str(SAMPLE_RATE), "-c:a", "pcm_s16le", str(out),
    ])


def _concat(files: list[Path], list_path: Path, out: Path) -> None:
    list_path.write_text("".join(f"file '{f.resolve()}'\n" for f in files))
    run_ffmpeg(["-f", "concat", "-safe", "0", "-i", str(list_path), "-c", "copy", str(out)])


def render_video(cfg: Config, timeline: list[dict], build_dir: Path, out: Path, log=print) -> Path:
    clips_dir = build_dir / "clips"
    clips_dir.mkdir(parents=True, exist_ok=True)
    (build_dir / "timeline.json").write_text(json.dumps(timeline, indent=2))

    def work(args):
        i, item = args
        video = clips_dir / f"{i:04d}-{item['id']}.mp4"
        audio = clips_dir / f"{i:04d}-{item['id']}.wav"
        if not video.exists():
            tmp = video.with_suffix(".tmp.mp4")
            _video_clip(cfg, item, i, tmp)
            tmp.rename(video)
        if not audio.exists():
            tmp = audio.with_suffix(".tmp.wav")
            _audio_segment(item, tmp)
            tmp.rename(audio)
        return video, audio

    workers = max(1, (os.cpu_count() or 2) // 2)
    results = []
    with ThreadPoolExecutor(workers) as pool:
        for n, result in enumerate(pool.map(work, enumerate(timeline)), 1):
            results.append(result)
            if n % 10 == 0 or n == len(timeline):
                log(f"Rendered {n}/{len(timeline)} clips")

    video_track = build_dir / "video.mp4"
    narration = build_dir / "narration.wav"
    _concat([v for v, _ in results], build_dir / "video.txt", video_track)
    _concat([a for _, a in results], build_dir / "audio.txt", narration)

    log("Mixing audio and muxing final video")
    loudnorm = "loudnorm=I=-16:TP=-1.5:LRA=11"
    if cfg.background_music and Path(cfg.background_music).exists():
        audio_args = [
            "-stream_loop", "-1", "-i", cfg.background_music,
            "-filter_complex",
            f"[2:a]volume={cfg.music_volume},aresample={SAMPLE_RATE}[m];"
            f"[1:a][m]amix=inputs=2:duration=first:normalize=0,{loudnorm}[a]",
            "-map", "0:v", "-map", "[a]",
        ]
    else:
        audio_args = ["-filter_complex", f"[1:a]{loudnorm}[a]", "-map", "0:v", "-map", "[a]"]
    run_ffmpeg([
        "-i", str(video_track), "-i", str(narration), *audio_args,
        "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", str(SAMPLE_RATE),
        "-movflags", "+faststart", "-shortest", str(out),
    ])
    return out
