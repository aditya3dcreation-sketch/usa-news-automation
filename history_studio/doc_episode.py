"""Generic episode for the skill's engine, driven by plan.json + sentences.json.

Every project folder gets a tiny episode.py that calls build(__file__); the engine's
command line then works as in the skill (info, stills, render, audio, final, all):

    python3 episode.py stills 2 6 12
    python3 episode.py all 4
"""

from __future__ import annotations

import json
import math
import os
import sys
from pathlib import Path

from .skill import import_engine

PUSH = {
    "in_center": ((.5, .5, 1.0), (.5, .5, 1.15)),
    "in_top": ((.5, .42, 1.0), (.5, .32, 1.2)),
    "in_left": ((.42, .5, 1.0), (.34, .5, 1.2)),
    "in_right": ((.58, .5, 1.0), (.66, .5, 1.2)),
    "out": ((.5, .5, 1.22), (.5, .5, 1.0)),
    "pan_left": ((.64, .5, 1.18), (.36, .5, 1.18)),
    "pan_right": ((.36, .5, 1.18), (.64, .5, 1.18)),
}

EPISODE_STUB = '''"""{title}: generated episode (edit plan.json, not this file)."""
import sys
sys.path.insert(0, {repo!r})
from history_studio.doc_episode import build
build(__file__)
'''


def write_stub(project: Path, title: str) -> Path:
    repo = str(Path(__file__).resolve().parent.parent)
    path = project / "episode.py"
    path.write_text(EPISODE_STUB.format(title=title, repo=repo))
    return path


def _push(v: dict, chosen: dict):
    fx, fy = chosen.get("focus", [.5, .5])
    fx, fy = min(max(fx, .15), .85), min(max(fy, .15), .85)
    if v["push"] == "detail" or v["reuse_of_shot"] >= 0:
        return (fx, fy, 1.55), (fx, fy, 1.85)
    if v["push"] in ("in_center", "in_top", "in_left", "in_right"):
        return (.5, .5, 1.0), (fx, fy, 1.18)
    return PUSH[v["push"]]


