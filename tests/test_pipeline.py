import json
import shutil
from pathlib import Path

import pytest
from PIL import Image

from history_studio import visuals
from history_studio.config import Config
from history_studio.media import probe_duration
from history_studio.publish_assets import (build_metadata, build_srt, build_thumbnail, caption_chunks,
                                           chapter_marks)
from history_studio.render import build_timeline, render_video
from history_studio.script import script_to_markdown, slugify, word_count
from history_studio.voice import synthesize_all


def fake_script():
    def scene(sid, text, kind="image"):
        return {"id": sid, "narration": text,
                "visual": {"kind": kind, "query": "test painting" if kind == "image" else "",
                           "regions": ["PRT"] if kind == "map" else [], "caption": "Lisbon, 1755"}}
    return {
        "topic": "The Entire History of Portugal", "slug": "the-entire-history-of-portugal",
        "video_title": "The ENTIRE History of Portugal in {N} Minutes",
        "hook": "On the morning of 1 November 1755, Lisbon shook.",
        "recurring_device": "a clock", "home_region": ["PRT"], "thumbnail_text": "PORTUGAL",
        "tags": ["portugal", "history"],
        "sections": [
            {"kind": "cold_open", "title": "Cold Open",
             "scenes": [scene("s00-00", "Lisbon shook. Churches fell. Fire followed the tide."),
                        scene("s00-01", "This is the story of a small kingdom on the edge of Europe.", "map")]},
            {"kind": "chapter", "title": "Lusitania",
             "scenes": [scene("s01-00", "Long before Portugal there were the Lusitanians. Rome came next.")]},
            {"kind": "chapter", "title": "The Age of Sail",
             "scenes": [scene("s02-00", "Ships left the Tagus for Africa, India and Brazil.", "map")]},
            {"kind": "outro", "title": "Outro",
             "scenes": [scene("s03-00", "And Lisbon rose again.")]},
        ],
    }


@pytest.fixture
def cfg(tmp_path):
    return Config(projects_dir=tmp_path / "projects", cache_dir=tmp_path / "cache",
                  voice_provider="silent", width=640, height=360, fps=24)


def test_slug_and_words():
    s = fake_script()
    assert slugify("The Entire History of Portugal!") == "the-entire-history-of-portugal"
    assert word_count(s) > 20
    assert "MAP PRT" in script_to_markdown(s)


def test_caption_chunks_respect_limit():
    text = " ".join(["word"] * 30) + ". Short one."
    chunks = caption_chunks(text, max_words=12)
    assert all(len(c.split()) <= 12 for c in chunks)
    assert " ".join(chunks).split() == text.split()


@pytest.mark.parametrize("name,ok", [
    ("Public domain", True), ("CC BY-SA 4.0", True), ("CC0", True), ("PD-art", True),
    ("CC BY-NC 2.0", False), ("CC BY-ND 3.0", False), ("GFDL", False), ("Fair use", False),
])
def test_license_filter(name, ok):
    assert visuals._license_ok(name) is ok


def test_map_frames_mainland_not_overseas(cfg, tmp_path):
    world = visuals.WorldMap.__new__(visuals.WorldMap)
    world.cfg = cfg
    square = lambda x, y, s: [(x, y), (x + s, y), (x + s, y + s), (x, y + s)]
    # "FRA": big European landmass + a small territory in South America.
    world.features = [({"FRA"}, [square(-5, 42, 10), square(-54, 3, 2)]), ({"ESP"}, [square(-9, 36, 12)])]
    framed = visuals._main_cluster(world.rings_for(["FRA"]), lambda x: x)
    assert len(framed) == 1 and framed[0][0] == (-5, 42)
    out = world.render(["FRA"], "France", tmp_path / "map.jpg", size=(640, 360))
    assert Image.open(out).size == (640, 360)


def test_end_to_end_render(cfg, tmp_path):
    if not shutil.which("ffmpeg"):
        pytest.skip("ffmpeg not installed")
    script = fake_script()
    project = cfg.projects_dir / script["slug"]
    vis = project / "visuals"
    vis.mkdir(parents=True)
    # Offline stand-ins for Commons/Natural Earth downloads.
    for sec in script["sections"]:
        for s in sec["scenes"]:
            visuals.title_card(cfg, "", s["narration"][:30], vis / f"{s['id']}.jpg", size=(1280, 720))
    for n in (1, 2):
        visuals.title_card(cfg, f"Chapter {n}", "Title", vis / f"card-{n:02d}.jpg", size=(1280, 720))

    durations = synthesize_all(cfg, script, project / "audio", log=lambda m: None)
    timeline = build_timeline(cfg, script, durations, vis, project / "audio")
    final = render_video(cfg, timeline, project / "build", project / "final.mp4", log=lambda m: None)

    expected = timeline[-1]["start"] + timeline[-1]["duration"]
    assert abs(probe_duration(final) - expected) < 0.25

    marks = chapter_marks(timeline)
    assert [m[1] for m in marks] == ["Cold Open", "Chapter 1: Lusitania", "Chapter 2: The Age of Sail", "Outro"]
    assert marks[0][0] == 0.0

    srt = build_srt(timeline, durations)
    assert srt.startswith("1\n00:00:00,000 --> ")

    credits = [{"title": "Painting", "artist": "A. Painter", "license": "Public domain",
                "page_url": "https://commons.wikimedia.org/wiki/File:X.jpg", "image_url": ""}]
    meta = build_metadata(cfg, script, timeline, credits)
    assert "{N}" not in meta["title"] and "0:00 Cold Open" in meta["description"]
    assert "A. Painter (Public domain)" in meta["description"]

    thumb = build_thumbnail(cfg, script, vis, {"s00-00"}, project / "thumbnail.jpg")
    assert Image.open(thumb).size == (1280, 720)
    json.dumps(meta)
