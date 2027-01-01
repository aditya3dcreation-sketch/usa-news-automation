import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

from history_studio.config import Config
from history_studio.doc_episode import write_stub
from history_studio.doc_publish import build_kit, build_subtitles, build_thumbnail
from history_studio.narrator import narrate
from history_studio.skill import SKILL_DIR, numbered_script, preview_cut, split_script

ROME = SKILL_DIR / "examples" / "rome"
SCRIPT = (ROME / "script.txt").read_text()


def test_split_matches_skill_rules():
    sentences, chapters = split_script(SCRIPT)
    assert [c.title for c in chapters] == ["THE KINGS", "THE REPUBLIC"]
    assert sentences[0].text.startswith("In 1453") and not sentences[0].documentary
    assert sentences[chapters[0].before_sentence].documentary
    assert "[S0] In 1453" in numbered_script(SCRIPT)
    assert "[CHAPTER: PART ONE | THE KINGS]" in numbered_script(SCRIPT)


def test_preview_cut_keeps_a_chapter():
    long = SCRIPT + "\n" + "\n\n".join(["More history happened here. " * 10] * 20)
    cut = preview_cut(long, min_words=150)
    assert "[CHAPTER:" in cut and len(cut.split()) < len(long.split())


def test_narrator_timings(tmp_path):
    cfg = Config(cache_dir=tmp_path)
    out = narrate(cfg, SCRIPT, tmp_path, provider="silent", log=lambda m: None)
    sent = out["sentences"]
    assert all(b["start"] >= a["end"] for a, b in zip(sent, sent[1:]))
    chapters = json.loads((tmp_path / "chapters.json").read_text())
    assert len(chapters) == 2 and chapters[0][3] == 2.2
    # the chapter pause sits between the sentence before and after the marker
    first = split_script(SCRIPT)[1][0].before_sentence
    assert sent[first - 1]["end"] <= chapters[0][0] < sent[first]["start"]


def rome_plan():
    art = lambda req, push="in_center", portrait=False, reuse=-1: {
        "kind": "art", "request": req, "should_show": req, "detail": "", "kind_label": "", "push": push,
        "portrait": portrait, "depth": False, "reuse_of_shot": reuse}
    chosen = lambda f, line, by: {"file": f, "focus": [.5, .45], "caption_line": line, "artist_and_date": by,
                                  "meta": {"title": f, "artist": by, "license": "Public domain",
                                           "page_url": f"https://commons.wikimedia.org/wiki/File:{f}", "image_url": ""}}
    return {
        "atlas": {"lon0": -12, "lat0": 24, "lon1": 46, "lat1": 56},
        "chapter_map_center": {"lon": 13, "lat": 42},
        "chapter_dates": [{"title": "THE KINGS", "dates": "753 – 509 BC"}, {"title": "THE REPUBLIC", "dates": "509 – 27 BC"}],
        "shots": [
            {"start": 0, "visual": art("siege of Constantinople"), "chosen": chosen("siege.jpg", "The fall of Constantinople", "Jean Le Tavernier, after 1455")},
            {"start": 2, "visual": {"kind": "map", "views": [{"at": 2, "lon": 17, "lat": 40.5, "width_deg": 50}, {"at": 4, "lon": 15, "lat": 41, "width_deg": 40}],
                                    "empire": [{"at": 2, "year": -500, "names": ["Rome"]}, {"at": 5, "year": 100, "names": ["Roman Empire"]}],
                                    "places": [{"name": "Roma", "lon": 12.48, "lat": 41.89, "from": 2, "until": -1}],
                                    "labels": [{"name": "Mare Nostrum", "lon": 18.5, "lat": 35.4, "from": 3, "until": -1}],
                                    "routes": [{"at": 4, "points": [[12.5, 41.9], [15, 38], [10.3, 36.9]], "seconds": 2}]}},
            {"start": 7, "visual": {"kind": "scene", "drawing": "palatine_huts"}},
            {"start": 9, "visual": art("Rubens Romulus Remus", "in_top"), "chosen": chosen("rubens.jpg", "Romulus and Remus, as Rubens imagined them", "Peter Paul Rubens, c. 1615")},
            {"start": 11, "visual": art("Brutus bust", portrait=True), "chosen": chosen("brutus.jpg", "The Capitoline Brutus", "Bronze bust")},
            {"start": 13, "visual": art("Cicero denounces Catiline", "pan_right"), "chosen": chosen("cicero.jpg", "The Senate", "Cesare Maccari, 1889")},
            {"start": 15, "visual": art("Senate detail", "detail", reuse=5), "chosen": chosen("cicero.jpg", "The Senate", "Cesare Maccari, 1889")},
        ],
        "overlays": [
            {"type": "title_card", "start": 4, "end": 4, "text1": "The entire history of", "text2": "Rome", "text3": "", "year": 0, "year_to": 0, "eras": []},
            {"type": "year_roll", "start": 2, "end": 3, "text1": "Two thousand years earlier", "text2": "", "text3": "", "year": 1453, "year_to": -753, "eras": []},
            {"type": "note", "start": 9, "end": 10, "text1": "The legend", "text2": "", "text3": "", "year": 0, "year_to": 0, "eras": []},
            {"type": "name_card", "start": 11, "end": 12, "text1": "Lucius Junius", "text2": "Brutus", "text3": "Led the revolt", "year": 0, "year_to": 0, "eras": []},
            {"type": "timeline", "start": 3, "end": 4, "text1": "", "text2": "", "text3": "", "year": -800, "year_to": 1500,
             "eras": [{"from_year": -753, "to_year": -509, "name": "Kings"}, {"from_year": -509, "to_year": -27, "name": "Republic"}]},
            {"type": "statement", "start": 14, "end": 14, "text1": "Two consuls · one year", "text2": "", "text3": "", "year": 0, "year_to": 0, "eras": []},
        ],
        "music": {"calm": [[0, 3]], "pulse": [[5, 7]], "hits": [8], "drops": []},
    }


