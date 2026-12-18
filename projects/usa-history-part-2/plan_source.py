"""Shot plan for USA History Part 2 (1783-1861), sentence-cued, written by hand.

Art shots name a key; ART[key] (picked after looking at the candidates) gives file, caption, credit and focus.
A shot may name fallbacks: art(i, "alamo", alt=("san_jacinto",)) uses the first key that exists.
Maps use the hand-made '@' border shapes from maps/make_borders.py (the snapshots skip 1815-1878).
usage: python3 plan_source.py <art.json>    writes film/plan.json
"""
import json, shutil, sys
from pathlib import Path

FILM = Path(__file__).parent / "film"
ART = json.loads(Path(sys.argv[1]).read_text())

# places (lon, lat)
NEWB=(-74.01,41.50); PHL=(-75.16,39.95); NYC=(-74.0,40.71); BOS=(-71.06,42.36); SPR=(-72.59,42.10); MTV=(-77.09,38.71)
DC=(-77.04,38.90); NOLA=(-90.07,29.95); STL=(-90.20,38.63); CLAT=(-123.88,46.13); BAL=(-76.58,39.26); ALB=(-73.75,42.65)
BUF=(-78.88,42.89); SAN=(-98.49,29.42); SJAC=(-95.09,29.75); MATA=(-97.50,25.88); MEXC=(-99.13,19.43); VERA=(-96.13,19.19)
SUTTER=(-120.89,38.80); SF=(-122.42,37.77); HF=(-77.73,39.32); CHS=(-79.93,32.78); SUMTER=(-79.874,32.752); MONT=(-86.30,32.37)
LAWR=(-95.24,38.97); PIT=(-79.99,40.44); INDT=(-96.5,35.3)
MISS_DOWN = [(-95.2, 47.24), (-94.3, 46.3), (-93.2, 44.95), (-91.8, 44.4), (-91.2, 43.0), (-90.6, 41.5), (-91.4, 40.4), (-90.2, 38.6),
             (-89.15, 37.0), (-89.5, 36.5), (-90.05, 35.15), (-90.6, 34.6), (-91.15, 33.4), (-91.05, 32.3), (-91.4, 31.5), (-91.15, 30.45), NOLA]
LEWIS_CLARK = [STL, (-94.6, 39.1), (-95.9, 41.3), (-96.4, 42.5), (-100.8, 46.8), (-104.0, 48.0), (-111.3, 47.5), (-114.0, 46.6),
               (-116.5, 46.4), (-119.0, 46.2), CLAT]
ERIE = [ALB, (-74.9, 42.9), (-76.15, 43.05), (-77.6, 43.15), BUF]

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


US83 = ["@US1783"]
# ------------------------------------------------------------------ cold open (0-18)
mp(0, [(0, -80, 38.5, 26), (1, -97, 39, 64)],
   empire=[(0, 1783, US83), (1, 1861, ["@US1861"]), (2, 1862, ["@UNION1861"])], rivals=[(2, 1861, ["@CSA1861"])])
art(3, "valleyforge", "in_center")
art(4, "newburgh", "in_center", alt=("valleyforge",), detail="the soldiers", focus=(.3, .6))
mp(5, [(5, -74.8, 40.9, 12)], places=[("Newburgh", NEWB, 5, 8), ("Philadelphia (Congress)", PHL, 5, 8), ("New York", NYC, 5, 8)],
   routes=[(8, [NEWB, (-74.7, 40.8), PHL], 2.0)])
art(9, "washington", "in_center", portrait=True)
art(10, "washington", detail="his face", focus=(.5, .22))
art(11, "valleyforge", detail="Washington", focus=(.62, .45))
art(12, "yorktown", detail="the officers", focus=(.35, .5))
art(13, "yorktown", detail="Washington", focus=(.78, .45))
art(14, "washington", "out")
art(15, "valleyforge", "out")
art(16, "treaty1783", "in_center")
art(17, "declaration", "in_center")
mp(18, [(18, -96, 38, 62)], empire=[(18, 1783, US83)], labels=[("THE UNITED STATES · 1783", -79, 37.5, 18, 18)])
ov("year_title", 0, 1, "Thirteen states", year=1783)
ov("year_title", 4, 5, "Newburgh, New York · March", year=1783)
ov("statement", 8, 8, "Marching on Congress?")
ov("statement", 14, 14, "\u201cI have grown gray in your service\u201d", "and now find myself growing blind")
ov("title_card", 18, 18, "How did 13 broke states take", "a continent?")

