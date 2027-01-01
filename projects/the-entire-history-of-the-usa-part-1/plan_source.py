"""Shot plan for the USA history part 1 film (sentence-cued), written by hand.

Art shots name a key; ART[key] (filled after looking at the candidates) gives file, caption, credit
and focus. Writes film/plan.json.
"""
import json, shutil, sys
from pathlib import Path

FILM = Path("/home/user/usa-news-automation/projects/the-entire-history-of-the-usa-part-1/film")
ART = json.loads((Path(__file__).parent / "usa_art.json").read_text())

# places (lon, lat)
JAM=(-76.78,37.21); PLY=(-70.66,41.96); BOS=(-71.06,42.36); NYC=(-74.0,40.71); PHL=(-75.16,39.95); YOR=(-76.51,37.24)
STA=(-81.31,29.89); ROA=(-75.70,35.91); CAH=(-90.06,38.66); MESA=(-108.49,37.18); QUE=(-71.21,46.81); NOLA=(-90.07,29.95)
FORKS=(-80.0,40.44); LEX=(-71.23,42.45); CON=(-71.35,42.46); TRE=(-74.76,40.22); SAR=(-73.6,43.0); VF=(-75.45,40.1)
SALEM=(-70.9,42.52); LANSE=(-55.53,51.6); SANSAL=(-74.5,24.1); PALOS=(-6.9,37.2); CROAT=(-75.55,35.25); PCOMF=(-76.3,37.0)
NATIVE=["Iroquois","Cherokee","Algonquin","Apache","Navajo","Hopi","Comanche","Crow","Cheyenne","Natchez","Calusa","Huron","Delaware","Nez Perce","Pomo"]
COL1650=["Virginia","Massachusetts Bay","South Carolina"]
BRIT1715=["British American colonies"]
USA=["United States of America"]
# old sentence index (first narration) -> new index (after St. -> Saint merged two sentences)
def N(o):
    if o <= 28: return o
    if o <= 49: return o - 1
    if o <= 51: return 49
    return o - 2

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



def A(o, key, *a, **k): art(N(o), key, *a, **k)
def M(o, views, **k):
    for f in ("empire", "rivals", "routes"):
        if f in k: k[f] = [(N(x[0]),) + tuple(x[1:]) for x in k[f]]
    for f in ("places", "labels"):
        if f in k: k[f] = [tuple(x[:-2]) + (N(x[-2]), N(x[-1])) for x in k[f]]
    mp(N(o), [(N(v[0]),) + tuple(v[1:]) for v in views], **k)
def O(t, a, b, *x, **k): ov(t, N(a), N(b), *x, **k)

# ------------------------------------------------------------------ cold open (old 0-15)
A(0, "yorktown", "in_center", label="1781")
M(1, [(1, -76.5, 37.3, 18)], empire=[(1, 1783, USA)], places=[("Yorktown", YOR, 1, 1)])
A(2, "yorktown", detail="the British officers", focus=(.25, .55))
A(3, "bunkerhill", "in_center")
A(4, "lexington", "in_center")
A(5, "concord", "in_center")
A(6, "yorktown_eng", "pan_right")
A(7, "yorktown", detail="the Americans", focus=(.8, .5))
M(8, [(8, -76, 38, 30), (10, -95, 38, 60)], empire=[(8, 1783, USA)])
A(11, "washington", "in_center", portrait=True)
A(13, "mesaverde", "pan_right")
A(14, "delaware", "in_center")
A(15, "declaration", "out")
O("year_title", 0, 0, "Yorktown, Virginia", year=1781)
O("statement", 4, 5, "Six years earlier · no army")
O("statement", 6, 7, "\"The World Turned Upside Down\" · legend")
O("title_card", 11, 12, "The entire history of", "The USA")
O("statement", 13, 13, "Part one")