def test_episode_stills_and_kit(tmp_path):
    pytest.importorskip("skia")
    folder = tmp_path / "preview"
    shutil.copytree(ROME / "media", folder / "media")
    (folder / "script.txt").write_text(SCRIPT)
    narrate(Config(cache_dir=tmp_path), SCRIPT, folder, provider="silent", log=lambda m: None)
    plan = rome_plan()
    (folder / "plan.json").write_text(json.dumps(plan))
    write_stub(folder, "The ENTIRE History of Rome")

    info = subprocess.run([sys.executable, "episode.py", "info"], cwd=folder, capture_output=True, text=True)
    assert info.returncode == 0, info.stderr[-2000:]
    stills = subprocess.run([sys.executable, "episode.py", "stills", "1", "8", "20", "40"], cwd=folder,
                            capture_output=True, text=True, timeout=600)
    assert stills.returncode == 0, stills.stderr[-2000:]
    assert list((folder / "build" / "stills").glob("sheet_*.jpg"))

    kit = {"titles": ["The ENTIRE History of Rome", "b", "c"], "hook": "In 1453 Rome fell.", "cold_open_label": "1453",
           "tags": ["rome"], "thumbnail_text": "2,000 years", "thumbnail_ideas": ["x", "y", "z"],
           "sources_line": "Sources: Livy."}
    meta = build_kit(folder, kit, plan, 90)
    assert "0:00 1453" in meta["description"] and "Part One: The Kings" in meta["description"]
    assert "historical-basemaps" in meta["description"] and "Jean Le Tavernier" in meta["description"]
    build_subtitles(folder)
    assert (folder / "subtitles.srt").read_text().startswith("1\n00:00:00,000")
    assert build_thumbnail(folder, plan, kit["thumbnail_text"]).exists()


def test_fetch_art_logic(tmp_path, monkeypatch):
    from history_studio import doc_plan

    img = (ROME / "media" / "rubens.jpg").read_bytes()

    class FakeCommons:
        def __init__(self, cfg): pass
        def search(self, q, thumb_width=768):
            if "nothing" in q:
                return []
            return [{"page_title": "File:Rubens Romulus.jpg", "title": "Rubens Romulus", "artist": "Rubens",
                     "license": "Public domain", "page_url": "https://commons.wikimedia.org/wiki/File:R.jpg",
                     "image_url": "thumb"}]
        def search_title(self, t, width=2560): return {"image_url": "full"}
        def fetch(self, url): return img

    picks = iter([
        {"choice": 0, "caption_line": "Romulus and Remus, as Rubens imagined them", "artist_and_date": "Rubens, c. 1615",
         "focus_x": .4, "focus_y": .6, "reason": ""},
        {"choice": 0, "caption_line": "The she-wolf", "artist_and_date": "", "focus_x": .3, "focus_y": .7, "reason": ""},
        {"choice": -1, "caption_line": "", "artist_and_date": "", "focus_x": .5, "focus_y": .5, "reason": "wrong subject"},
    ])
    monkeypatch.setattr(doc_plan, "Commons", FakeCommons)
    monkeypatch.setattr(doc_plan, "_pick", lambda cfg, v, c, t: next(picks))
    art = lambda req, detail="", reuse=-1: {"start": 0, "visual": {
        "kind": "art", "request": req, "should_show": req, "detail": detail, "kind_label": "", "push": "detail" if detail else "in_center",
        "portrait": False, "depth": False, "reuse_of_shot": reuse}}
    plan = {"shots": [art("Rubens Romulus"), art("wolf detail", "the wolf", reuse=0), art("nothing at all"), art("wrong one")]}
    plan = doc_plan.fetch_art(Config(cache_dir=tmp_path), plan, tmp_path / "media", log=lambda m: None)
    s = plan["shots"]
    assert (tmp_path / "media" / s[0]["chosen"]["file"]).exists()
    assert s[1]["chosen"]["file"] == s[0]["chosen"]["file"] and s[1]["chosen"]["focus"] == [.3, .7]
    assert s[2]["chosen"] == {"none": True} and s[3]["chosen"] == {"none": True}
    assert len(doc_plan.credits(plan)) == 1
