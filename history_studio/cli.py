"""Command line entry point.

    python -m history_studio ideas
    python -m history_studio script "The Entire History of Portugal"
    python -m history_studio build the-entire-history-of-portugal
    python -m history_studio upload the-entire-history-of-portugal --publish-at 2026-12-10T15:00:00Z
    python -m history_studio make "The Entire History of Portugal" --yes
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .config import Config, load_config


def log(msg: str) -> None:
    print(msg, flush=True)


def project_dir(cfg: Config, slug: str) -> Path:
    return cfg.projects_dir / slug


def cmd_ideas(cfg: Config, args) -> None:
    from .llm import STR, arr, generate_json, obj

    done = sorted(p.name for p in cfg.projects_dir.glob("*") if p.is_dir()) if cfg.projects_dir.exists() else []
    schema = obj({"ideas": arr(obj({"topic": STR, "pillar": STR, "why": STR}))})
    prompt = f"""Suggest {args.count} topics for the next long-form documentaries of an English \
history YouTube channel. Pillars that perform best in this niche, in order:
1. "The Entire History of <well-known country, empire or civilization>" (highest views)
2. "<Mythology> Explained"
3. "Why <A> got rich while <B> stayed poor" / "Why <A> and <B> became enemies" (use sparingly)
Favour subjects with large search interest and broad international appeal. \
Already produced (avoid): {', '.join(done) or 'none'}.
For each idea give the topic phrased as the working title, its pillar, and one sentence on why it will perform."""
    result = generate_json("You are a YouTube strategist for history documentaries.", prompt, schema, effort="medium")
    for i, idea in enumerate(result["ideas"], 1):
        log(f"{i:2d}. [{idea['pillar']}] {idea['topic']}\n    {idea['why']}")


def cmd_script(cfg: Config, args) -> Path:
    from .script import (factcheck_to_markdown, fact_check, save_script, slugify, word_count,
                         write_script)

    project = project_dir(cfg, slugify(args.topic))
    if (project / "script.json").exists() and not args.force:
        log(f"{project}/script.json already exists (use --force to rewrite)")
        return project
    script = write_script(cfg, args.topic, log=log)
    save_script(project, script)
    words = word_count(script)
    log(f"Script: {words} words (~{words / cfg.words_per_minute:.0f} min) -> {project / 'script.md'}")

    log("Fact-checking...")
    report = fact_check(cfg, script)
    (project / "factcheck.json").write_text(json.dumps(report, indent=2, ensure_ascii=False))
    (project / "factcheck.md").write_text(factcheck_to_markdown(report))
    high = sum(1 for i in report["issues"] if i["severity"] == "high")
    log(f"Fact-check: {len(report['issues'])} issues ({high} high) -> {project / 'factcheck.md'}")
    log("Review factcheck.md, edit narration in script.json, then run `build`.")
    return project


def cmd_build(cfg: Config, args) -> Path:
    from .publish_assets import build_metadata, build_srt, build_thumbnail
    from .render import build_timeline, render_video
    from .script import load_script
    from .visuals import build_visuals
    from .voice import synthesize_all

    project = project_dir(cfg, args.slug)
    if args.voice:
        cfg.voice_provider = args.voice
    script = load_script(project)

    audio_dir, visuals_dir, build_dir = project / "audio", project / "visuals", project / "build"
    durations = synthesize_all(cfg, script, audio_dir, log=log)
    credits = build_visuals(cfg, script, visuals_dir, log=log)
    timeline = build_timeline(cfg, script, durations, visuals_dir, audio_dir)

    final = render_video(cfg, timeline, build_dir, project / "final.mp4", log=log)
    (project / "subtitles.srt").write_text(build_srt(timeline, durations))
    meta = build_metadata(cfg, script, timeline, credits)
    (project / "metadata.json").write_text(json.dumps(meta, indent=2, ensure_ascii=False))
    if meta["pinned_comment"]:
        (project / "pinned_comment.txt").write_text(meta["pinned_comment"])
    credit_ids = set(json.loads((visuals_dir / "credits.json").read_text())) if (visuals_dir / "credits.json").exists() else set()
    build_thumbnail(cfg, script, visuals_dir, credit_ids, project / "thumbnail.jpg")
    log(f"Done: {final} ({meta['duration_seconds'] / 60:.1f} min)\nTitle: {meta['title']}")
    return project


def cmd_upload(cfg: Config, args) -> None:
    from .upload import upload

    upload(cfg, project_dir(cfg, args.slug), publish_at=args.publish_at, log=log)


def cmd_make(cfg: Config, args) -> None:
    project = cmd_script(cfg, args)
    report = json.loads((project / "factcheck.json").read_text())
    high = [i for i in report["issues"] if i["severity"] == "high"]
    if high and not args.yes:
        log(f"Stopping: {len(high)} high-severity fact-check issues. Fix them, then run `build {project.name}`.")
        sys.exit(2)
    args.slug = project.name
    cmd_build(cfg, args)
    if args.upload:
        cmd_upload(cfg, args)


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(prog="history_studio", description="Long-form history documentary pipeline")
    parser.add_argument("--config", type=Path, help="Path to config.yaml")
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("ideas", help="Suggest next video topics")
    p.add_argument("--count", type=int, default=15)
    p.set_defaults(func=cmd_ideas)

    p = sub.add_parser("script", help="Write and fact-check a script")
    p.add_argument("topic")
    p.add_argument("--force", action="store_true")
    p.set_defaults(func=cmd_script)

    p = sub.add_parser("build", help="Voice, visuals, render, subtitles, metadata, thumbnail")
    p.add_argument("slug")
    p.add_argument("--voice", choices=["elevenlabs", "espeak", "silent"], help="Override voice_provider")
    p.set_defaults(func=cmd_build)

    p = sub.add_parser("upload", help="Upload a built project to YouTube")
    p.add_argument("slug")
    p.add_argument("--publish-at", help="RFC 3339 time to auto-publish, e.g. 2026-12-10T15:00:00Z")
    p.set_defaults(func=cmd_upload)

    p = sub.add_parser("make", help="script + build (+ upload) in one go")
    p.add_argument("topic")
    p.add_argument("--force", action="store_true")
    p.add_argument("--yes", action="store_true", help="Continue even with high-severity fact-check issues")
    p.add_argument("--voice", choices=["elevenlabs", "espeak", "silent"])
    p.add_argument("--upload", action="store_true")
    p.add_argument("--publish-at")
    p.set_defaults(func=cmd_make)

    args = parser.parse_args(argv)
    cfg = load_config(args.config)
    args.func(cfg, args)


if __name__ == "__main__":
    main()