# ------------------------------------------------------------------ THE FIRST AMERICANS (16-38)
A(16, "leif", "out")
A(17, "beringia", "in_center")
A(19, "beringia", detail="the land bridge", focus=(.45, .55))
A(21, "beringia2", "in_center")
M(23, [(23, -118, 42, 28)], labels=[("PACIFIC OCEAN", -124, 33, 23, 23)])
M(24, [(24, -95, 38, 70)], empire=[(24, 1500, NATIVE)])
A(26, "mesaverde", "in_center")
A(27, "mesaverde2", "pan_right")
M(28, [(28, -90, 38.6, 26)], places=[("Cahokia", CAH, 28, 32)])
A(30, "monks", "in_center")
A(31, "monks2", "in_center")
A(32, "cahokia", "pan_right")
M(33, [(33, -76, 43, 14)], empire=[(33, 1500, ["Iroquois"])], rivals=[(33, 1500, ["Huron", "Algonquin", "Delaware"])])
A(34, "chart_native", "in_center")
A(36, "secotan", "in_center")
A(37, "secotan2", "in_center")
A(38, "iroquois_lh", "out")
O("year_title", 17, 17, "The Ice Age", year=-13000)
O("statement", 21, 21, "Historians disagree")
O("year_title", 30, 30, "Cahokia", year=1100)

# ------------------------------------------------------------------ STRANGERS FROM THE SEA (39-68)
A(39, "leif", "in_center")
M(40, [(40, -58, 50, 18)], places=[("L'Anse aux Meadows", LANSE, 40, 41)])
A(42, "columbus", "in_center", portrait=True)
M(43, [(43, -40, 30, 75)], places=[("Palos", PALOS, 43, 45), ("San Salvador", SANSAL, 43, 45)],
  routes=[(43, [PALOS, (-17, 28), (-50, 26), SANSAL], 3.0)])
A(44, "leif", "out")
A(46, "staugustine", "pan_right")
M(47, [(47, -84, 31, 18)], empire=[(47, 1600, ["Florida (Spain)"])], places=[("Saint Augustine", STA, 50, 52)],
  routes=[(48, [(-84.3, 30.4), (-84, 34), (-87.5, 34.7), (-90, 35), (-93, 34.5), (-91.2, 33.6)], 3.5)])
A(48, "desoto", "in_center")
A(49, "desoto", detail="de Soto", focus=(.3, .5))
A(52, "staugustine", detail="the walls", focus=(.5, .5))
A(53, "smallpox", "in_center")
A(55, "secotan", detail="the village", focus=(.5, .4))
A(56, "smallpox", detail="the sick", focus=(.4, .6))
A(57, "secotan2", "out")
A(58, "virginia_map", "in_center")
M(59, [(59, -76, 36, 10)], places=[("Roanoke Island", ROA, 59, 66), ("Croatoan", CROAT, 64, 66)])
A(60, "white_ship", "in_center")
A(62, "roanoke", "in_center")
A(64, "croatoan", "in_center")
A(67, "virginia_map", detail="the coast", focus=(.45, .55))
O("year_title", 39, 39, "The Norse in America", year=1000)
O("year_title", 42, 42, "Columbus", year=1492)
O("year_title", 50, 50, "Saint Augustine", year=1565)
O("statement", 53, 54, "Smallpox · measles · influenza")
O("year_title", 59, 59, "Roanoke Island", year=1587)
O("statement", 65, 65, "CROATOAN")

