"""Shot planning for the documentary look, cued on sentence numbers.

1. Claude writes plan.json from the numbered script (art / map / ink drawing per beat,
   captions, name cards, year titles, timelines, music cues), following references/doc.md.
2. Border names are checked against the historical-basemaps snapshots and repaired.
3. For each art shot, free-licence candidates are searched on Wikimedia Commons and Claude
   looks at them, picks the one that really shows the subject (or none), and writes an
   honest caption from what is in the picture.
"""

from __future__ import annotations

import base64
import io
import json
import re
from pathlib import Path

from PIL import Image

from .config import Config
from .llm import INT, STR, arr, generate_json, obj
from .skill import import_engine, numbered_script, reference
from .visuals import Commons

NUM = {"type": "number"}
SCENES = ["palatine_huts", "two_consuls"]
PUSHES = ["in_center", "in_top", "in_left", "in_right", "out", "pan_left", "pan_right", "detail"]

ART = obj({
    "kind": {"type": "string", "enum": ["art"]},
    "request": STR, "should_show": STR, "detail": STR, "kind_label": STR,
    "push": {"type": "string", "enum": PUSHES}, "portrait": {"type": "boolean"}, "depth": {"type": "boolean"},
    "reuse_of_shot": INT,
})
MAP = obj({
    "kind": {"type": "string", "enum": ["map"]},
    "views": arr(obj({"at": INT, "lon": NUM, "lat": NUM, "width_deg": NUM})),
    "empire": arr(obj({"at": INT, "year": INT, "names": arr(STR)})),
    "rivals": arr(obj({"at": INT, "year": INT, "names": arr(STR)})),
    "places": arr(obj({"name": STR, "lon": NUM, "lat": NUM, "from": INT, "until": INT})),
    "labels": arr(obj({"name": STR, "lon": NUM, "lat": NUM, "from": INT, "until": INT})),
    "routes": arr(obj({"at": INT, "points": arr(arr(NUM)), "seconds": NUM})),
})
SCENE = obj({"kind": {"type": "string", "enum": ["scene"]}, "drawing": {"type": "string", "enum": SCENES}})

PLAN_SCHEMA = obj({
    "atlas": obj({"lon0": NUM, "lat0": NUM, "lon1": NUM, "lat1": NUM}),
    "chapter_map_center": obj({"lon": NUM, "lat": NUM}),
    "chapter_dates": arr(obj({"title": STR, "dates": STR})),
    "shots": arr(obj({"start": INT, "visual": {"anyOf": [ART, MAP, SCENE]}})),
    "overlays": arr(obj({
        "type": {"type": "string", "enum": ["note", "year_title", "year_roll", "statement", "name_card", "title_card", "timeline"]},
        "start": INT, "end": INT, "text1": STR, "text2": STR, "text3": STR, "year": INT, "year_to": INT,
        "eras": arr(obj({"from_year": INT, "to_year": INT, "name": STR})),
    })),
    "music": obj({"calm": arr(arr(INT)), "pulse": arr(arr(INT)), "hits": arr(INT), "drops": arr(arr(INT))}),
})