# ------------------------------------------------------------------ part one: a country on the edge (19-34)
art(19, "articles_doc", "in_center")
art(20, "articles_doc", detail="the text", focus=(.5, .35))
mp(21, [(21, -76.5, 40.0, 16)], empire=[(21, 1783, US83)],
   labels=[("NEW HAMPSHIRE", -71.6, 43.6, 21, 21), ("MASSACHUSETTS", -72.0, 42.35, 21, 21), ("NEW YORK", -75.5, 42.9, 21, 21),
           ("PENNSYLVANIA", -77.7, 40.9, 21, 21), ("VIRGINIA", -78.6, 37.6, 21, 21), ("NORTH CAROLINA", -79.4, 35.6, 21, 21),
           ("SOUTH CAROLINA", -80.9, 34.0, 21, 21), ("GEORGIA", -83.4, 32.7, 21, 21)])
art(22, "articles_doc", "out")
art(23, "currency", "in_center", alt=("articles_doc",))
art(24, "valleyforge", detail="the army", focus=(.25, .55))
art(25, "currency", detail="the note", focus=(.5, .5), alt=("yorktown",))
art(26, "shays", "in_center", alt=("valleyforge",))
mp(27, [(27, -72.2, 42.2, 12)], empire=[(27, 1783, US83)], places=[("Springfield", SPR, 27, 31), ("Boston", BOS, 27, 31)],
   labels=[("WESTERN MASSACHUSETTS", -72.9, 42.55, 27, 31)])
art(28, "shays", detail="the farmers", focus=(.4, .55), alt=("valleyforge",))
art(29, "springfield", "in_center", alt=("shays", "yorktown"))
art(30, "shays", "out", alt=("yorktown",))
art(31, "yorktown", "out")
art(32, "mount_vernon", "in_center", alt=("washington",))
art(33, "washington", detail="his face", focus=(.5, .25))
art(34, "articles_doc", detail="the signatures", focus=(.5, .8))
ov("note", 19, 20, "The Articles of Confederation")
ov("statement", 22, 22, "No president \u00b7 No courts \u00b7 No taxes")
ov("year_title", 27, 28, "Shays' Rebellion", year=1786)
ov("year_title", 29, 29, "Springfield arsenal · January", year=1787)
ov("name_card", 28, 28, "Daniel", "Shays", "Veteran captain, Continental Army")
ov("statement", 33, 33, "\u201cMortified beyond expression\u201d", "George Washington, 1786")

# ------------------------------------------------------------------ part two: the summer in Philadelphia (35-56)
art(35, "independence_hall", "in_center")
mp(36, [(36, -74.0, 40.9, 12)], empire=[(36, 1783, US83)], places=[("Philadelphia", PHL, 36, 36)], labels=[("RHODE ISLAND", -71.5, 41.65, 36, 36)])
art(37, "articles_doc", "out")
art(38, "convention_stearns", "in_center", alt=("declaration",))
art(39, "madison", "in_center", portrait=True)
art(40, "signing", "in_center")
art(41, "washington", "out")
art(42, "constitution_doc", "in_center")
mp(43, [(43, -76.8, 39.2, 12)], empire=[(43, 1783, US83)],
   labels=[("VIRGINIA", -78.6, 37.6, 43, 44), ("PENNSYLVANIA", -77.7, 40.9, 43, 44), ("DELAWARE", -75.45, 38.95, 43, 44),
           ("NEW JERSEY", -74.55, 40.15, 43, 44), ("MARYLAND", -76.9, 39.35, 43, 44)])
