"""Shot plan for the Lake Nyos film (sentence-cued), written by hand.

Art shots name a key; ART[key] (filled after looking at the candidates) gives file, caption, credit
and focus. Writes film/plan.json.
"""
import json, shutil, sys
from pathlib import Path

FILM = Path("/home/user/usa-news-automation/projects/the-lake-that-killed-overnight/film")
ART = json.loads((Path(__file__).parent / "nyos_art.json").read_text())

# places
NYOS = (10.30, 6.44); MON = (10.59, 5.58); BAM = (10.15, 5.96); YAO = (11.52, 3.87); DLA = (9.70, 4.05)
CMR = "Cameroon"; NGA = "Nigeria"

shots, overlays, first = [], [], {}


SKIPPED = []
CHART_USES = {}


def art(start, key, push="in_center", portrait=False, depth=False, detail="", focus=None, label=""):
    if key not in ART:
        SKIPPED.append((start, key)); return
    a = dict(ART[key])
    if key.startswith(("chart_", "diagram_")):
        # charts never zoom in: each repeat gets its own copy of the file, so the engine treats it as new
        n = CHART_USES[key] = CHART_USES.get(key, 0) + 1
        if n > 1:
            src = FILM / "media" / a["file"]; dst = FILM / "media" / f"{src.stem}_{n}.png"
            shutil.copyfile(src, dst); a["file"] = dst.name; key = f"{key}_{n}"
        detail = ""; push = "out" if push == "in_center" and n > 1 else push
    reuse = first.get(key, -1)
    if reuse < 0:
        first[key] = len(shots)
    shots.append({"start": start, "visual": {
        "kind": "art", "request": a["request"], "should_show": a["request"], "detail": detail,
        "kind_label": label, "push": "detail" if detail else push, "portrait": portrait and reuse < 0,
        "depth": depth, "reuse_of_shot": reuse},
        "chosen": {"file": a["file"], "focus": list(focus or a["focus"]), "caption_line": a["caption"],
                   "artist_and_date": a["credit"], "meta": a["meta"]}})


def mp(start, views, empire=(), rivals=(), places=(), labels=(), routes=()):
    v = {"kind": "map", "views": [{"at": a, "lon": x, "lat": y, "width_deg": w} for a, x, y, w in views],
         "empire": [{"at": a, "year": y, "names": list(n)} for a, y, n in empire],
         "rivals": [{"at": a, "year": y, "names": list(n)} for a, y, n in rivals],
         "places": [{"name": n, "lon": p[0], "lat": p[1], "from": f, "until": u} for n, p, f, u in places],
         "labels": [{"name": n, "lon": x, "lat": y, "from": f, "until": u} for n, x, y, f, u in labels],
         "routes": [{"at": a, "points": [list(p) for p in pts], "seconds": s} for a, pts, s in routes]}
    shots.append({"start": start, "visual": v})


def ov(type, start, end, text1="", text2="", text3="", year=0, year_to=0, eras=()):
    overlays.append({"type": type, "start": start, "end": end, "text1": text1, "text2": text2, "text3": text3,
                     "year": year, "year_to": year_to,
                     "eras": [{"from_year": a, "to_year": b, "name": n} for a, b, n in eras]})



# ------------------------------------------------------------------ cold open (0-24)
art(0, "fog", "in_center", label="1986")
art(1, "fog2", "in_center")
art(3, "oku3", "pan_right")
art(5, "hut", "in_center")
mp(6, [(6, 18, 4, 70), (7, 11, 6, 14)], empire=[(6, 1986, [CMR])], places=[("Lake Nyos", NYOS, 7, 7)])
art(8, "waterfall", "in_center")
art(9, "nyos", "in_center")
art(10, "cattle", "in_center")
art(12, "dead_cattle", "in_center")
art(13, "hut", detail="the huts", focus=(.5, .4))
art(14, "oku", "pan_right")
art(15, "dead_cattle2", "out")
art(16, "fog", detail="the silence", focus=(.5, .6))
art(17, "chart_toll", "out")
art(18, "fog2", "pan_right")
art(19, "valley_paint", "in_center")
art(20, "oku2", "in_center")
mp(22, [(22, 11, 6.0, 10)], empire=[(22, 1986, [CMR])], places=[("Lake Nyos", NYOS, 22, 23), ("Lake Monoun", MON, 22, 23)], routes=[(22, [NYOS, MON], 2.0)])
art(23, "monoun", "in_center")
art(24, "nyos", "out")
ov("year_title", 0, 0, "August 22nd · Northwestern Cameroon", year=1986)
ov("name_card", 1, 1, "Ephraim", "Che", "A farmer in Upper Nyos")
ov("statement", 2, 2, "Silence")
ov("name_card", 10, 11, "Halima", "Suley", "A herder in the valley")
ov("statement", 13, 15, "No fire · no flood · no blood")
ov("statement", 22, 22, "A warning · two years earlier")
ov("title_card", 24, 24, "The lake that silently killed", "Lake Nyos")