def plan_shots(cfg: Config, topic: str, script_text: str, sources_md: str) -> dict:
    system = f"""You plan the visuals of "The ENTIRE History of X" documentaries for {cfg.channel_name}, \
rendered by an engine in a fixed house look. House rules:

<documentary_look>
{reference('doc')}
</documentary_look>

<legal_and_trust_rules>
{reference('legal')}
</legal_and_trust_rules>"""
    prompt = f"""Plan every shot for "{topic}". The narration below has [S<n>] before each sentence; \
all timing fields refer to these sentence numbers (a shot or overlay starts when that sentence \
starts; `end`/`until` mean "until that sentence finishes", -1 means "until the shot ends").

<narration>
{numbered_script(script_text)}
</narration>

<research>
{sources_md}
</research>

How to fill the plan:
- atlas: one lon/lat box that contains every place in the whole story (it is the film's parchment map).
- chapter_map_center: the point the faint map behind chapter cards centres on. chapter_dates: \
each chapter title (exactly as in the markers) with its era dates, e.g. "753 – 509 BC".
- shots, in time order: a new picture with almost every sentence; key images may hold 2-3 \
sentences. The cold open moves fast. The first shot starts at sentence 0.
  - art: a real painting, statue, bust, coin, manuscript or site photo that exists on \
Wikimedia Commons. `request` is a Commons search (artist + title, or subject + "painting"/"bust"/"coin"), \
`should_show` what the picture must depict, `kind_label` the small gold line (a date, "The legend", "" if none), \
`push` the camera move, `portrait` true for tall portraits/busts/statues, `depth` true for paintings \
with clear figures, `detail` the part to push into when push is "detail" (else ""). \
Tell big moments like film: the wide painting, then 1-2 `detail` shots of the same work with \
`reuse_of_shot` set to the index of the earlier shot (else -1).
  - map: `views` are camera keys (`width_deg` = degrees of longitude visible: whole region ~50, \
a country ~8-15, a city area ~2). `empire` keys show the state's borders in a year (negative = BC; \
names as in the historical-basemaps dataset, e.g. "Roman Empire", "Rome", "Byzantine Empire", \
"Ottoman Empire", "Mongol Empire"). Places are cities (Latin/period names suit ancient films), labels are \
regions and seas, routes are campaign arrows ([[lon, lat], ...]). Use maps for expansion, wars, \
and at every era change.
  - scene: an ink-and-wash drawing, only "{SCENES[0]}" (a first settlement of huts on a hill) or \
"{SCENES[1]}" (the fasces). Only when they truly fit; never for people.
- overlays: `title_card` right after the cold open (text1 "The entire history of", text2 the subject); \
`year_title` (year, text1 = subtitle) or `year_roll` (from year to year_to, text1 = subtitle) at era changes; \
`timeline` (eras list, year = timeline start, year_to = end; text fields ""); \
`note` "The legend" / "What archaeologists found" / "Historians disagree" whenever the narration says so; \
`name_card` for named people over their portrait (text1 first names, text2 surname or epithet, text3 role); \
`statement` for the key idea of a beat in capitals (text1, optional text2 subtitle). \
Unused fields: "" or 0, eras [].
- music (sentence numbers): calm ranges for the cold open, pulse ranges for growth and tension, \
hits on the 2-3 biggest lines, drops where the music should fall away for a key line."""
    return generate_json(system, prompt, PLAN_SCHEMA, effort="high", max_tokens=128000)


# ---------------------------------------------------------------- borders

def repair_borders(plan: dict, log=print) -> dict:
    """Make every empire name match a state in its snapshot (substring match, as the engine does)."""
    import_engine()
    from history import border_names

    bad: dict[int, set[str]] = {}
    for shot in plan["shots"]:
        v = shot["visual"]
        if v["kind"] != "map":
            continue
        for key in v["empire"] + v.get("rivals", []):
            names = [n.lower() for n in border_names(key["year"])]
            for name in key["names"]:
                if not any(name.lower() in n for n in names):
                    bad.setdefault(key["year"], set()).add(name)
    if not bad:
        return plan
    log(f"repairing {sum(len(v) for v in bad.values())} border names")
    lists = "\n".join(f"Year {y}: wanted {sorted(w)}; available: {border_names(y)}" for y, w in bad.items())
    schema = obj({"fixes": arr(obj({"year": INT, "wanted": STR, "use": arr(STR)}))})
    fixes = generate_json(
        "You match historical state names to a dataset.",
        f"""For each year, pick the dataset names that best stand for each wanted state at that \
time (the state itself, or its predecessor/successor if that is what existed then). Return an \
empty `use` list if nothing fits.\n\n{lists}""",
        schema, effort="low",
    )["fixes"]
    table = {(f["year"], f["wanted"]): f["use"] for f in fixes}
    for shot in plan["shots"]:
        v = shot["visual"]
        if v["kind"] != "map":
            continue
        for key in v["empire"] + v.get("rivals", []):
            fixed = []
            for name in key["names"]:
                fixed += table.get((key["year"], name), [name]) if name in bad.get(key["year"], ()) else [name]
            key["names"] = fixed
        v["empire"] = [k for k in v["empire"] if k["names"]]
    return plan


# ---------------------------------------------------------------- art

PICK_SCHEMA = obj({
    "choice": INT, "caption_line": STR, "artist_and_date": STR, "focus_x": NUM, "focus_y": NUM, "reason": STR,
})


def _thumb_b64(data: bytes) -> str:
    im = Image.open(io.BytesIO(data)).convert("RGB")
    im.thumbnail((768, 768))
    buf = io.BytesIO()
    im.save(buf, "JPEG", quality=80)
    return base64.b64encode(buf.getvalue()).decode()