art(45, "convention_stearns", detail="the delegates", focus=(.3, .55), alt=("signing",))
art(46, "constitution_doc", detail="Article I", focus=(.5, .45))
art(47, "slave_auction", "in_center", alt=("cotton", "cotton_gin"))
art(48, "constitution_doc", detail="the text", focus=(.5, .6))
art(49, "constitution_doc", "out")
art(50, "signing", "out")
art(51, "franklin", "in_center", portrait=True)
art(52, "rising_sun", "in_center", alt=("signing",), focus=(.8, .35))
mp(53, [(53, -76.5, 39.5, 15)], empire=[(53, 1783, US83)], places=[("New York", NYC, 53, 55), ("Philadelphia", PHL, 53, 55)])
art(54, "federalist", "in_center")
mp(55, [(55, -73, 42.3, 12)], empire=[(55, 1783, US83)], labels=[("NEW HAMPSHIRE", -71.6, 43.6, 55, 55)])
art(56, "bill_of_rights", "in_center", alt=("constitution_doc",))
ov("year_title", 35, 36, "Philadelphia · May", year=1787)
ov("name_card", 39, 39, "James", "Madison", "Father of the Constitution")
ov("statement", 46, 46, "House: by population", "Senate: two seats for every state")
ov("statement", 48, 48, "Three of every five", "enslaved people counted")
ov("year_title", 50, 50, "September 17th", year=1787)
ov("name_card", 51, 51, "Benjamin", "Franklin", "Age eighty-one")
ov("statement", 52, 52, "A rising sun")
ov("year_title", 55, 55, "The Constitution becomes law", year=1788)
ov("year_title", 56, 56, "The Bill of Rights", year=1791)

# ------------------------------------------------------------------ part three: Mr. President (57-77)
art(57, "inauguration", "in_center", alt=("washington",))
art(58, "washington", detail="his face", focus=(.5, .25))
art(59, "signing", detail="Washington", focus=(.82, .4))
art(60, "hamilton", "in_center", alt=("adams",))
art(61, "hamilton", detail="his face", focus=(.5, .3), alt=("jefferson",))
art(62, "jefferson", "in_center", portrait=True)
art(63, "hamilton", "out", alt=("franklin",))
art(64, "monticello", "in_center")
art(65, "adams", "in_center")
mp(66, [(66, -76.5, 39.6, 12)], empire=[(66, 1783, US83)], places=[("Washington, D.C.", DC, 66, 66), ("Philadelphia", PHL, 66, 66),
   ("New York", NYC, 66, 66)], labels=[("POTOMAC", -77.6, 39.45, 66, 66)])
art(67, "whiskey", "in_center", alt=("washington",))
mp(68, [(68, -77.8, 40.2, 12)], empire=[(68, 1783, US83)], places=[("Pittsburgh", PIT, 68, 70), ("Philadelphia", PHL, 68, 70)],
   routes=[(68, [PHL, (-77.3, 40.3), (-78.8, 40.0), PIT], 3.0)])
art(71, "washington", "out")
art(72, "mount_vernon", "out", alt=("washington",))
art(73, "washington", detail="his face", focus=(.5, .25))
art(74, "sumner", "in_center")
art(75, "adams", detail="his face", focus=(.5, .3))
art(76, "jefferson", "out")
art(77, "capitol_today", "in_center")
ov("year_title", 57, 57, "New York · April 30th", year=1789)
ov("statement", 58, 58, "69 electors \u00b7 69 votes")
ov("name_card", 61, 61, "Alexander", "Hamilton", "Treasury secretary")
ov("name_card", 62, 62, "Thomas", "Jefferson", "Secretary of state")
ov("statement", 65, 65, "Federalists vs Republicans", "the first parties")
ov("year_title", 67, 67, "The Whiskey Rebellion", year=1794)
ov("statement", 68, 68, "~13,000 militia")
ov("statement", 73, 73, "Beware of parties", "and of a split between North and South")
ov("year_title", 75, 75, "Jefferson defeats Adams", year=1800)