# ------------------------------------------------------------------ MARKET DAY (25-36)
mp(25, [(25, 15, 5, 40), (26, 11, 6.2, 14)], empire=[(25, 1986, [CMR])], rivals=[(25, 1986, [NGA])],
   places=[("Lake Nyos", NYOS, 26, 26), ("Bamenda", BAM, 26, 26), ("Yaoundé", YAO, 25, 25), ("Douala", DLA, 25, 25)])
art(26, "kuk", "in_center")
art(27, "valley_paint", "pan_right")
art(28, "oku3", "out")
art(29, "herdsman", "in_center")
art(30, "market2", "in_center")
art(31, "market", "in_center")
art(32, "hut", "out")
art(33, "mt_night", "in_center")
art(35, "valley_paint", detail="the hills", focus=(.6, .45))
art(36, "nyos", detail="the lake", focus=(.4, .7))
ov("year_title", 25, 25, "Thursday, August 21st", year=1986)
ov("statement", 28, 28, "Lower Nyos · Subum · Cha · Fang")
ov("statement", 30, 30, "Market day")
ov("statement", 33, 34, "About 9:30 pm · a boom")

# ------------------------------------------------------------------ THE RIVER OF GAS (37-60)
art(37, "hut", detail="the house", focus=(.5, .55))
art(38, "mt_night", "out")
art(39, "fog2", "in_center")
art(41, "mt_night", detail="the night", focus=(.5, .5))
art(43, "fog", "out")
art(45, "hut", "pan_right")
art(47, "fog2", "out")
art(48, "oku2", "out")
art(49, "hospital", "in_center")
art(50, "valley_paint", "out")
art(51, "diagram_valley", "out")
art(53, "fog", "pan_right")
art(54, "diagram_valley", "out")
art(55, "fog", "pan_right")
art(56, "diagram_valley", "out")
art(58, "dead_cattle", "out")
art(59, "fog2", detail="the footpaths", focus=(.3, .7))
art(60, "hut", "out")
ov("name_card", 37, 38, "Joseph", "Nkwain", "Survivor, Subum")
ov("statement", 41, 42, "\"I could not speak. I became unconscious.\"")
ov("statement", 43, 44, "\"I heard my daughter snoring in a terrible way\"")
ov("statement", 47, 47, "\"My daughter was already dead.\"")
ov("statement", 53, 53, "It moved like a river")
ov("statement", 55, 55, "Up to 25 km down the valleys")

# ------------------------------------------------------------------ THE WARNING (61-98)
mp(61, [(61, 12, 6, 15)], empire=[(61, 1986, [CMR])], places=[("Yaoundé", YAO, 61, 63), ("Douala", DLA, 61, 63), ("Lake Nyos", NYOS, 61, 63)])
art(64, "oku2", "pan_right")
art(65, "kuk", "out")
art(66, "hut", "in_center")
art(67, "cattle", "out")
art(68, "market", detail="the pots", focus=(.5, .6))
art(69, "dead_cattle", detail="the herds", focus=(.5, .55))
art(70, "chart_toll", "out")
art(72, "hospital", "out")
art(73, "nyos", "out")
art(74, "people", "in_center")
art(75, "mt_night", "out")
art(77, "dead_cattle2", detail="the clues", focus=(.5, .5))
art(79, "fog", "out")
art(80, "nyos", detail="the water", focus=(.5, .75))
art(82, "bubbles", "in_center")
art(84, "fizzy", "in_center")
art(85, "nyos", "in_center")
mp(86, [(86, 11, 6.0, 10)], empire=[(86, 1986, [CMR])], places=[("Lake Nyos", NYOS, 86, 86), ("Lake Monoun", MON, 86, 86)], routes=[(86, [NYOS, MON], 2.5)])
art(87, "monoun", "in_center")
art(89, "dead_cattle2", "out")
art(91, "fog2", "out")
art(93, "monoun", detail="the lake", focus=(.5, .6))
art(94, "chart_two_lakes", "out")
art(97, "oku", "out")
art(98, "nyos", detail="Lake Nyos", focus=(.35, .5))
ov("statement", 66, 68, "Roofs intact · crops green · pots on the fire")
ov("statement", 75, 76, "A weapon? A curse?")
ov("statement", 79, 79, "Rotten eggs · gunpowder")
ov("statement", 82, 82, "Carbon dioxide")
ov("year_title", 87, 87, "Lake Monoun · 37 dead", year=1984)
ov("statement", 95, 96, "A limnic eruption · an exploding lake")

# ------------------------------------------------------------------ THE SODA-BOTTLE LAKE (99-139)
art(99, "mt_cameroon", "in_center")
art(100, "kuk", "out")
art(101, "nyos", "out")
art(102, "strat", "out")
art(104, "oku", "in_center")
art(106, "nyos", detail="Lake Nyos", focus=(.6, .6))
mp(107, [(107, 12, 3, 30)], empire=[(107, 1986, [CMR])], places=[("Lake Nyos", NYOS, 107, 107)],
   labels=[("The Equator", 12, 0.4, 107, 107)])