# ------------------------------------------------------------------ JAMESTOWN (69-92)
A(69, "jamestown", "in_center")
M(70, [(70, -76.5, 37.3, 10)], places=[("Jamestown", JAM, 70, 76)], labels=[("VIRGINIA", -78.5, 37.6, 70, 76)])
A(72, "jamestown_fort", "in_center")
A(74, "jamestown", detail="the swamp", focus=(.6, .6))
A(76, "jamestown_fort", "out")
A(77, "powhatan", "in_center")
A(79, "smithmap", "in_center")
A(80, "pocahontas_saves", "in_center")
A(81, "pocahontas", "in_center", portrait=True)
A(82, "chart_starving", "in_center")
A(84, "jamestown", "out")
A(85, "virginia_map2", "in_center")
A(86, "rolfe", "in_center")
A(88, "jamestown_house", "in_center")
A(90, "slaveship", "in_center")
M(91, [(91, -76.3, 37.1, 10)], places=[("Point Comfort", PCOMF, 91, 92), ("Jamestown", JAM, 91, 92)])
A(92, "jamestown_house", "out")
O("year_title", 69, 69, "Jamestown", year=1607)
O("name_card", 77, 78, "Wahunsenacah", "Powhatan", "Paramount chief")
O("name_card", 79, 79, "John", "Smith", "Colonist and captain")
O("statement", 80, 80, "The legend · historians doubt it")
O("name_card", 81, 81, "Pocahontas", "", "c. 1596 – 1617")
O("year_title", 88, 88, "Virginia", year=1619)
O("statement", 90, 90, "\"Twenty and odd\" Africans")

# ------------------------------------------------------------------ A CITY UPON A HILL (93-122)
A(93, "mayflower", "in_center")
M(94, [(94, -70.5, 41.8, 6)], places=[("Cape Cod", (-70.1, 41.9), 94, 96), ("Plymouth", PLY, 96, 98)])
A(95, "pilgrims", "in_center")
A(97, "compact", "in_center")
A(98, "compact", detail="the signatures", focus=(.5, .6))
A(99, "pilgrims", "out")
A(100, "squanto", "in_center")
A(101, "thanksgiving", "in_center")
A(102, "thanksgiving", detail="the feast", focus=(.6, .55))
A(103, "ships1600", "in_center")
A(105, "pilgrims2", "pan_right")
A(106, "chart_population", "in_center")
A(107, "newamsterdam", "in_center")
M(108, [(108, -74, 41, 12)], empire=[(108, 1650, ["New Amsterdam"])], rivals=[(108, 1650, ["Massachusetts Bay", "Virginia"])],
  places=[("New Amsterdam", NYC, 108, 110)])
A(109, "newamsterdam2", "in_center")
A(111, "penn", "in_center")
A(112, "penn", detail="the treaty", focus=(.4, .55))
A(113, "metacom", "in_center")
A(115, "metacom", detail="Metacom", focus=(.5, .35))
A(117, "metacom", "out")
A(118, "salem", "in_center")
A(119, "salem", detail="the accused", focus=(.4, .5))
A(120, "salem2", "in_center")
A(121, "salem2", detail="the hanging", focus=(.55, .45))
M(122, [(122, -76, 38, 22)], empire=[(122, 1715, BRIT1715)], rivals=[(122, 1715, ["Florida (Spain)", "Louisiana"])],
  labels=[("THIRTEEN COLONIES", -78, 39.5, 122, 122)])
O("year_title", 93, 93, "Cape Cod", year=1620)
O("name_card", 100, 100, "Tisquantum", "", "Squanto · Wampanoag")
O("year_title", 101, 101, "Plymouth", year=1621)
O("name_card", 104, 104, "John", "Winthrop", "Governor of Massachusetts Bay")
O("statement", 105, 105, "\"A city upon a hill\"")
O("year_title", 109, 109, "New Amsterdam → New York", year=1664)
O("name_card", 114, 114, "Metacom", "", "\"King Philip\" · Wampanoag")
O("year_title", 118, 118, "Salem, Massachusetts", year=1692)
O("statement", 120, 121, "19 hanged · 1 pressed to death")

# ------------------------------------------------------------------ THE WAR FOR A CONTINENT (123-143)
M(123, [(123, -85, 40, 40), (126, -81, 40.5, 12)], empire=[(123, 1715, BRIT1715)], rivals=[(123, 1715, ["Louisiana"])],
  labels=[("NEW FRANCE", -84, 46, 123, 126)], places=[("Quebec", QUE, 124, 125), ("New Orleans", NOLA, 124, 125), ("Forks of the Ohio", FORKS, 126, 127)])
