"""Shot plan for USA History Part 3 (1861-1877), sentence-cued, written by hand.

Art shots name a key; ART[key] (picked after looking at the candidates) gives file, caption, credit and focus.
A shot may name fallbacks: art(i, "alamo", alt=("san_jacinto",)) uses the first key that exists.
Maps use the hand-made '@' border shapes from part 2's maps/make_borders.py and maps/add_borders.py.
usage: python3 plan_source.py <art.json>    writes film/plan.json
"""
import json, shutil, sys
from pathlib import Path

FILM = Path(__file__).parent / "film"
ART = json.loads(Path(sys.argv[1]).read_text())

shots, overlays, first = [], [], {}
SKIPPED = []
CHART_USES = {}


def art(start, key, push="in_center", portrait=False, depth=False, detail="", focus=None, label="", alt=()):
    for k in (key,) + tuple(alt):
        if k in ART:
            key = k; break
    else:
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


# places (lon, lat)
WASH=(-77.04,38.90); RICH=(-77.44,37.54); MAN=(-77.47,38.75); APPO=(-78.80,37.38); SUMTER=(-79.874,32.752); HAMP=(-76.33,36.98)
SHILOH=(-88.33,35.15); ANT=(-77.74,39.47); NYC=(-74.0,40.71); WAGNER=(-79.88,32.71); GETT=(-77.23,39.83); VICKS=(-90.88,32.35)
PETE=(-77.40,37.23); ATL=(-84.39,33.75); SAV=(-81.10,32.08); PULASKI=(-87.03,35.20); COLFAX=(-92.69,31.52); PROM=(-112.55,41.62)
FRED=(-77.46,38.30); NOLA=(-90.07,29.95); MEMPHIS=(-90.05,35.15); CHS=(-79.93,32.78); BOS=(-71.06,42.36)
UNION = ["@UNION1861B"]; CSA = ["@CSA11"]
MISS = [(-91.2, 43.0), (-90.6, 41.5), (-91.4, 40.4), (-90.2, 38.6), (-89.15, 37.0), (-89.5, 36.5), (-90.05, 35.15), (-90.6, 34.6),
        (-91.15, 33.4), (-91.05, 32.3), (-91.4, 31.5), (-91.15, 30.45), NOLA]

# ------------------------------------------------------------------ cold open (0-9): triple hook on frame one
mp(0, [(0, -92, 37.5, 44), (1, -79, 38.2, 14)], empire=[(0, 1861, UNION)], rivals=[(0, 1861, CSA)],
   labels=[("THE UNION", -92, 42.5, 0, 0), ("THE CONFEDERACY", -88, 32.0, 0, 0)],
   places=[("Manassas", MAN, 1, 3), ("Washington", WASH, 1, 3)])
art(2, "bull_run", "in_center", alt=("mclean_manassas", "sumter_fire"))
mp(3, [(3, -78.2, 38.1, 5)], empire=[(3, 1861, UNION)], rivals=[(3, 1861, CSA)],
   places=[("Manassas", MAN, 3, 4), ("Appomattox Court House", APPO, 3, 4), ("Richmond", RICH, 3, 4)],
   routes=[(3, [MAN, (-78.1, 38.1), APPO], 2.5)])
art(5, "appomattox", "in_center", alt=("mclean_appomattox", "appomattox_lee"))
art(6, "chart_deaths", "in_center")
art(7, "gettysburg", "in_center", alt=("pickett", "antietam_painting"))
art(8, "lincoln", "in_center", portrait=True)
art(9, "antietam_dead", "in_center", alt=("gettysburg_dead",))
ov("hook", 0, 1, "620,000 dead", "One country")
ov("year_title", 1, 2, "Manassas, Virginia", year=1861)
ov("year_title", 5, 5, "Appomattox Court House", year=1865)
ov("title_card", 9, 9, "America against", "America")