# ------------------------------------------------------------------ part four: one city, half a continent (78-95)
mp(78, [(78, -90.5, 37.5, 22), (80, -90.07, 30.2, 4)], empire=[(78, 1783, US83)], places=[("New Orleans", NOLA, 78, 80)],
   labels=[("MISSISSIPPI", -91.6, 36.2, 78, 79)], routes=[(79, MISS_DOWN, 3.0)])
mp(81, [(81, -98, 40, 44)], empire=[(81, 1783, US83)], rivals=[(81, 1802, ["@LOUISIANA"])], labels=[("LOUISIANA", -99, 42, 81, 81)])
art(82, "napoleon", "in_center", portrait=True)
art(83, "monroe", "in_center")
art(84, "haiti", "in_center")
art(85, "napoleon", detail="his face", focus=(.5, .25))
art(86, "napoleon", "out")
art(87, "haiti", detail="the battle", focus=(.4, .55))
art(88, "monroe", detail="his face", focus=(.5, .3))
mp(89, [(89, -90.07, 30.0, 5), (90, -98, 40, 44)], empire=[(89, 1783, US83)], places=[("New Orleans", NOLA, 89, 90)],
   rivals=[(90, 1803, ["@LOUISIANA"])], labels=[("ALL OF LOUISIANA", -99, 42, 90, 90)])
art(91, "chart_louisiana", "in_center")
art(92, "jefferson", detail="his face", focus=(.5, .3))
mp(93, [(93, -96, 40, 50)], empire=[(93, 1803, ["@US1803"])], places=[("New Orleans", NOLA, 93, 93), ("Saint Louis", STL, 93, 93)])
art(94, "lewis", "in_center")
mp(95, [(95, -106, 43, 36)], empire=[(95, 1803, ["@US1803"])], places=[("Saint Louis", STL, 95, 95), ("Fort Clatsop", CLAT, 95, 95)],
   labels=[("ROCKY MOUNTAINS", -110.5, 45.8, 95, 95), ("PACIFIC OCEAN", -128.5, 44.0, 95, 95)], routes=[(95, LEWIS_CLARK, 6.0)])
ov("year_title", 81, 81, "Spain gives Louisiana back to France", year=1800)
ov("name_card", 83, 83, "James", "Monroe", "Sent to Paris")
ov("year_title", 84, 84, "Saint-Domingue (Haiti)", year=1802)
ov("statement", 87, 87, "He wanted money")
ov("year_title", 93, 93, "The Louisiana Purchase", year=1803)
ov("name_card", 94, 94, "Meriwether", "Lewis", "and William Clark")
ov("year_title", 95, 95, "To the Pacific", year=1805)

# ------------------------------------------------------------------ part five: the second war with Britain (96-109)
art(96, "lewis_clark", "out")
art(97, "impressment", "in_center")
art(98, "impressment", detail="the ships", focus=(.35, .5))
art(99, "madison", "in_center", portrait=True)
mp(100, [(100, -80, 43.5, 16)], empire=[(100, 1803, ["@US1803"])], rivals=[(100, 1815, ["Canada"])],
   places=[("Detroit", (-83.05, 42.33), 100, 100), ("Niagara", (-79.07, 43.08), 100, 100)])
art(101, "burn_wash", "in_center")
art(102, "dolley", "in_center", portrait=True)
mp(103, [(103, -76.8, 39.1, 10)], empire=[(103, 1803, ["@US1803"])], places=[("Fort McHenry", (-76.58, 39.263), 103, 103),
   ("Baltimore", (-76.61, 39.29), 103, 103), ("Washington", DC, 103, 103)])
art(104, "fort_mchenry", "in_center", alt=("capitol_today",))
art(105, "madison", detail="his face", focus=(.5, .3))
art(106, "impressment", "out")
art(107, "new_orleans", "in_center")
art(108, "new_orleans", detail="the battle", focus=(.4, .5))
art(109, "jackson", "in_center", portrait=True, alt=("new_orleans",))
ov("year_title", 99, 99, "War with Britain", year=1812)
ov("year_title", 101, 101, "Washington · August", year=1814)
ov("name_card", 102, 102, "Dolley", "Madison", "First lady")
ov("statement", 105, 105, "Christmas Eve, 1814", "a peace that changed almost nothing")
ov("year_title", 107, 107, "New Orleans · January 8th", year=1815)
ov("name_card", 109, 109, "Andrew", "Jackson", "The hero of New Orleans")

