"""Shot plan for the Canada film (sentence-cued), written by hand.

Art shots name a key; ART[key] (filled after looking at the candidates) gives file, caption, credit
and focus. Writes film/plan.json.
"""
import json, shutil, sys
from pathlib import Path

FILM = Path("/home/user/usa-news-automation/projects/why-isnt-canada-part-of-the-usa/film")
ART = json.loads((Path(__file__).parent / "can_art.json").read_text())

# places (lon, lat)
QUE=(-71.21,46.81); MTL=(-73.57,45.50); BOS=(-71.06,42.36); CHAMP=(-73.3,44.6); KEN=(-69.8,43.9); DET=(-83.05,42.33)
QH=(-79.05,43.16); YORK=(-79.38,43.65); ERIE=(-82.8,41.65); THAMES=(-81.9,42.55); WASH=(-77.04,38.9); NOLA=(-90.07,29.95)
HAL=(-63.57,44.65); SEA=(-122.33,47.6); SPO=(-117.4,47.66); ALB=(-73.75,42.65); OTT=(-75.7,45.42); SJ=(-66.06,45.27)
KGN=(-76.48,44.23); PHL=(-75.16,39.95); NIAG=(-79.07,43.08)
US83=["United States of America"]; BNA83=["Quebec", "Acadian Peninsula (UK)"]
CAN=["Canada"]; US80=["United States of America"]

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



# ------------------------------------------------------------------ cold open (0-10)
art(0, "montgomery_death", "in_center", label="1775")
art(1, "quebec_walls", "pan_right")
mp(2, [(2, -72, 45, 16)], empire=[(2, 1783, US83)], rivals=[(2, 1783, BNA83)], places=[("Quebec", QUE, 2, 3), ("Boston", BOS, 2, 3)],
   routes=[(2, [KEN, (-70.2, 45.4), QUE], 2.5)])
art(4, "montgomery_death", detail="the general", focus=(.62, .62))
art(5, "montgomery_death", detail="the soldiers", focus=(.25, .5))
art(6, "quebec_walls2", "in_center")
art(7, "burn_wash", "in_center")
art(8, "queenston", "in_center")
mp(9, [(9, -95, 48, 70)], empire=[(9, 1938, ["United States"])], rivals=[(9, 1938, CAN + ["Dominion of Newfoundland"])])
art(10, "chart_border", "in_center")
ov("year_title", 0, 1, "Quebec City · December 31st", year=1775)
ov("statement", 3, 3, "The fourteenth colony?")
ov("title_card", 9, 9, "Why isn't Canada part of", "The USA?")

# ------------------------------------------------------------------ THE FOURTEENTH COLONY (11-22)
art(11, "congress1774", "in_center")
mp(12, [(12, -72, 44, 30)], empire=[(12, 1783, US83)], rivals=[(12, 1783, BNA83 + ["Rupert's Land"])],
   labels=[("PROVINCE OF QUEBEC", -77, 48.5, 13, 13), ("THIRTEEN COLONIES", -78, 38, 12, 13)])
art(14, "wolfe", "in_center")
art(16, "georgeiii", "in_center", portrait=True)
art(17, "articles_doc", "in_center")
art(18, "chart_article11", "in_center")
art(21, "congress1774", detail="the delegates", focus=(.55, .5))
art(22, "quebec_city", "in_center")
ov("year_title", 13, 13, "Won from France", year=1763)
ov("year_title", 17, 17, "Articles of Confederation", year=1777)

# ------------------------------------------------------------------ THE LAW THAT CHANGED EVERYTHING (23-31)
art(23, "quebec_city", detail="the town", focus=(.5, .55))
art(24, "georgeiii", detail="the king", focus=(.5, .25))
art(25, "quebec_act", "in_center")
art(26, "quebec_church", "in_center")
art(28, "congress1774", "out")
art(29, "address", "in_center")
art(30, "quebec_church", detail="the church", focus=(.5, .45))
art(31, "quebec_city", "out")
ov("year_title", 25, 25, "The Quebec Act", year=1774)
ov("statement", 26, 27, "Catholic faith · French civil law")
ov("statement", 29, 29, "\"Impiety, bigotry, persecution, murder and rebellion\"")

# ------------------------------------------------------------------ THE INVASION OF 1775 (32-48)
art(32, "congress1774", detail="Congress", focus=(.4, .45))
mp(33, [(33, -72, 44.5, 14)], empire=[(33, 1783, US83)], rivals=[(33, 1783, BNA83)],
   places=[("Montreal", MTL, 34, 39), ("Quebec", QUE, 33, 39), ("Lake Champlain", CHAMP, 34, 34)],
   routes=[(34, [(-73.7, 43.0), CHAMP, MTL], 2.5), (35, [KEN, (-70.2, 45.4), QUE], 3.0)])
