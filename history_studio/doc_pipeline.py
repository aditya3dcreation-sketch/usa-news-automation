"""The skill's workflow end to end: script -> 60-90 s preview -> (approval) -> full film.

projects/<slug>/
    script.txt  sources.md  factcheck.md  kit.json      written by `script`, reviewed by you
    preview/    cold open + first chapter(s), rendered first
    film/       the full documentary, rendered after you approve the preview
Each of preview/ and film/ holds vo.wav, sentences.json, chapters.json, plan.json, media/,
episode.py, build/ (stills, shot renders, mix) and episode_final.mp4.
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

from .config import Config
from .doc_episode import write_stub
from .doc_plan import fetch_art, plan_shots, repair_borders, save_plan
from .doc_publish import build_kit, build_subtitles, build_thumbnail
from .narrator import narrate
from .skill import preview_cut


def _engine(folder: Path, *args: str, log=print) -> None:
    proc = subprocess.run([sys.executable, "episode.py", *args], cwd=folder, text=True, capture_output=True)
    out = (proc.stdout + proc.stderr).strip()
    if out:
        log("\n".join(out.splitlines()[-15:]))
    if proc.returncode != 0:
        raise RuntimeError(f"engine command failed: episode.py {' '.join(args)}")


def produce(cfg: Config, project: Path, part: str, narrator: str | None, jobs: int, render: bool, log=print) -> Path:
    topic = json.loads((project / "topic.json").read_text())
    kit = json.loads((project / "kit.json").read_text())
    sources_md = (project / "sources.md").read_text()
    script = (project / "script.txt").read_text()
    if part == "preview":
        script = preview_cut(script)
    folder = project / part
    folder.mkdir(parents=True, exist_ok=True)

    if not (folder / "script.txt").exists() or (folder / "script.txt").read_text() != script:
        (folder / "script.txt").write_text(script)
        for stale in ("vo.wav", "sentences.json", "plan.json"):
            (folder / stale).unlink(missing_ok=True)

    if not (folder / "vo.wav").exists():
        log("Narrating...")
        narrate(cfg, script, folder, provider=narrator, log=log)
    sentences = json.loads((folder / "sentences.json").read_text())
    duration = sentences[-1]["end"] + 1.2

    plan_path = folder / "plan.json"
    if not plan_path.exists():
        log("Planning shots...")
        plan = repair_borders(plan_shots(cfg, topic["topic"], script, sources_md), log=log)
        save_plan(plan_path, plan)
    plan = json.loads(plan_path.read_text())
    log("Finding art...")
    plan = fetch_art(cfg, plan, folder / "media", log=log)
    save_plan(plan_path, plan)

    write_stub(folder, kit["titles"][0])
    _engine(folder, "info", log=log)
    _engine(folder, "stills", log=log)
    log(f"Contact sheets: {folder / 'build' / 'stills'}")

    build_subtitles(folder)
    build_kit(folder, kit, plan, duration)
    build_thumbnail(folder, plan, kit["thumbnail_text"])

    if render:
        minutes = duration / 60
        log(f"Rendering {minutes:.1f} min of film with {jobs} processes. Rough guide from the skill: "
            f"90 s takes 10-15 min, so expect about {minutes * 8:.0f}-{minutes * 12:.0f} min on a similar machine.")
        _engine(folder, "all", str(jobs), log=log)
        log(f"Done: {folder / 'episode_final.mp4'}")
    return folder