# ------------------------------------------------------------------ part six: cotton, canals and Jackson (110-135)
art(110, "cotton_gin", "in_center")
art(111, "cotton", "in_center", alt=("cotton_gin",))
art(112, "slave_auction", "out", alt=("cotton", "cotton_gin"))
art(113, "chart_enslaved", "in_center")
art(114, "chart_enslaved", "out")
mp(115, [(115, -92, 38.5, 26)], empire=[(115, 1819, ["@US1819"])], places=[("Saint Louis", STL, 115, 115)],
   labels=[("MISSOURI", -92.5, 38.0, 115, 115)])
art(116, "chart_senate", "in_center")
mp(117, [(117, -95, 39.5, 46)], empire=[(117, 1819, ["@US1819"])], labels=[("MAINE", -69.2, 45.3, 117, 118), ("MISSOURI", -92.5, 38.0, 117, 118),
   ("36\u00b030' N", -103.5, 37.1, 117, 118), ("SLAVERY BANNED", -100, 43.5, 118, 118)], routes=[(117, [(-89.6, 36.5), (-100.0, 36.5)], 2.5)])
art(119, "jefferson", "out")
art(120, "monticello", "out")
art(121, "erie", "in_center", alt=("chart_population",))
mp(122, [(122, -76.0, 42.0, 12)], empire=[(122, 1819, ["@US1819"])], places=[("Albany", ALB, 122, 123), ("Buffalo", BUF, 122, 123),
   ("New York", NYC, 122, 123)], labels=[("LAKE ERIE", -81.0, 42.2, 122, 123)], routes=[(122, ERIE, 3.0)])
art(124, "chart_population", "in_center")
art(125, "jackson", detail="his face", focus=(.5, .3), alt=("new_orleans",))
art(126, "jackson_inaug", "in_center", alt=("capitol_today",))
art(127, "jackson", "out", alt=("new_orleans",))
mp(128, [(128, -86.5, 33.5, 14)], empire=[(128, 1819, ["@US1819"])],
   labels=[("CHEROKEE", -84.6, 34.9, 128, 128), ("CREEK", -86.0, 32.7, 128, 128), ("CHOCTAW", -89.4, 32.7, 128, 128),
           ("CHICKASAW", -88.9, 34.4, 128, 128), ("SEMINOLE", -81.8, 28.2, 128, 128)])
art(129, "jackson", detail="his face", focus=(.5, .3), alt=("new_orleans",))
mp(130, [(130, -90, 34, 22)], empire=[(130, 1819, ["@US1819"])], labels=[("INDIAN TERRITORY", -97.0, 35.6, 130, 130)],
   routes=[(130, [(-84.6, 34.9), (-87.5, 35.6), (-91.0, 35.2), INDT], 3.0), (130, [(-86.0, 32.7), (-90.0, 33.8), INDT], 3.0),
           (130, [(-89.4, 32.7), (-93.0, 34.3), INDT], 3.0)])
art(131, "sequoyah", "in_center", alt=("constitution_doc",))
art(132, "jackson", "out", alt=("new_orleans",))
mp(133, [(133, -89, 35.5, 16)], empire=[(133, 1819, ["@US1819"])], places=[("Fort Gibson", (-95.25, 35.8), 133, 135)],
   labels=[("CHEROKEE NATION", -84.6, 34.9, 133, 135)], routes=[(133, [(-84.8, 35.0), (-86.8, 36.2), (-88.6, 37.2), (-90.5, 37.3),
   (-92.5, 36.6), (-94.2, 36.2), (-95.25, 35.8)], 5.0)])