art(35, "arnold", "in_center", portrait=True)
art(36, "chart_arnold", "in_center")
art(37, "quebec_walls", "in_center")
art(39, "montgomery_death", "in_center")
art(40, "montgomery", "in_center", portrait=True)
art(41, "arnold", detail="Arnold", focus=(.5, .35))
art(42, "morgan", "in_center", portrait=True)
art(43, "montgomery_death", detail="the fallen", focus=(.5, .7))
art(44, "quebec_walls2", "out")
art(45, "franklin", "in_center", portrait=True)
art(47, "carleton", "in_center", portrait=True)
art(48, "quebec_city", "out")
ov("name_card", 35, 35, "Benedict", "Arnold", "Yes, that Benedict Arnold")
ov("year_title", 39, 39, "December 31st", year=1775)
ov("name_card", 40, 40, "Richard", "Montgomery", "Killed at Quebec")
ov("name_card", 42, 42, "Daniel", "Morgan", "Captured at Quebec")
ov("statement", 43, 43, "About 400 captured")
ov("name_card", 47, 47, "Guy", "Carleton", "Governor of Quebec")

# ------------------------------------------------------------------ THE REFUGEES WHO BUILT CANADA (49-63)
art(49, "yorktown", "in_center")
art(50, "treaty1783", "in_center")
art(52, "loyalists", "in_center")
art(54, "loyalists2", "in_center")
art(55, "chart_loyalists", "in_center")
art(56, "loyalists", detail="the boats", focus=(.4, .6))
mp(57, [(57, -70, 45, 14), (59, -78, 44.5, 14)], empire=[(57, 1800, BNA83)], rivals=[(57, 1800, US83)],
   places=[("Saint John", SJ, 57, 58), ("Kingston", KGN, 59, 59), ("York (Toronto)", YORK, 59, 59)],
   labels=[("NEW BRUNSWICK", -66.5, 46.6, 58, 58), ("UPPER CANADA", -79, 45.4, 59, 59)])
art(60, "loyalists2", detail="the settlers", focus=(.5, .5))
art(61, "simcoe", "in_center", portrait=True)
art(63, "loyalists", "out")
ov("year_title", 50, 50, "Paris", year=1783)
ov("statement", 54, 54, "Loyalists")
ov("year_title", 57, 57, "New Brunswick", year=1784)
ov("year_title", 59, 59, "Upper Canada", year=1791)

# ------------------------------------------------------------------ A MERE MATTER OF MARCHING (64-82)
art(64, "madison", "in_center", portrait=True)
art(65, "impressment", "in_center")
art(67, "ship", "in_center")
mp(68, [(68, -78, 43, 20)], empire=[(68, 1800, US83)], rivals=[(68, 1800, BNA83)])
art(69, "jefferson", "in_center", portrait=True)
art(70, "queenston", detail="the fight", focus=(.5, .5))
art(71, "hull", "in_center", portrait=True)
mp(72, [(72, -82, 42.5, 12)], empire=[(72, 1800, US83)], rivals=[(72, 1800, BNA83)], places=[("Detroit", DET, 72, 72)])
art(73, "queenston", "in_center")
art(74, "brock", "in_center", portrait=True)
art(75, "niagara", "in_center")
mp(77, [(77, -80.5, 43.2, 12)], empire=[(77, 1800, US83)], rivals=[(77, 1800, BNA83)], places=[("York (Toronto)", YORK, 77, 77), ("Lake Erie", ERIE, 78, 78)])
art(78, "perry", "in_center")
art(79, "tecumseh_death", "in_center")
art(81, "burn_wash", "in_center")
art(82, "capitol", "in_center")
ov("year_title", 64, 64, "War of 1812", year=1812)
ov("statement", 69, 69, "\"A mere matter of marching\" · Thomas Jefferson")
ov("name_card", 71, 71, "William", "Hull", "US general")
ov("statement", 72, 72, "Detroit surrendered · August 1812")
ov("year_title", 73, 73, "Queenston Heights", year=1812)
ov("name_card", 74, 74, "Isaac", "Brock", "British general · killed 1812")
ov("year_title", 77, 77, "York (Toronto)", year=1813)
ov("year_title", 81, 81, "Washington", year=1814)

# ------------------------------------------------------------------ THE WAR NOBODY WON (83-93)
art(83, "ghent", "in_center")
mp(86, [(86, -80, 44, 30)], empire=[(86, 1815, CAN)], rivals=[(86, 1815, ["United States"])])
art(88, "fort_mchenry", "in_center")
art(89, "new_orleans", "in_center")
art(90, "brock_death", "in_center")
art(91, "tecumseh", "in_center", portrait=True)
art(92, "secord", "in_center")
art(93, "queenston", "out")
ov("year_title", 83, 83, "Christmas Eve", year=1814)
ov("statement", 85, 85, "Borders changed: none")
ov("name_card", 91, 91, "Tecumseh", "", "Shawnee leader · killed 1813")
ov("name_card", 92, 92, "Laura", "Secord", "Walked ~20 miles · 1813")