# ------------------------------------------------------------------ part one: the picnic war (10-25)
art(10, "sumter", "in_center", alt=("sumter_fire",))
art(11, "sumter_fire", detail="the fort", focus=(.5, .5), alt=("sumter",))
art(12, "lincoln_1861", "in_center", portrait=True, alt=("lincoln",))
art(13, "volunteers", "in_center", alt=("camp",))
mp(14, [(14, -86, 35.5, 30)], empire=[(14, 1861, UNION)], rivals=[(14, 1861, ["@CSA1861"]), (14.5, 1861, CSA)],
   labels=[("VIRGINIA", -78.6, 37.6, 14, 15), ("NORTH CAROLINA", -79.4, 35.6, 14, 15), ("TENNESSEE", -86.4, 35.8, 14, 15),
           ("ARKANSAS", -92.4, 34.9, 14, 15)],
   places=[("Richmond", RICH, 15, 15), ("Washington", WASH, 15, 15)])
art(16, "richmond_capitol", "in_center", alt=("davis",))
mp(16.5, [(16.5, -83, 38.6, 22)], empire=[(16.5, 1861, UNION)], rivals=[(16.5, 1861, CSA)],
   labels=[("DELAWARE", -75.45, 38.95, 17, 18), ("MARYLAND", -76.9, 39.35, 17, 18), ("KENTUCKY", -85.3, 37.5, 17, 18),
           ("MISSOURI", -92.5, 38.4, 17, 18)])
art(18, "lincoln", detail="his face", focus=(.5, .3))
mp(19, [(19, -77.3, 38.85, 2.6)], empire=[(19, 1861, UNION)], rivals=[(19, 1861, CSA)],
   places=[("Washington", WASH, 19, 23), ("Manassas", MAN, 19, 23)], routes=[(19, [WASH, (-77.25, 38.82), MAN], 3.0)])
art(20, "bull_run", detail="the spectators", focus=(.3, .55), alt=("volunteers",))
art(21, "bull_run", "out", alt=("volunteers",))
art(22, "jackson", "in_center", portrait=True)
art(23, "bull_run", detail="the retreat", focus=(.7, .55), alt=("volunteers",))
art(24, "camp", "in_center", alt=("volunteers",))
art(25, "jackson", "out")
ov("year_title", 10, 10, "Charleston harbour · April", year=1861)
ov("statement", 12, 12, "75,000 men · 90 days")
ov("note", 18, 18, "Attributed")
ov("year_title", 19, 20, "Bull Run · 21 July", year=1861)
ov("name_card", 22, 22, "Thomas", "Jackson", "\u201cStonewall\u201d")
ov("statement", 24, 24, "Nearly 5,000 casualties", "dead, wounded or missing")

# ------------------------------------------------------------------ part two: the bloodiest day (26-43)
art(26, "chart_sides", "in_center")
art(27, "lee", "in_center", alt=("jackson",))
art(28, "monitor", "in_center")
art(29, "monitor", detail="the ironclads", focus=(.5, .55))
mp(30, [(30, -87.5, 35.5, 10)], empire=[(30, 1862, UNION)], rivals=[(30, 1862, CSA)], places=[("Shiloh", SHILOH, 30, 31), ("Memphis", MEMPHIS, 30, 31)])
art(30.5, "shiloh", "in_center", alt=("antietam_painting",))
art(31, "shiloh", detail="the fighting", focus=(.4, .5), alt=("camp",))
art(32, "lee", "in_center", portrait=True, alt=("jackson",))
art(33, "lee", detail="his face", focus=(.5, .3))
mp(34, [(34, -77.6, 39.0, 4.5)], empire=[(34, 1862, UNION)], rivals=[(34, 1862, CSA)],
   places=[("Sharpsburg (Antietam)", ANT, 35, 37), ("Washington", WASH, 34, 37), ("Richmond", RICH, 34, 35)],
   routes=[(35, [(-77.5, 38.3), (-77.56, 39.12), (-77.41, 39.41), ANT], 2.5)])
art(36, "antietam_painting", "in_center")
art(37, "antietam_painting", detail="the battle line", focus=(.4, .5))
art(38, "antietam_bridge", "in_center", alt=("antietam_painting",))
art(39, "antietam_dead", "in_center", alt=("gettysburg_dead",))
art(40, "antietam_dead", detail="the dead", focus=(.5, .6), alt=("gettysburg_dead",))
art(41, "brady", "in_center", alt=("antietam_dead",))
art(42, "lee", "out")
art(43, "lincoln", "out")
ov("year_title", 28, 28, "Hampton Roads · March", year=1862)
ov("year_title", 30.5, 31, "Shiloh · April", year=1862)
ov("statement", 31, 31, "23,000 casualties", "in two days")
ov("name_card", 33, 33, "Robert E.", "Lee", "Commander, Army of Northern Virginia")
ov("year_title", 36, 36, "Antietam · 17 September", year=1862)
ov("statement", 38, 38, "The bloodiest day", "in American history")
ov("statement", 41, 41, "\u201cSomething very like it\u201d", "The New York Times, 1862")

