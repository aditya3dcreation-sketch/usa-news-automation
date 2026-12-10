"""US States/Cities ranking video generator.

Examples:
  python main.py --list
  python main.py --topic highest_rent_cities
  python main.py --topic oldest_states --short
  python main.py --next --upload            # next unpublished topic, uploaded as private
  python main.py --topic richest_cities --demo --silent-ok   # offline preview, fake numbers
"""
from __future__ import annotations

import argparse
import json
import random
import sys
from datetime import date
from pathlib import Path

import yaml

from src import fetch, publish, render, script

ROOT = Path(__file__).parent
TOPICS = ROOT / "config" / "topics.yaml"
STATE = ROOT / "state" / "published.json"


def load_topics() -> list[dict]:
    return yaml.safe_load(TOPICS.read_text())["topics"]


def load_state() -> dict:
    return json.loads(STATE.read_text()) if STATE.exists() else {}


def demo_dataset(topic: dict) -> fetch.Dataset:
    """Made-up numbers for testing the renderer offline. Never upload these."""
    rnd = random.Random(topic["id"])
    names = list(fetch.STATE_ABBR)[:51] if topic["geo"] == "state" else [
        "New York, NY", "Los Angeles, CA", "Chicago, IL", "Houston, TX", "Phoenix, AZ",
        "Philadelphia, PA", "San Antonio, TX", "San Diego, CA", "Dallas, TX", "Austin, TX",
        "Jacksonville, FL", "San Jose, CA", "Fort Worth, TX", "Columbus, OH", "Charlotte, NC",
    ]
    base = {"money": 70000, "percent": 15, "years": 38, "number": 1000}[topic["format"]]
    rows = [fetch.Row(n, base * rnd.uniform(0.6, 1.6), 1_000_000) for n in names if n != "Puerto Rico"]
    return fetch.Dataset(rows=rows, national=base, year=date.today().year - 1,
                         source_url="DEMO DATA - NOT REAL")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--list", action="store_true", help="list topics and exit")
    ap.add_argument("--topic", help="topic id from config/topics.yaml")
    ap.add_argument("--next", action="store_true", help="pick the first topic not yet published")
    ap.add_argument("--top", type=int, default=10, help="how many places to rank (default 10)")
    ap.add_argument("--short", action="store_true", help="vertical 1080x1920 YouTube Short (top 5)")
    ap.add_argument("--year", type=int, help="ACS year (default: latest available)")
    ap.add_argument("--min-city-pop", type=int, default=250_000)
    ap.add_argument("--voice", default="en-US-AndrewNeural")
    ap.add_argument("--music", type=Path, help="royalty-free background music file")
    ap.add_argument("--upload", action="store_true", help="upload to YouTube after rendering")
    ap.add_argument("--privacy", default="private", choices=["private", "unlisted", "public"])
    ap.add_argument("--demo", action="store_true", help="use made-up data (offline testing only)")
    ap.add_argument("--silent-ok", action="store_true", help="silent audio if TTS is unreachable")
    ap.add_argument("--out", type=Path, default=ROOT / "output")
    a = ap.parse_args()

    topics = load_topics()
    state = load_state()
    if a.list:
        for t in topics:
            mark = "done" if t["id"] in state else "    "
            print(f"[{mark}] {t['id']:<28} {t['title']}")
        return 0

    if a.next:
        todo = [t for t in topics if t["id"] not in state]
        if not todo:
            print("All topics published. Add more to config/topics.yaml.")
            return 0
        topic = todo[0]
    elif a.topic:
        topic = next((t for t in topics if t["id"] == a.topic), None)
        if not topic:
            sys.exit(f"Unknown topic '{a.topic}'. Use --list.")
    else:
        ap.error("give --topic, --next or --list")

    if a.demo and a.upload:
        sys.exit("Refusing to upload a video made from demo data.")

    top = 5 if a.short and a.top == 10 else a.top
    print(f"Topic: {topic['title']}")
    ds = demo_dataset(topic) if a.demo else fetch.fetch(topic, a.year, a.min_city_pop)
    ranked = fetch.rank(ds, topic["order"], top)
    print(f"  {len(ds.rows)} places, ACS {ds.year}; #1 = {ranked[0].name}")

    segments = script.build(topic, ranked, ds)
    a.out.mkdir(parents=True, exist_ok=True)
    stem = f"{topic['id']}_{'short' if a.short else 'long'}"
    (a.out / f"{stem}_script.txt").write_text("\n\n".join(s.text for s in segments))

    video = render.render_video(topic, ranked, ds, segments, a.out / f"{stem}.mp4", a.short,
                                a.voice, a.silent_ok, a.music)
    thumb = publish.thumbnail(topic, ranked, a.out / f"{stem}_thumb.jpg")
    meta = publish.metadata(topic, ranked, ds, a.short)
    publish.save_meta(meta, a.out / f"{stem}_meta.json")
    print(f"Rendered {video}")

    if a.upload:
        vid = publish.upload(video, meta, None if a.short else thumb, a.privacy)
        print(f"Uploaded: https://youtu.be/{vid} ({a.privacy})")
        state[topic["id"]] = {"video_id": vid, "date": date.today().isoformat(), "short": a.short}
        STATE.parent.mkdir(exist_ok=True)
        STATE.write_text(json.dumps(state, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