def build(episode_file: str) -> None:
    import_engine()
    import doc as D  # noqa: E402  (the skill's engine)

    here = Path(episode_file).resolve().parent
    os.chdir(here)
    plan = json.loads((here / "plan.json").read_text())
    sent = json.loads((here / "sentences.json").read_text())

    film = D.Film(episode_file, vo="vo.wav", words="words.json", mood="epic")
    last = len(sent) - 1

    def S(i: float) -> float:
        """start of sentence i; a fraction (12.5) means that far through the sentence"""
        n = min(max(int(i), 0), last)
        f = i - int(i) if n == i // 1 else 0
        return sent[n]["start"] + f * (sent[n]["end"] - sent[n]["start"])

    def E(i: float) -> float | None:
        return None if i is None or i < 0 else sent[min(int(i), last)]["end"] + .3

    a = plan["atlas"]
    atlas = D.ParchmentMap(a["lon0"], a["lat0"], a["lon1"], a["lat1"])
    px_per_deg = abs(atlas.xy(a["lon0"] + 1, a["lat0"])[0] - atlas.xy(a["lon0"], a["lat0"])[0])

    def zoom(width_deg: float) -> float:
        return min(max(D.W / (max(width_deg, .5) * px_per_deg), .18), 8.0)

    full_zoom = zoom(abs(a["lon1"] - a["lon0"])) * 1.4
    cm = plan["chapter_map_center"]
    doc = D.Doc(film, chapter_map=(atlas, cm["lon"], cm["lat"], full_zoom),
                chapter_subs={c["title"]: c["dates"] for c in plan["chapter_dates"]})

    shots = sorted(plan["shots"], key=lambda s: s["start"])
    starts = []
    for k, shot in enumerate(shots):
        v = shot["visual"]
        t0 = 0.0 if not starts else max(S(shot["start"]) - .2, starts[-1] + .5)
        if v["kind"] == "art":
            ch = shot.get("chosen") or {}
            if not ch.get("file") or not (here / "media" / ch["file"]).exists():
                continue
            frm, to = _push(v, ch)
            portrait = .3 if v["portrait"] and v["reuse_of_shot"] < 0 else None
            doc.art(t0, f"media/{ch['file']}", frm=frm, to=to, depth=v["depth"], portrait=portrait)
        elif v["kind"] == "map":
            views = v["views"] or [{"at": shot["start"], "lon": cm["lon"], "lat": cm["lat"],
                                    "width_deg": abs(a["lon1"] - a["lon0"])}]
            cam = [(t0 if i == 0 else S(k_["at"]) - .3, k_["lon"], k_["lat"], zoom(k_["width_deg"]))
                   for i, k_ in enumerate(sorted(views, key=lambda x: x["at"]))]
            cam = [c for i, c in enumerate(cam) if i == 0 or c[0] > cam[i - 1][0]]
            layers = []
            if v["empire"]:
                layers.append(atlas.empire([(max(t0, S(e["at"]) - .3), e["year"], e["names"]) for e in v["empire"]]))
            if v.get("rivals"):  # neighbouring powers, in lapis blue
                layers.append(atlas.empire([(max(t0, S(e["at"]) - .3), e["year"], e["names"]) for e in v["rivals"]],
                                           color=D.LAPIS, fill=40))
            for r in v["routes"]:
                pts = [tuple(p[:2]) for p in r["points"] if len(p) >= 2]
                if len(pts) >= 2:
                    layers.append(atlas.route(pts, S(r["at"]), dur=r["seconds"] or 2.0))
            for p in v["places"]:
                layers.append(atlas.place(p["name"], p["lon"], p["lat"], max(t0, S(p["from"])), E(p["until"])))
            for lb in v["labels"]:
                layers.append(atlas.label(lb["name"], lb["lon"], lb["lat"], max(t0, S(lb["from"])), E(lb["until"]),
                                          40, D.SEPIA, D.CINZEL, 14))
            doc.map(t0, atlas, cam, layers=layers)
        else:
            doc.scene(t0, getattr(D, v["drawing"]))
        starts.append(t0)
        shot["_t0"] = t0

    # captions for every painting, held for the shot (max ~8 s)
    timed = [s for s in shots if "_t0" in s]
    captions = []
    for k, shot in enumerate(timed):
        v = shot["visual"]
        if v["kind"] != "art":
            continue
        nxt = timed[k + 1]["_t0"] if k + 1 < len(timed) else film.end_time
        ch = shot["chosen"]
        captions.append((shot["_t0"] + .6, min(nxt - .5, shot["_t0"] + 8.5), ch["caption_line"],
                         ch.get("artist_and_date") or None, v["kind_label"] or None))

    overlays = plan["overlays"]

    @doc.screen
    def words(c, t):
        for t0, t1, line, sub, kind in captions:
            D.caption(c, t, t0, t1, line, sub, kind)
        for o in overlays:
            t0, t1 = S(o["start"]), E(o["end"]) if o["end"] >= 0 else S(o["start"]) + 4
            typ = o["type"]
            if typ == "note":
                D.note(c, t, t0, t1, o["text1"])
            elif typ == "year_title":
                D.year_title(c, t, t0, t1, o["year"], o["text1"] or None)
            elif typ == "year_roll":
                D.year_title(c, t, t0, t1, D.roll([(t0 + .2, o["year"]), (max(t1 - 1, t0 + 1.5), o["year_to"])]),
                             o["text1"] or None)
            elif typ == "statement":
                D.statement(c, t, t0, t1, o["text1"].upper(), sub=o["text2"] or None)
            elif typ == "hook":  # the text hook: fully on screen from frame one (no fade-in)
                D.statement(c, t, -1.0, t1, o["text1"].upper(), sub=o["text2"].upper() or None, size=130)
            elif typ == "name_card":
                D.name_card(c, t, t0, t1, o["text1"], o["text2"], o["text3"])
            elif typ == "title_card":
                D.title_card(c, t, t0, t1, o["text1"], o["text2"].upper())
            elif typ == "timeline" and o["eras"] and o["year_to"] > o["year"]:
                eras = [(e["from_year"], e["to_year"], e["name"]) for e in o["eras"]]
                D.timeline(c, t, t0, t1, eras, o["year"], o["year_to"],
                           now=D.roll([(t0 + .3, eras[0][0]), (max(t1 - 1, t0 + 1.5), eras[-1][1])]))

    m = plan["music"]
    rng = lambda pairs: [(S(p[0]), E(p[1]) or S(p[0]) + 6) for p in pairs if len(p) == 2]
    film.music = dict(calm=rng(m["calm"]), pulse=rng(m["pulse"]), hits=[S(i) + .1 for i in m["hits"]],
                      drops=rng(m["drops"]))

    doc.render(max(6, math.ceil(film.end_time / 30)))   # ~30 s render segments: parallel and resumable
    film.main()