# ------------------------------------------------------------------ part three: forever free (44-59)
art(44, "emancipation_reading", "in_center", alt=("lincoln",))
art(45, "emancipation_doc", "in_center", alt=("emancipation_reading",))
art(46, "emancipation_reading", detail="Lincoln", focus=(.45, .5), alt=("lincoln",))
art(47, "emancipation_doc", detail="the signature", focus=(.6, .8), alt=("lincoln",))
mp(48, [(48, -86, 36.5, 30)], empire=[(48, 1863, UNION)], rivals=[(48, 1863, CSA)],
   labels=[("BORDER STATES: NOT FREED", -86, 39.6, 48, 48), ("FREED ON PAPER", -86, 32.2, 49, 50)])
art(51, "contrabands", "in_center", alt=("usct",))
art(52, "usct", "in_center")
art(53, "chart_usct", "in_center")
art(54, "fort_wagner", "in_center", alt=("usct",))
art(55, "fort_wagner", detail="the charge", focus=(.45, .5), alt=("usct",))
art(56, "carney", "in_center", portrait=True, alt=("usct",))
art(58, "douglass", "in_center", portrait=True)
art(59, "douglass", detail="his face", focus=(.5, .3))
ov("statement", 44, 44, "January 1, 1863", "\u201cthenceforward, and forever free\u201d")
ov("statement", 47, 47, "\u201cIf my name ever goes into history\u2026\u201d", "Abraham Lincoln, 1 January 1863")
ov("year_title", 54, 55, "Fort Wagner · 18 July", year=1863)
ov("name_card", 56, 56, "William", "Carney", "Sergeant, 54th Massachusetts")
ov("statement", 57, 57, "\u201cThe old flag never touched the ground\u201d")
ov("name_card", 58, 58, "Frederick", "Douglass", "Escaped slavery, 1838")

# ------------------------------------------------------------------ part four: three days in July (60-76)
mp(60, [(60, -77.8, 39.0, 6)], empire=[(60, 1863, UNION)], rivals=[(60, 1863, CSA)],
   places=[("Gettysburg", GETT, 61, 62), ("Washington", WASH, 60, 62), ("Fredericksburg", FRED, 60, 61)],
   routes=[(60, [FRED, (-78.0, 38.47), (-78.2, 39.1), (-77.66, 39.94), GETT], 3.5)])
art(62.5, "gettysburg", "in_center", alt=("pickett",))
art(63, "gettysburg", detail="the fighting", focus=(.4, .5), alt=("pickett",))
art(64, "pickett", "in_center", alt=("gettysburg",))
art(65, "pickett", detail="the charge", focus=(.5, .5), alt=("gettysburg",))
art(66, "gettysburg_dead", "in_center", alt=("antietam_dead",))
art(67, "gettysburg", "out", alt=("pickett",))
mp(69, [(69, -84, 36.5, 22)], empire=[(69, 1863, ["@UNION1863"])], rivals=[(69, 1863, ["@CSA_EAST"]), (69, 1863, ["@CSA_WEST"])],
   places=[("Gettysburg", GETT, 69, 71), ("Vicksburg", VICKS, 70, 71)], routes=[(71, MISS, 3.0)])