ov("year_title", 110, 110, "The cotton gin", year=1793)
ov("year_title", 115, 115, "Missouri asks to join", year=1819)
ov("statement", 119, 119, "\u201cA fire bell in the night\u201d", "Thomas Jefferson, 1820")
ov("year_title", 122, 122, "The Erie Canal opens", year=1825)
ov("year_title", 125, 125, "Jackson elected", year=1828)
ov("year_title", 129, 129, "The Indian Removal Act", year=1830)
ov("year_title", 133, 133, "The Trail of Tears", year=1838)
ov("statement", 134, 134, "~4,000 dead", "estimates vary")

# ------------------------------------------------------------------ part seven: from sea to shining sea (136-158)
mp(136, [(136, -101, 30, 30)], empire=[(136, 1819, ["@US1819"])], rivals=[(136, 1821, ["@MEXICO1821"])],
   labels=[("MEXICO", -102.5, 24.5, 136, 138), ("TEXAS", -98.5, 31.0, 136, 138)])
art(139, "santa_anna", "in_center", portrait=True, alt=("alamo", "san_jacinto"))
mp(140, [(140, -97.0, 29.8, 9)], rivals=[(140, 1821, ["@MEXICO1821"])], places=[("The Alamo, San Antonio", SAN, 140, 141),
   ("San Jacinto", SJAC, 140, 141)])
art(141, "crockett", "in_center", alt=("alamo", "san_jacinto"))
art(142, "san_jacinto", "in_center")
art(143, "san_jacinto", detail="the charge", focus=(.4, .5))
art(144, "santa_anna_surr", "in_center")
art(145, "progress", "in_center", alt=("lewis",))
art(146, "progress", detail="the settlers", focus=(.3, .6), alt=("clark",))
art(147, "progress", "out", alt=("chart_timeline",))
mp(148, [(148, -100, 33, 32)], empire=[(148, 1845, ["@US1845"])], rivals=[(148, 1836, ["@MEXICO1836"])],
   labels=[("TEXAS", -99.0, 31.5, 148, 148), ("MEXICO", -104, 26.0, 148, 148)])
art(149, "polk", "in_center", portrait=True)
mp(150, [(150, -98.3, 27.2, 9)], empire=[(150, 1845, ["@US1845"])], rivals=[(150, 1836, ["@MEXICO1836"])],
   labels=[("NUECES", -98.4, 28.3, 150, 150), ("RIO GRANDE", -99.1, 26.6, 150, 150)], places=[("Matamoros", MATA, 150, 150)])
art(151, "lincoln", "in_center", alt=("polk",))
mp(152, [(152, -100, 24, 22)], empire=[(152, 1845, ["@US1846"])], rivals=[(152, 1836, ["@MEXICO1836"])],
   places=[("Veracruz", VERA, 152, 153), ("Mexico City", MEXC, 152, 153)], routes=[(152, [MATA, (-100.3, 25.67), (-101.0, 25.35)], 2.5),
   (152, [VERA, (-97.4, 19.5), (-98.2, 19.04), MEXC], 3.0)])
art(153, "chapultepec", "in_center")
mp(154, [(154, -108, 34.5, 40)], empire=[(154, 1848, ["@US1848"])], rivals=[(154, 1848, ["@MEXICO1848"])],
   labels=[("CALIFORNIA", -119.5, 37.0, 154, 154), ("NEVADA", -116.8, 39.5, 154, 154), ("UTAH", -111.6, 39.4, 154, 154),
           ("ARIZONA", -112.6, 33.6, 154, 154), ("NEW MEXICO", -105.6, 35.6, 154, 154), ("MEXICO", -103, 25, 154, 154)])
art(155, "grant_young", "in_center", alt=("chart_mexico",))
art(156, "sutter", "in_center", alt=("gold_miners",))
art(157, "gold_miners", "in_center", alt=("sutter",))
mp(158, [(158, -97, 39, 64)], empire=[(158, 1848, ["@US1848"])], labels=[("PACIFIC OCEAN", -128.5, 36.0, 158, 158),
   ("ATLANTIC OCEAN", -68.0, 33.5, 158, 158)])
