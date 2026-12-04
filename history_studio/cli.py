"""Command line entry point (Complete History Studio workflow).

    python -m history_studio ideas
    python -m history_studio script "The Entire History of Rome" --minutes 20   # research, script, fact-check
    python -m history_studio preview the-entire-history-of-rome                 # 60-90 s preview
    python -m history_studio approve the-entire-history-of-rome                 # after watching it
    python -m history_studio film the-entire-history-of-rome                    # the full documentary
    python -m history_studio upload the-entire-history-of-rome --publish-at 2026-12-10T15:00:00Z

The earlier slideshow pipeline is still available as classic-script / classic-build / classic-make.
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
    from .skill import reference

    done = sorted(p.name for p in cfg.projects_dir.glob("*") if p.is_dir()) if cfg.projects_dir.exists() else []
    schema = obj({"ideas": arr(obj({"title": STR, "hook": STR, "demand": STR, "free_images": STR,
                                    "sensitivity": STR, "minutes": STR}))})
    prompt = f"""Suggest {args.count} subjects for "The ENTIRE History of X" documentaries, following:

{reference('research')}

You cannot browse here, so `demand` must say "unverified" plus why the subject is likely in \
demand; never state view counts or search volumes. Already produced (avoid): {', '.join(done) or 'none'}."""
    result = generate_json("You are a YouTube strategist for history documentaries.", prompt, schema, effort="medium")
    for i, idea in enumerate(result["ideas"], 1):
        log(f"{i:2d}. {idea['title']}  ({idea['minutes']} min, sensitivity: {idea['sensitivity']})\n"
            f"    Cold open: {idea['hook']}\n    Demand: {idea['demand']}\n    Free images/maps: {idea['free_images']}")


def cmd_doc_script(cfg: Config, args) -> Path:
    from .doc_script import check_markdown, fact_check, research, script_stats, write
    from .script import slugify

    project = project_dir(cfg, slugify(args.topic))
    if (project / "script.txt").exists() and not args.force:
        log(f"{project}/script.txt already exists (use --force to rewrite)")
        return project
    project.mkdir(parents=True, exist_ok=True)
    (project / "topic.json").write_text(json.dumps({"topic": args.topic, "minutes": args.minutes}))
    log("Researching and building sources.md...")
    res = research(cfg, args.topic, args.minutes)
    (project / "sources.md").write_text(res["sources_md"])
    log("Writing the script...")
    kit = write(cfg, args.topic, args.minutes, res)
    (project / "script.txt").write_text(kit.pop("script"))
    (project / "kit.json").write_text(json.dumps(kit, indent=2, ensure_ascii=False))
    words, chapters, minutes = script_stats((project / "script.txt").read_text())
    log(f"Script: {words} words, {chapters} chapters, ~{minutes:.1f} min -> {project / 'script.txt'}")
    log("Fact-checking...")
    report = fact_check(cfg, (project / "script.txt").read_text(), res["sources_md"])
    (project / "factcheck.md").write_text(check_markdown(report))
    high = sum(1 for i in report["issues"] if i["severity"] == "high")
    log(f"Fact-check: {len(report['issues'])} issues ({high} high) -> {project / 'factcheck.md'}")
    log(f"Read script.txt and factcheck.md, edit script.txt, then run: preview {project.name}")
    return project


def cmd_preview(cfg: Config, args) -> None:
    from .doc_pipeline import produce

    produce(cfg, project_dir(cfg, args.slug), "preview", args.narrator, args.jobs, not args.stills_only, log=log)
    log(f"Watch the preview, then run: approve {args.slug}")


def cmd_approve(cfg: Config, args) -> None:
    project = project_dir(cfg, args.slug)
    if not (project / "preview" / "episode_final.mp4").exists():
        sys.exit("Render the preview first.")
    (project / "preview" / "APPROVED").write_text("approved\n")
    log(f"Preview approved. Next: film {args.slug}")


def cmd_film(cfg: Config, args) -> None:
    from .doc_pipeline import produce

    project = project_dir(cfg, args.slug)
    if not (project / "preview" / "APPROVED").exists() and not args.force:
        sys.exit("The full film is rendered only after the preview is approved (run `approve`, or pass --force).")
    produce(cfg, project, "film", args.narrator, args.jobs, not args.stills_only, log=log)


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

    project = project_dir(cfg, args.slug)
    folder = project / "film" if (project / "film" / "episode_final.mp4").exists() else project
    upload(cfg, folder, publish_at=args.publish_at, log=log)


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
    p.add_argument("--count", type=int, default=10)
    p.set_defaults(func=cmd_ideas)

    p = sub.add_parser("script", help="Research, write and fact-check a documentary script")
    p.add_argument("topic")
    p.add_argument("--minutes", type=int, required=True, help="Planned length of the film (2-40)")
    p.add_argument("--force", action="store_true")
    p.set_defaults(func=cmd_doc_script)

    for name, fn, helptext in (("preview", cmd_preview, "Render the 60-90 s preview"),
                               ("film", cmd_film, "Render the full film (after the preview is approved)")):
        p = sub.add_parser(name, help=helptext)
        p.add_argument("slug")
        p.add_argument("--narrator", choices=["kokoro", "elevenlabs", "silent"], help="Default: kokoro (free house narrator)")
        p.add_argument("--jobs", type=int, default=4, help="Parallel render processes")
        p.add_argument("--stills-only", action="store_true", help="Stop after the contact sheets")
        p.add_argument("--force", action="store_true")
        p.set_defaults(func=fn)

    p = sub.add_parser("approve", help="Mark the preview as approved")
    p.add_argument("slug")
    p.set_defaults(func=cmd_approve)

    p = sub.add_parser("upload", help="Upload the rendered film to YouTube")
    p.add_argument("slug")
    p.add_argument("--publish-at", help="RFC 3339 time to auto-publish, e.g. 2026-12-10T15:00:00Z")
    p.set_defaults(func=cmd_upload)

    # the earlier slideshow pipeline
    p = sub.add_parser("classic-script", help="(classic) write and fact-check a slideshow script")
    p.add_argument("topic")
    p.add_argument("--force", action="store_true")
    p.set_defaults(func=cmd_script)

    p = sub.add_parser("classic-build", help="(classic) voice, visuals, render")
    p.add_argument("slug")
    p.add_argument("--voice", choices=["elevenlabs", "espeak", "silent"])
    p.set_defaults(func=cmd_build)

    p = sub.add_parser("classic-make", help="(classic) script + build (+ upload)")
    p.add_argument("topic")
    p.add_argument("--force", action="store_true")
    p.add_argument("--yes", action="store_true")
    p.add_argument("--voice", choices=["elevenlabs", "espeak", "silent"])
    p.add_argument("--upload", action="store_true")
    p.add_argument("--publish-at")
    p.set_defaults(func=cmd_make)

    args = parser.parse_args(argv)
    cfg = load_config(args.config)
    args.func(cfg, args)


if __name__ == "__main__":
    main()