A(127, "map1763", detail="the Ohio country", focus=(.62, .42))
A(128, "washington_young", "in_center", portrait=True)
A(129, "jumonville", "in_center")
A(130, "jumonville", "out")
A(131, "braddock", "in_center")
A(132, "braddock", detail="the battle", focus=(.5, .5))
A(134, "map1763", "in_center")
A(135, "wolfe", "in_center")
A(136, "wolfe", detail="Wolfe", focus=(.45, .6))
M(137, [(137, -80, 45, 45)], empire=[(137, 1783, USA + ["Quebec", "Rupert's Land", "Acadian Peninsula (UK)"])],
  rivals=[(137, 1783, ["Luisiana", "Viceroyalty of New Spain"])], labels=[("BRITISH NORTH AMERICA", -80, 47, 137, 138)])
A(139, "chart_debt", "in_center")
A(141, "georgeiii", "in_center", portrait=True)
A(142, "map1763b", "out")
O("year_title", 126, 126, "The Ohio Valley", year=1754)
O("name_card", 128, 128, "George", "Washington", "Age 22 · Virginia militia")
O("statement", 131, 131, "\"Set the world on fire\" · Horace Walpole")
O("year_title", 135, 135, "Quebec", year=1759)
O("year_title", 137, 137, "Treaty of Paris", year=1763)
O("name_card", 141, 141, "King", "George III", "King of Great Britain")

# ------------------------------------------------------------------ TAXES AND TEA (144-173)
A(144, "stamp", "in_center")
A(145, "stamp_act", "in_center")
A(146, "stamp_riot", "in_center")
A(148, "liberty_tree", "in_center")
A(150, "stamp_riot", detail="the mob", focus=(.5, .55))
A(152, "georgeiii", "out")
A(154, "massacre", "in_center")
A(155, "massacre", detail="the crowd", focus=(.75, .55))
A(156, "massacre", detail="the soldiers", focus=(.25, .5))
A(158, "attucks", "in_center")
A(160, "teaparty", "in_center")
A(161, "teaparty2", "in_center")
A(162, "teaparty", detail="the chests", focus=(.5, .6))
A(163, "teaparty2", detail="the harbour", focus=(.6, .45))
A(165, "chart_timeline", "in_center")
A(166, "revere", "in_center")
M(167, [(167, -71.5, 42.4, 9)], places=[("Boston", BOS, 167, 172), ("Lexington", LEX, 168, 172), ("Concord", CON, 167, 172)],
  routes=[(166, [BOS, LEX, CON], 3.0)])
A(168, "lexington", "in_center")
A(169, "lexington", detail="the volley", focus=(.35, .55))
A(171, "concord", "in_center")
A(172, "concord", detail="the fight", focus=(.6, .5))
A(173, "lexington", "out")
O("year_title", 144, 144, "The Stamp Act", year=1765)
O("statement", 149, 149, "No taxation without representation")
O("year_title", 154, 154, "Boston", year=1770)
O("name_card", 158, 158, "Crispus", "Attucks", "Killed 5 March 1770")
O("year_title", 161, 161, "Boston harbour", year=1773)
O("statement", 162, 162, "342 chests of tea")
O("year_title", 166, 166, "April 18th", year=1775)