ov("year_title", 136, 136, "Mexico independent", year=1821)
ov("statement", 138, 138, "Mexico abolishes slavery", "1829")
ov("year_title", 140, 140, "The Alamo · March", year=1836)
ov("name_card", 141, 141, "Davy", "Crockett", "Killed at the Alamo")
ov("name_card", 139, 139, "Antonio López de", "Santa Anna", "President of Mexico")
ov("year_title", 142, 142, "San Jacinto · April", year=1836)
ov("statement", 143, 143, "~18 minutes")
ov("statement", 147, 147, "Manifest Destiny")
ov("year_title", 148, 148, "Texas annexed", year=1845)
ov("name_card", 149, 149, "James", "Polk", "11th president")
ov("year_title", 150, 150, "War with Mexico", year=1846)
ov("name_card", 151, 151, "Abraham", "Lincoln", "Congressman · photographed 1863")
ov("statement", 155, 155, "\u201cOne of the most unjust wars\u201d", "Ulysses Grant, 1885")
ov("year_title", 156, 156, "Gold at Sutter's Mill · January", year=1848)
ov("statement", 157, 157, "~300,000", "rushed to California")

# ------------------------------------------------------------------ part eight: a house divided (159-196)
mp(159, [(159, -97, 38.5, 62)], empire=[(159, 1860, ["@FREE1860"])], rivals=[(159, 1860, ["@SLAVE1860"])],
   labels=[("FREE", -88, 42.5, 160, 160), ("SLAVE", -86.5, 33.0, 160, 160)])
art(161, "clay", "in_center")
art(162, "clay", detail="the Senate", focus=(.45, .5))
art(163, "fugitive", "in_center", alt=("dred_scott",))
art(164, "uncle_tom", "in_center")
art(165, "stowe", "in_center", alt=("uncle_tom",))
mp(166, [(166, -96.5, 39.5, 16)], empire=[(166, 1854, ["@FREE1860"])], rivals=[(166, 1854, ["@KANSAS"])], places=[("Lawrence", LAWR, 166, 169)],
   labels=[("KANSAS", -98.5, 38.5, 166, 169), ("NEBRASKA", -99.8, 41.5, 166, 169), ("MISSOURI", -92.5, 38.0, 166, 169)])
art(167, "douglas", "in_center")
art(168, "kansas", "in_center", alt=("sumner",))
art(170, "sumner", "in_center")
art(171, "sumner", detail="the cane", focus=(.45, .45))
art(172, "dred_scott", "in_center", portrait=True)
art(173, "taney", "in_center")
art(174, "taney", detail="his face", focus=(.5, .3))
art(175, "lincoln", "in_center", alt=("douglas",))
mp(176, [(176, -97, 38.5, 62)], empire=[(176, 1860, ["@FREE1860"])], rivals=[(176, 1860, ["@SLAVE1860"])],
   labels=[("HALF FREE", -88, 42.5, 176, 176), ("HALF SLAVE", -86.5, 33.0, 176, 176)])
art(177, "john_brown2", "in_center")
art(178, "harpers_ferry", "in_center", alt=("john_brown",))
art(179, "john_brown", "in_center")
art(180, "john_brown2", "out")
art(181, "lincoln", detail="his face", focus=(.5, .3), alt=("douglas",))
mp(182, [(182, -90, 34, 30)], empire=[(182, 1860, ["@FREE1860"])], rivals=[(182, 1860, ["@SLAVE1860"])])
mp(183, [(183, -81.0, 33.7, 12), (184, -90, 33, 28)], empire=[(183, 1860, ["@UNION1861"])], rivals=[(183, 1860, ["@SC"]), (184, 1861, ["@CSA1861"])],
   places=[("Charleston", CHS, 183, 183), ("Montgomery", MONT, 184, 184)], labels=[("SOUTH CAROLINA", -80.9, 34.0, 183, 183)])
art(185, "lincoln_inaug", "in_center", alt=("capitol_today",))
art(186, "lincoln", "out", alt=("douglas",))
art(187, "lincoln", detail="his eyes", focus=(.5, .3), alt=("douglas",))
art(188, "sumter", "in_center", alt=("sumner",))
mp(189, [(189, -79.9, 32.8, 4)], empire=[(189, 1861, ["@UNION1861"])], rivals=[(189, 1861, ["@CSA1861"])],
   places=[("Fort Sumter", SUMTER, 189, 189)], labels=[("CHARLESTON", -80.25, 33.0, 189, 189), ("ATLANTIC OCEAN", -79.3, 32.45, 189, 189)])
