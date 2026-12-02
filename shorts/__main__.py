"""Command line entry point.

  python -m shorts render scripts/umbrella.json        # one video
  python -m shorts render scripts/*.json               # many videos
  python -m shorts preview scripts/umbrella.json       # contact sheet PNG, fast
  python -m shorts write "the stapler"                 # new script via Claude
  python -m shorts next                                # next topic: write (if needed) + render
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

from .config import OUTPUT_DIR, ROOT, SCRIPTS_DIR, TOPICS_FILE

RENDERED_LOG = ROOT / "rendered.txt"  # slugs already rendered (survives CI runs)
from .script import Script


def _voice(args):
    from .tts import Voice
    return Voice(engine=args.engine, voice=args.voice, speed=args.speed)


def _save_meta(script: Script, mp4: Path):
    meta = {"title": script.title, "description": script.description + "\n\n" + " ".join(script.hashtags)}
    mp4.with_suffix(".txt").write_text(f"{meta['title']}\n\n{meta['description']}\n")


def cmd_render(args):
    from .render import render
    voice = _voice(args)
    for path in args.scripts:
        script = Script.load(Path(path))
        out = Path(args.out) if args.out and len(args.scripts) == 1 else OUTPUT_DIR / f"{script.slug}.mp4"
        print(f"== {script.title}")
        render(script, out, voice=voice)
        _save_meta(script, out)


def cmd_preview(args):
    from .render import render
    voice = _voice(args)
    for path in args.scripts:
        script = Script.load(Path(path))
        render(script, OUTPUT_DIR / f"{script.slug}_preview.png", voice=voice, preview=True)


def _write(topic: str) -> Path:
    from .writer import write_script
    script = write_script(topic)
    path = SCRIPTS_DIR / f"{script.slug}.json"
    path.write_text(json.dumps(script.to_dict(), ensure_ascii=False, indent=2) + "\n")
    print(f"Wrote {path} ({script.word_count()} words, {len(script.scenes)} scenes)")
    return path


def cmd_write(args):
    for topic in args.topics:
        _write(topic)


def _topics() -> list[str]:
    if not TOPICS_FILE.exists():
        return []
    return [t.strip() for t in TOPICS_FILE.read_text().splitlines() if t.strip() and not t.startswith("#")]


def cmd_next(args):
    """Render the next Short that doesn't have a video yet.

    Order: existing scripts without a video first, then topics.txt (written with Claude).
    """
    from .render import render
    done = {p.stem for p in OUTPUT_DIR.glob("*.mp4")}
    if RENDERED_LOG.exists():
        done |= {l.strip() for l in RENDERED_LOG.read_text().splitlines() if l.strip()}
    path = next((p for p in sorted(SCRIPTS_DIR.glob("*.json")) if Script.load(p).slug not in done), None)
    if path is None:
        have = {p.stem for p in SCRIPTS_DIR.glob("*.json")}
        todo = [t for t in _topics() if Script(t, "", []).slug not in have]
        if not todo:
            sys.exit("Nothing left: add topics to topics.txt")
        if not (os.environ.get("ANTHROPIC_API_KEY") or os.environ.get("ANTHROPIC_AUTH_TOKEN")):
            sys.exit(f"All scripts rendered. Next topic is {todo[0]!r} but no ANTHROPIC_API_KEY is set to write it.")
        path = _write(todo[0])
    script = Script.load(path)
    out = OUTPUT_DIR / f"{script.slug}.mp4"
    print(f"== {script.title}")
    render(script, out, voice=_voice(args))
    _save_meta(script, out)
    with RENDERED_LOG.open("a") as f:
        f.write(script.slug + "\n")
    print(out)


def main():
    ap = argparse.ArgumentParser(prog="python -m shorts")
    ap.add_argument("--engine", default="auto", choices=["auto", "kokoro", "piper", "espeak"])
    ap.add_argument("--voice", default="am_michael", help="Kokoro voice, e.g. am_michael, am_adam, af_heart, bm_george")
    ap.add_argument("--speed", type=float, default=1.1)
    sub = ap.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("render"); p.add_argument("scripts", nargs="+"); p.add_argument("-o", "--out")
    p.set_defaults(fn=cmd_render)
    p = sub.add_parser("preview"); p.add_argument("scripts", nargs="+"); p.set_defaults(fn=cmd_preview)
    p = sub.add_parser("write"); p.add_argument("topics", nargs="+"); p.set_defaults(fn=cmd_write)
    p = sub.add_parser("next"); p.set_defaults(fn=cmd_next)

    args = ap.parse_args()
    args.fn(args)


if __name__ == "__main__":
    main()