art(108, "diagram_layers", "out")
art(110, "diagram_layers", "out")
art(111, "fizzy", "out")
art(112, "bubbles", "out")
art(114, "mt_night", "out")
art(116, "oku3", "out")
art(117, "fog", "out")
art(118, "mt_cameroon", "out")
art(119, "diagram_runaway", "out")
art(122, "bubbles", detail="the bubbles", focus=(.5, .5))
art(125, "diagram_runaway", "out")
art(126, "nyos", "in_center")
art(127, "nyos", detail="the fountain", focus=(.38, .35))
art(128, "fog2", "in_center")
art(130, "chart_density", "out")
art(132, "diagram_valley", "out")
art(134, "fog", detail="the air", focus=(.5, .5))
art(136, "hospital", "out")
art(137, "hut", "out")
art(139, "fog2", "out")
ov("name_card", 100, 101, "George", "Kling", "American geochemist")
ov("statement", 106, 106, "Not at Lake Nyos")
ov("statement", 111, 111, "A giant bottle of soda")
ov("statement", 115, 118, "Landslide? · Cold rain? · The volcano?")
ov("statement", 126, 126, "Within seconds")
ov("statement", 129, 129, "~100,000 to 1,000,000+ tonnes of gas")
ov("statement", 137, 138, "Not burned · not poisoned")
ov("statement", 139, 139, "Suffocated")

# ------------------------------------------------------------------ DEFUSING THE LAKE (140-157)
art(140, "nyos", "out")
art(141, "strat", "out")
art(143, "people", "out")
art(144, "oku2", "out")
art(145, "nyos", "in_center")
art(147, "diagram_pipe", "out")
art(150, "diagram_pipe", "out")
art(151, "nyos", detail="the fountain", focus=(.38, .4))
art(153, "chart_timeline", "out")
art(155, "kuk", "out")
art(156, "nyos", "out")
art(157, "oku", "in_center")
ov("name_card", 145, 146, "Michel", "Halbwachs", "French scientist")
ov("statement", 151, 151, "A fountain that powers itself")
ov("statement", 157, 157, "Defused")

# ------------------------------------------------------------------ THE FRAGILE WALL (158-170)
art(158, "nyos", detail="the shore", focus=(.15, .5))
art(160, "oku3", "in_center")
art(161, "kuk", detail="the crater wall", focus=(.3, .4))
art(162, "oku3", "out")
mp(163, [(163, 10.5, 7.5, 13)], empire=[(163, 1986, [CMR])], rivals=[(163, 1986, [NGA])], places=[("Lake Nyos", NYOS, 163, 163)],
   routes=[(163, [NYOS, (10.1, 6.75), (9.8, 7.1), (9.4, 7.3)], 3.0)])
art(164, "donga", "in_center")
art(165, "nyos", "out")
art(166, "nyos", detail="the plume", focus=(.38, .35))
art(167, "mt_night", "out")
art(168, "fog", "out")
art(169, "oku", "out")
art(170, "fog2", "out")
ov("year_title", 162, 162, "A UN warning", year=2005)
ov("statement", 163, 163, "Cameroon · Nigeria")
ov("statement", 169, 170, "Silently · out of still water")

CHAPTERS = [("MARKET DAY", "August 21st, 1986"), ("THE RIVER OF GAS", "that night"), ("THE WARNING", "1984 – 1986"),
            ("THE SODA-BOTTLE LAKE", "the science"), ("DEFUSING THE LAKE", "1990s – 2019"), ("THE FRAGILE WALL", "today")]
music = {"calm": [[0, 9], [25, 32], [99, 106], [140, 146], [165, 170]],
         "pulse": [[10, 24], [33, 36], [51, 60], [74, 98], [114, 139], [158, 164]],
         "hits": [2, 9, 17, 24, 36, 47, 82, 96, 98, 125, 139, 157, 163],
         "drops": [[1, 2], [46, 47], [97, 98], [157, 158]]}
shots.sort(key=lambda s: s["start"])
# reuse indices must point at the shot that first showed the art, after sorting
idx = {}
for i, s in enumerate(shots):
    v = s["visual"]
    if v["kind"] == "art":
        f = s["chosen"]["file"]
        if f in idx:
            v["reuse_of_shot"] = idx[f]
        else:
            idx[f] = i; v["reuse_of_shot"] = -1
starts = [s["start"] for s in shots]
assert len(starts) == len(set(starts)), sorted({x for x in starts if starts.count(x) > 1})
plan = {"atlas": {"lon0": -20, "lat0": -36, "lon1": 52, "lat1": 38}, "chapter_map_center": {"lon": 11, "lat": 6},
        "chapter_dates": [{"title": t, "dates": d} for t, d in CHAPTERS],
        "shots": shots, "overlays": sorted(overlays, key=lambda o: o["start"]), "music": music}
(FILM / "plan.json").write_text(json.dumps(plan, indent=1, ensure_ascii=False))
print("skipped", SKIPPED)
print(len(shots), "shots,", len([s for s in shots if s["visual"]["kind"] == "map"]), "maps,", len(idx), "artworks,",
      len(overlays), "overlays")