art(70.5, "vicksburg", "in_center", alt=("grant",))
art(71, "grant", "in_center", portrait=True)
art(72, "gettysburg_crowd", "in_center", alt=("gettysburg_address",))
art(73, "gettysburg_crowd", detail="the crowd", focus=(.5, .5), alt=("gettysburg_address",))
art(74, "gettysburg_address", "in_center", alt=("lincoln",))
art(75, "gettysburg_address", detail="the text", focus=(.5, .4), alt=("lincoln",))
art(76, "lincoln", detail="his face", focus=(.5, .3))
ov("year_title", 62.5, 63, "Gettysburg · 1–3 July", year=1863)
ov("statement", 68, 68, "About 51,000 casualties", "in three days")
ov("year_title", 70.5, 71, "Vicksburg · 4 July", year=1863)
ov("name_card", 71, 71, "Ulysses S.", "Grant", "Union general")
ov("statement", 74, 74, "272 words · about 2 minutes")
ov("statement", 76, 76, "\u201cA new birth of freedom\u201d", "Gettysburg, 19 November 1863")

# ------------------------------------------------------------------ part five: total war (77-92)
art(77, "grant", "in_center")
art(78, "grant", detail="his face", focus=(.5, .3))
mp(79, [(79, -77.5, 38.0, 4)], empire=[(79, 1864, UNION)], rivals=[(79, 1864, CSA)],
   places=[("The Wilderness", (-77.75, 38.31), 79, 82), ("Cold Harbor", (-77.28, 37.59), 79, 82), ("Petersburg", PETE, 82, 83),
           ("Richmond", RICH, 79, 83)],
   routes=[(79, [(-77.75, 38.31), (-77.65, 38.20), (-77.28, 37.59), PETE], 3.5)])
art(80, "cold_harbor", "in_center", alt=("camp",))
art(81, "grant", "out")
art(83, "petersburg", "in_center", alt=("cold_harbor",))
art(84, "election1864", "in_center", alt=("lincoln",))
art(85, "mcclellan", "in_center", portrait=True)
art(86, "sherman", "in_center", portrait=True)
art(86.5, "atlanta", "in_center", alt=("march_sea",))
art(87, "lincoln", "out")
mp(88, [(88, -83, 32.9, 6)], empire=[(88, 1864, UNION)], rivals=[(88, 1864, CSA)],
   places=[("Atlanta", ATL, 88, 92), ("Savannah", SAV, 88, 92)], labels=[("GEORGIA", -83.6, 32.3, 88, 89)],
   routes=[(88, [ATL, (-83.23, 33.08), (-81.95, 32.80), SAV], 4.0)])
art(89, "march_sea", "in_center", alt=("atlanta",))
art(90, "sherman", detail="his face", focus=(.5, .3))
art(91, "savannah", "in_center", alt=("march_sea",))
ov("year_title", 77, 77, "Lieutenant General Grant", year=1864)
ov("statement", 80, 80, "55,000 casualties", "in six weeks")
ov("name_card", 85, 85, "George", "McClellan", "Democratic candidate, 1864")
ov("name_card", 86, 86, "William T.", "Sherman", "Union general")
ov("year_title", 86.5, 87, "Atlanta · 2 September", year=1864)
ov("statement", 90, 90, "\u201cWar is cruelty\u201d", "William T. Sherman, 1864")
ov("statement", 92, 92, "\u201cA Christmas gift\u201d", "telegram to Lincoln, 22 December 1864")

# ------------------------------------------------------------------ part six: five days in April (93-116)
art(93, "house_vote", "in_center", alt=("amendment13",))
art(94, "amendment13", "in_center", alt=("house_vote",))
art(95, "house_vote", detail="the gallery", focus=(.5, .35), alt=("amendment13",))
art(96, "inaugural2", "in_center", alt=("lincoln_1865",))
art(97, "lincoln_1865", "in_center", portrait=True, alt=("lincoln",))
art(98, "petersburg", detail="the lines", focus=(.5, .5), alt=("cold_harbor",))
art(99, "richmond_ruins", "in_center")
art(100, "richmond_ruins", detail="the ruins", focus=(.5, .5))
art(101, "lincoln_1865", "out", alt=("lincoln",))
mp(102, [(102, -78.2, 37.5, 4)], empire=[(102, 1865, UNION)], rivals=[(102, 1865, CSA)],
   places=[("Appomattox Court House", APPO, 102, 103), ("Petersburg", PETE, 102, 103), ("Richmond", RICH, 102, 103)],
   routes=[(102, [PETE, (-77.9, 37.3), (-78.4, 37.35), APPO], 2.5)])