# ------------------------------------------------------------------ CLOSE CALLS (94-102)
art(94, "polk", "in_center", portrait=True)
mp(95, [(95, -122, 48, 22)], empire=[(95, 1880, CAN)], rivals=[(95, 1880, US80)],
   labels=[("54° 40′", -131, 54.7, 95, 95), ("49th PARALLEL", -118, 49.6, 96, 96)])
art(98, "fenian", "in_center")
art(99, "confederation", "in_center")
mp(101, [(101, -110, 55, 60)], empire=[(101, 1880, CAN)], rivals=[(101, 1880, US80)])
art(102, "alaska_check", "in_center")
ov("statement", 95, 95, "\"Fifty-four forty or fight!\"")
ov("year_title", 96, 96, "Oregon Treaty", year=1846)
ov("year_title", 98, 98, "Fenian raids", year=1866)
ov("year_title", 99, 99, "Confederation", year=1867)

# ------------------------------------------------------------------ THE SECRET PLAN (103-114)
art(103, "war_plan_red", "in_center")
art(105, "war_plan_red", detail="the plan", focus=(.5, .4))
mp(106, [(106, -72, 44, 26)], empire=[(106, 1938, ["United States"])], rivals=[(106, 1938, CAN)],
   places=[("Halifax", HAL, 107, 109), ("Montreal", MTL, 108, 109)], routes=[(107, [BOS, HAL], 2.0), (108, [(-78, 42.5), (-79.4, 43.7)], 2.0)])
art(110, "ottawa", "in_center")
art(111, "chart_plans", "in_center")
mp(112, [(112, -100, 46, 60)], empire=[(112, 1938, CAN)], rivals=[(112, 1938, ["United States"])],
   places=[("Seattle", SEA, 112, 112), ("Spokane", SPO, 112, 112), ("Albany", ALB, 112, 112)],
   routes=[(112, [(-123, 49.2), SEA], 1.5), (112, [(-117.4, 49.0), SPO], 1.5)])
art(113, "chart_plans", "out")
art(114, "peace_arch", "in_center")
ov("year_title", 104, 104, "War Plan Red", year=1930)
ov("year_title", 112, 112, "Defence Scheme No. 1", year=1921)

# ------------------------------------------------------------------ SO, WHY NOT? (115-128)
art(115, "chart_timeline", "in_center")
art(116, "quebec_church", "out")
art(117, "loyalists", "in_center")
art(118, "montgomery_death", "out")
art(119, "confederation", "out")
art(120, "ottawa", "out")
art(121, "capitol_today", "in_center")
art(122, "parliament", "in_center")
mp(123, [(123, -98, 50, 75)], empire=[(123, 1938, CAN)], rivals=[(123, 1938, ["United States"])])
art(125, "border", "in_center")
art(126, "peace_arch", "out")
art(127, "montgomery_death", detail="Quebec", focus=(.4, .45))
ov("statement", 116, 116, "1 · a better deal")
ov("statement", 117, 117, "2 · the Loyalists")
ov("statement", 118, 118, "3 · two failed invasions")
ov("statement", 119, 119, "4 · a country of its own")
ov("statement", 124, 124, "~5,525 miles")
ov("statement", 127, 128, "Should Canada have joined in 1775?")

CHAPTERS = [("THE FOURTEENTH COLONY", "1775"), ("THE LAW THAT CHANGED EVERYTHING", "1774"), ("THE INVASION OF 1775", "1775 – 1776"),
            ("THE REFUGEES WHO BUILT CANADA", "1783 – 1791"), ("A MERE MATTER OF MARCHING", "1812 – 1814"), ("THE WAR NOBODY WON", "1814 – 1815"),
            ("CLOSE CALLS", "1844 – 1867"), ("THE SECRET PLAN", "1921 – 1930"), ("SO, WHY NOT?", "today")]
music = {"calm": [[11, 31], [49, 63], [94, 102], [115, 128]],
         "pulse": [[0, 10], [32, 48], [64, 82], [103, 114]],
         "hits": [0, 4, 9, 18, 25, 40, 48, 58, 70, 72, 81, 85, 105, 111, 125],
         "drops": [[21, 22], [69, 70], [84, 85]]}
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
plan = {"atlas": {"lon0": -170, "lat0": 22, "lon1": -46, "lat1": 72}, "chapter_map_center": {"lon": -85, "lat": 46},
        "chapter_dates": [{"title": t, "dates": d} for t, d in CHAPTERS],
        "shots": shots, "overlays": sorted(overlays, key=lambda o: o["start"]), "music": music}
(FILM / "plan.json").write_text(json.dumps(plan, indent=1, ensure_ascii=False))
print("skipped", SKIPPED)
print(len(shots), "shots,", len([s for s in shots if s["visual"]["kind"] == "map"]), "maps,", len(idx), "artworks,",
      len(overlays), "overlays")