mp(190, [(190, -80, 38.5, 26), (191, -97, 39, 64)], empire=[(190, 1783, US83), (191, 1861, ["@US1861"])])
art(192, "washington", "out")
art(193, "chart_timeline", "in_center")
art(194, "chart_states", "in_center")
art(195, "sumter", "out", alt=("lincoln",))
mp(196, [(196, -90, 36, 34)], empire=[(196, 1861, ["@UNION1861"])], rivals=[(196, 1861, ["@CSA1861"])],
   labels=[("UNION", -85, 40.5, 196, 196), ("CONFEDERACY", -87.5, 32.5, 196, 196)])
ov("year_title", 161, 161, "The Compromise of 1850", year=1850)
ov("year_title", 164, 164, "Uncle Tom's Cabin", year=1852)
ov("year_title", 166, 166, "Kansas–Nebraska Act", year=1854)
ov("statement", 169, 169, "Bleeding Kansas")
ov("year_title", 170, 170, "The US Senate", year=1856)
ov("name_card", 172, 172, "Dred", "Scott", "Sued for his freedom")
ov("year_title", 173, 173, "Dred Scott v. Sandford", year=1857)
ov("statement", 175, 175, "\u201cA house divided against itself cannot stand\u201d", "Abraham Lincoln, 1858")
ov("year_title", 177, 177, "Harpers Ferry · October", year=1859)
ov("year_title", 181, 181, "Lincoln elected", year=1860)
ov("statement", 182, 182, "Not on the ballot", "in ten southern states")
ov("year_title", 183, 183, "South Carolina secedes", year=1860)
ov("year_title", 184, 184, "The Confederate States", year=1861)
ov("statement", 186, 186, "\u201cWe are not enemies, but friends\u201d", "Abraham Lincoln, March 4th, 1861")
ov("year_title", 189, 189, "Fort Sumter · April 12th, 4:30 a.m.", year=1861)
ov("statement", 191, 191, "34 states \u00b7 31 million people")
ov("statement", 196, 196, "Part three: the Civil War")

CHAPTERS = [("A COUNTRY ON THE EDGE", "1783 – 1787"), ("THE SUMMER IN PHILADELPHIA", "1787 – 1791"), ("MR. PRESIDENT", "1789 – 1801"),
            ("ONE CITY, HALF A CONTINENT", "1802 – 1806"), ("THE SECOND WAR WITH BRITAIN", "1812 – 1815"),
            ("COTTON, CANALS AND JACKSON", "1793 – 1838"), ("FROM SEA TO SHINING SEA", "1821 – 1849"), ("A HOUSE DIVIDED", "1850 – 1861")]
music = {"calm": [[19, 34], [37, 56], [59, 66], [71, 83], [119, 135], [159, 168], [192, 196]],
         "pulse": [[0, 18], [84, 95], [99, 109], [136, 158], [170, 191]],
         "hits": [0, 2, 9, 14, 18, 29, 50, 57, 81, 90, 93, 101, 107, 140, 142, 148, 154, 170, 177, 185, 189],
         "drops": [[17, 18], [117, 118], [188, 189]]}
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
plan = {"atlas": {"lon0": -132, "lat0": 14, "lon1": -60, "lat1": 54}, "chapter_map_center": {"lon": -95, "lat": 38},
        "chapter_dates": [{"title": t, "dates": d} for t, d in CHAPTERS],
        "shots": shots, "overlays": sorted(overlays, key=lambda o: o["start"]), "music": music}
(FILM / "plan.json").write_text(json.dumps(plan, indent=1, ensure_ascii=False))
print("skipped", SKIPPED)
print(len(shots), "shots,", len([s for s in shots if s["visual"]["kind"] == "map"]), "maps,", len(idx), "artworks,",
      len(overlays), "overlays")