art(103, "appomattox", "in_center", alt=("mclean_appomattox",))
art(104, "appomattox", detail="Grant and Lee", focus=(.5, .5), alt=("appomattox_lee",))
art(105, "appomattox_lee", "in_center", alt=("appomattox",))
art(106, "mclean_appomattox", "in_center", alt=("appomattox",))
art(107, "veterans", "in_center", alt=("camp",))
art(108, "grant", "out")
art(110, "fords_theatre", "in_center", alt=("assassination",))
art(111, "assassination", "in_center")
art(111.5, "booth", "in_center", portrait=True, alt=("assassination",))
art(112, "deathbed", "in_center", alt=("assassination",))
art(113, "funeral_train", "in_center", alt=("lincoln_1865",))
art(114, "veterans", "out", alt=("camp",))
art(115, "chart_deaths", "out")
art(116, "gettysburg_dead", "out", alt=("antietam_dead",))
ov("year_title", 93, 93, "The House · 31 January", year=1865)
ov("statement", 97, 97, "\u201cWith malice toward none\u201d", "Second inaugural, 4 March 1865")
ov("year_title", 99, 99, "Richmond · 2–3 April", year=1865)
ov("year_title", 102, 103, "Appomattox · 9 April", year=1865)
ov("statement", 109, 109, "\u201cOur countrymen again\u201d", "Ulysses S. Grant")
ov("year_title", 110, 110, "Ford's Theatre · 14 April", year=1865)
ov("name_card", 111.5, 111.5, "John Wilkes", "Booth", "Actor")
ov("statement", 116, 116, "About 1 in 50 Americans")

# ------------------------------------------------------------------ part seven: the second founding (117-137)
art(117, "amendment13", "out", alt=("house_vote",))
art(118, "freedmen_school", "in_center", alt=("contrabands",))
art(119, "contrabands", "out", alt=("freedmen_school",))
art(120, "johnson", "in_center", portrait=True)
art(121, "johnson", detail="his face", focus=(.5, .3))
art(122, "nast_worse", "in_center", alt=("klan",))
art(123, "capitol_today", "in_center")
art(124, "freedmens_bureau", "in_center", alt=("freedmen_school",))
art(125, "freedmen_school", detail="the pupils", focus=(.5, .55), alt=("freedmens_bureau",))
art(126, "capitol_today", "out")
art(128, "impeachment", "in_center", alt=("johnson",))
art(129, "impeachment", detail="the Senate", focus=(.5, .5), alt=("johnson",))
art(130, "voting", "in_center", alt=("first_colored_senator",))
art(132, "first_colored_senator", "in_center", alt=("voting",))
art(134, "first_colored_senator", detail="the members", focus=(.5, .45), alt=("voting",))
art(135, "revels", "in_center", portrait=True, alt=("first_colored_senator",))
art(136, "davis", "in_center", portrait=True)
art(137, "chart_timeline", "in_center")
ov("statement", 118, 118, "4,000,000 people", "no longer property")
ov("name_card", 120, 120, "Andrew", "Johnson", "17th president, 1865–1869")
ov("statement", 127, 127, "The 14th Amendment", "citizenship and equal protection")
ov("year_title", 128, 129, "Impeachment", year=1868)
ov("statement", 131, 131, "The 15th Amendment", "the vote, whatever your race")
ov("name_card", 135, 135, "Hiram", "Revels", "Senator from Mississippi, 1870")
ov("name_card", 136, 136, "Jefferson", "Davis", "Senator from Mississippi until 1861")