# ------------------------------------------------------------------ INDEPENDENCE (174-209)
A(174, "bunkerhill", "in_center")
A(175, "washington", "in_center", portrait=True)
A(176, "bunkerhill", detail="the battle", focus=(.4, .5))
A(177, "commonsense", "in_center")
A(178, "paine", "in_center", portrait=True)
A(179, "declaration", "in_center")
A(180, "jefferson", "in_center", portrait=True)
A(181, "declaration_doc", "in_center")
A(182, "declaration", detail="the committee", focus=(.4, .55))
A(183, "monticello", "in_center")
A(185, "bunkerhill", "out")
M(186, [(186, -74.5, 40.6, 12)], places=[("New York", NYC, 186, 188), ("Trenton", TRE, 189, 190)], routes=[(186, [NYC, (-74.3, 40.5), TRE], 2.5)])
A(188, "trenton", "in_center", portrait=True)
A(189, "delaware", "in_center")
A(190, "delaware", detail="the boats", focus=(.3, .6))
A(191, "trenton", "out")
A(192, "saratoga", "in_center")
A(193, "franklin", "in_center", portrait=True)
A(194, "valleyforge", "in_center")
A(195, "valleyforge2", "in_center")
A(197, "valleyforge", detail="the camp", focus=(.6, .55))
M(198, [(198, -76.5, 37.8, 12)], empire=[(198, 1783, USA)], places=[("Yorktown", YOR, 198, 202), ("New York", NYC, 198, 200)],
  routes=[(198, [(-74.2, 40.6), (-75.3, 39.7), (-76.4, 38.8), YOR], 3.0)])
A(199, "lafayette", "in_center")
A(200, "yorktown2", "in_center")
A(201, "yorktown_eng", "out")
A(202, "yorktown", "in_center")
A(203, "yorktown", detail="the surrender", focus=(.5, .5))
A(204, "treaty1783", "in_center")
M(205, [(205, -85, 38, 38)], empire=[(205, 1783, USA)], rivals=[(205, 1783, ["Quebec", "Florida (Spain)", "Luisiana"])])
A(206, "washington", "out")
A(207, "franklin", "out")
A(208, "valleyforge", "out")
A(209, "declaration", "out")
O("year_title", 175, 175, "Commander in chief", year=1775)
O("name_card", 178, 178, "Thomas", "Paine", "Common Sense, 1776")
O("year_title", 179, 179, "Philadelphia", year=1776)
O("name_card", 180, 180, "Thomas", "Jefferson", "Age 33")
O("year_title", 189, 189, "Christmas night", year=1776)
O("year_title", 192, 192, "Saratoga", year=1777)
O("statement", 195, 195, "About 2,000 dead · mostly disease")
O("year_title", 198, 198, "Yorktown", year=1781)
O("year_title", 204, 204, "Treaty of Paris", year=1783)
O("statement", 206, 206, "Winning a war ≠ building a country")
O("title_card", 209, 209, "To be continued", "Part Two")

CHAPTERS = [("THE FIRST AMERICANS", "15,000 years ago – 1492"), ("STRANGERS FROM THE SEA", "1000 – 1590"), ("JAMESTOWN", "1607 – 1619"),
            ("A CITY UPON A HILL", "1620 – 1732"), ("THE WAR FOR A CONTINENT", "1754 – 1763"), ("TAXES AND TEA", "1765 – 1775"),
            ("INDEPENDENCE", "1775 – 1783")]
music = {"calm": [[N(x), N(y)] for x, y in [[16, 38], [69, 76], [93, 106], [174, 181], [206, 209]]],
         "pulse": [[N(x), N(y)] for x, y in [[0, 15], [53, 68], [82, 84], [113, 121], [126, 138], [154, 173], [185, 203]]],
         "hits": [N(x) for x in [0, 10, 15, 42, 62, 65, 84, 90, 117, 120, 128, 136, 156, 162, 169, 179, 191, 202, 205]],
         "drops": [[N(x), N(y)] for x, y in [[64, 65], [116, 117], [168, 169], [202, 203]]]}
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
plan = {"atlas": {"lon0": -128, "lat0": 8, "lon1": 0, "lat1": 62}, "chapter_map_center": {"lon": -82, "lat": 38},
        "chapter_dates": [{"title": t, "dates": d} for t, d in CHAPTERS],
        "shots": shots, "overlays": sorted(overlays, key=lambda o: o["start"]), "music": music}
(FILM / "plan.json").write_text(json.dumps(plan, indent=1, ensure_ascii=False))
print("skipped", SKIPPED)
print(len(shots), "shots,", len([s for s in shots if s["visual"]["kind"] == "map"]), "maps,", len(idx), "artworks,",
      len(overlays), "overlays")