def _pick(cfg: Config, visual: dict, candidates: list[dict], thumbs: list[bytes]) -> dict:
    import anthropic

    content = []
    for i, (cand, data) in enumerate(zip(candidates, thumbs)):
        content.append({"type": "text", "text": f"Candidate {i}: {cand['title']} | author: {cand['artist'][:120]} | {cand['license']}"})
        content.append({"type": "image", "source": {"type": "base64", "media_type": "image/jpeg", "data": _thumb_b64(data)}})
    content.append({"type": "text", "text": f"""The documentary needs: {visual['should_show']}
(search was "{visual['request']}"{'; the camera will push into: ' + visual['detail'] if visual['detail'] else ''}).

Pick the candidate that genuinely shows this, or -1 if none does (a wrong picture is worse than \
none). Prefer paintings, statues, manuscripts and photos of real sites over modern diagrams. Then write:
- caption_line: an honest italic caption from what the chosen picture shows, e.g. "Romulus and \
Remus, as Rubens imagined them" or "The Capitoline Wolf". Say "imagined" for later paintings of earlier events.
- artist_and_date: e.g. "Peter Paul Rubens, c. 1615" or "Bronze, Rome · 5th century BC" (from the file \
title/author and what you know; "" if unknown).
- focus_x, focus_y: where (0..1 across, 0..1 down) the main subject{' / the detail' if visual['detail'] else ''} sits."""})

    client = anthropic.Anthropic()
    msg = client.messages.create(
        model="claude-opus-5-5", max_tokens=4000,
        output_config={"effort": "low", "format": {"type": "json_schema", "schema": PICK_SCHEMA}},
        messages=[{"role": "user", "content": content}],
    )
    if msg.stop_reason == "refusal":
        return {"choice": -1}
    return json.loads(next(b.text for b in msg.content if b.type == "text"))


def fetch_art(cfg: Config, plan: dict, media_dir: Path, log=print) -> dict:
    """Downloads a picture for every art shot into media/, fills in captions and credits.

    Shots with no suitable free picture are removed (the previous shot holds instead).
    Existing choices (shot["chosen"]) are kept, so this can be re-run after editing plan.json."""
    media_dir.mkdir(parents=True, exist_ok=True)
    commons = Commons(cfg)
    shots = plan["shots"]
    for i, shot in enumerate(shots):
        v = shot["visual"]
        if v["kind"] != "art" or shot.get("chosen"):
            continue
        if v["reuse_of_shot"] >= 0 and shots[v["reuse_of_shot"]].get("chosen"):
            base = shots[v["reuse_of_shot"]]["chosen"]
            log(f"art {i}: detail of shot {v['reuse_of_shot']}")
            pick = _pick(cfg, v, [base["meta"]], [(media_dir / base["file"]).read_bytes()]) if v["detail"] else \
                {"choice": 0, "caption_line": base["caption_line"], "artist_and_date": base["artist_and_date"],
                 "focus_x": .5, "focus_y": .5}
            shot["chosen"] = dict(base, focus=[pick.get("focus_x", .5), pick.get("focus_y", .5)],
                                  caption_line=pick.get("caption_line") or base["caption_line"])
            continue
        log(f"art {i}: {v['request']}")
        try:
            candidates = commons.search(v["request"], thumb_width=960)[:5]
            thumbs = [commons.fetch(c["image_url"]) for c in candidates]
        except Exception as exc:  # network trouble: leave for a re-run
            log(f"  search failed: {exc}")
            continue
        if not candidates:
            log("  no free-licence candidates")
            shot["chosen"] = {"none": True}
            continue
        pick = _pick(cfg, v, candidates, thumbs)
        if pick["choice"] < 0 or pick["choice"] >= len(candidates):
            log(f"  none fits: {pick.get('reason', '')[:100]}")
            shot["chosen"] = {"none": True}
            continue
        cand = candidates[pick["choice"]]
        full = commons.search_title(cand["page_title"], width=1920)
        name = re.sub(r"[^A-Za-z0-9._-]+", "_", cand["page_title"].split(":", 1)[-1])[:90]
        if not name.lower().endswith((".jpg", ".jpeg", ".png")):
            name += ".jpg"
        (media_dir / name).write_bytes(commons.fetch(full["image_url"]))
        shot["chosen"] = {
            "file": name, "meta": cand, "focus": [pick["focus_x"], pick["focus_y"]],
            "caption_line": pick["caption_line"], "artist_and_date": pick["artist_and_date"],
        }
    return plan


def credits(plan: dict) -> list[dict]:
    seen, out = set(), []
    for shot in plan["shots"]:
        ch = shot.get("chosen") or {}
        meta = ch.get("meta")
        if meta and meta["page_url"] not in seen:
            seen.add(meta["page_url"])
            out.append({"line": ch["caption_line"], "artist_and_date": ch["artist_and_date"], **meta})
    return out


def save_plan(path: Path, plan: dict) -> None:
    path.write_text(json.dumps(plan, indent=1, ensure_ascii=False))