# ------------------------------------------------------------------ part eight: the unfinished war (138-165)
art(138, "nast_worse", "out", alt=("klan",))
mp(140, [(140, -88, 34.5, 14)], empire=[(140, 1866, ["@L48"])], places=[("Pulaski, Tennessee", PULASKI, 140, 140)])
art(141, "klan", "in_center", alt=("nast_worse",))
art(142, "capitol_today", detail="the dome", focus=(.5, .3))
art(143, "nast_worse", detail="the cartoon", focus=(.5, .5), alt=("klan",))
mp(144, [(144, -92.3, 31.4, 5)], empire=[(144, 1873, ["@L48"])], places=[("Colfax", COLFAX, 144, 145), ("New Orleans", NOLA, 144, 145)])
art(145, "colfax", "in_center", alt=("klan",))
art(146, "chart_timeline", "out")
mp(147, [(147, -86, 34, 24)], empire=[(147, 1876, ["@L48"])], rivals=[(147, 1876, ["@SOUTH1877"])])
art(148, "hayes", "in_center", alt=("tilden",))
art(149, "tilden", "in_center", portrait=True, alt=("hayes",))
mp(150, [(150, -86, 34, 26)], empire=[(150, 1876, ["@L48"])], rivals=[(150, 1876, ["@DISPUTED1876"])],
   labels=[("SOUTH CAROLINA", -80.9, 34.0, 150, 150), ("FLORIDA", -82.4, 28.6, 150, 150), ("LOUISIANA", -92.3, 31.0, 150, 150)])
art(151, "chart_1876", "in_center")
art(151.5, "hayes", "in_center", portrait=True)
art(152, "electoral_commission", "in_center", alt=("capitol_today",))
art(153, "klan", "out", alt=("nast_worse",))
art(155, "veterans", detail="the march", focus=(.5, .5), alt=("camp",))
art(156, "usct", "out")
art(157, "douglass", "out")
mp(158, [(158, -97, 39, 62)], empire=[(158, 1877, ["@L48"])], routes=[(159, [(-74.0, 40.7), (-87.6, 41.9), (-95.9, 41.3), PROM, (-121.5, 38.6), (-122.4, 37.8)], 3.5)])
art(159.5, "golden_spike", "in_center")
art(160, "golden_spike", detail="the crowd", focus=(.5, .5))
art(161, "mclean_appomattox", "out", alt=("appomattox",))
art(162, "appomattox", "out", alt=("appomattox_lee",))
art(163, "lincoln", "in_center")
art(164, "capitol_today", "out")
art(165, "gettysburg", "out", alt=("pickett",))
ov("year_title", 140, 140, "Pulaski, Tennessee", year=1866)
ov("year_title", 144, 145, "Colfax, Louisiana · Easter Sunday", year=1873)
ov("year_title", 148, 149, "The disputed election", year=1876)
ov("name_card", 149, 149, "Samuel", "Tilden", "Democrat · won the popular vote")
ov("name_card", 151.5, 151.5, "Rutherford B.", "Hayes", "Republican · 19th president")
ov("statement", 153, 153, "Reconstruction is over", "April 1877")
ov("year_title", 159.5, 160, "Promontory Summit, Utah", year=1869)
ov("title_card", 165, 165, "Part four:", "the gilded age")

CHAPTERS = [("THE PICNIC WAR", "1861"), ("THE BLOODIEST DAY", "1861 – 1862"), ("FOREVER FREE", "1862 – 1863"),
            ("THREE DAYS IN JULY", "1863"), ("TOTAL WAR", "1864"), ("FIVE DAYS IN APRIL", "1865"),
            ("THE SECOND FOUNDING", "1865 – 1870"), ("THE UNFINISHED WAR", "1866 – 1877")]
music = {"calm": [[10, 18], [26, 33], [44, 53], [72, 77], [93, 97], [117, 137], [155, 165]],
         "pulse": [[0, 9], [19, 25], [34, 41], [54, 57], [60, 71], [77, 92], [98, 113], [138, 153]],
         "hits": [0, 2, 5, 9, 21, 24, 36, 38, 44, 54, 57, 62, 64, 68, 70, 86, 92, 98, 102, 111, 115, 128, 141, 144, 152, 163],
         "drops": [[8, 9], [112, 113], [153, 154]]}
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
plan = {"atlas": {"lon0": -132, "lat0": 14, "lon1": -60, "lat1": 54}, "chapter_map_center": {"lon": -84, "lat": 36},
        "chapter_dates": [{"title": t, "dates": d} for t, d in CHAPTERS],
        "shots": shots, "overlays": sorted(overlays, key=lambda o: o["start"]), "music": music}
(FILM / "plan.json").write_text(json.dumps(plan, indent=1, ensure_ascii=False))
print("skipped", SKIPPED)
print(len(shots), "shots,", len([s for s in shots if s["visual"]["kind"] == "map"]), "maps,", len(idx), "artworks,",
      len(overlays), "overlays")
