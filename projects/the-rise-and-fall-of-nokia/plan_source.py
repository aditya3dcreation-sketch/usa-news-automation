"""Shot plan for the Nokia film (sentence-cued), written by hand.

Art shots name a key; ART[key] (filled after looking at the candidates) gives file, caption, credit
and focus. Writes film/plan.json.
"""
import json, sys
from pathlib import Path

FILM = Path("/home/user/usa-news-automation/projects/the-rise-and-fall-of-nokia/film")
ART = json.loads((Path(__file__).parent / "nokia_art.json").read_text())

# places
TAM = (23.76, 61.50); NOK = (23.50, 61.48); HEL = (24.94, 60.17); ESP = (24.66, 60.21); SALO = (23.13, 60.38)
STO = (18.07, 59.33); MOS = (37.62, 55.75); SPB = (30.32, 59.94); BER = (13.40, 52.52); ROM = (12.48, 41.89)
PAR = (2.35, 48.86); BCN = (2.17, 41.39); MUN = (11.58, 48.14); LON = (-0.12, 51.5)

shots, overlays, first = [], [], {}


SKIPPED = []


def art(start, key, push="in_center", portrait=False, depth=False, detail="", focus=None, label=""):
    if key not in ART:
        SKIPPED.append((start, key)); return
    a = ART[key]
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


FIN = "Finland"

# ------------------------------------------------------------------ cold open (0-27)
art(0, "espoo", "in_center", label="2013")
mp(1, [(1, 25, 63, 30), (1, 24.7, 60.3, 3)], empire=[(1, 2010, [FIN])], places=[("Espoo", ESP, 1, -1), ("Helsinki", HEL, 1, -1)])
art(3, "ballmer", "in_top", portrait=True)
art(5, "microsoft", "in_center")
art(7, "chart_share", "out")
art(8, "chart_value", "out")
art(11, "nokia_hq", "pan_right")
art(13, "elop", "in_top", portrait=True)
art(15, "nokia_hq", detail="the headquarters", focus=(.5, .4))
art(18, "nokia3310", "in_center")
art(20, "nokia_mill", "pan_right")
art(21, "rubber_boots", "in_center")
art(22, "nokia1100", "in_center")
art(23, "lumia920", "out")
art(26, "nokia_river", "out")
ov("year_title", 0, 2, "September 3rd · Espoo, Finland", year=2013)
ov("statement", 4, 4, "Microsoft buys Nokia's phones")
ov("statement", 6, 6, "€5.4 billion")
ov("note", 11, 16, "The legend")
ov("statement", 18, 18, "Everything in six years")
ov("title_card", 19, 19, "The rise and fall of", "Nokia")
ov("timeline", 24, 27, year=1865, year_to=2025, eras=[(1865, 1967, "Paper and rubber"), (1967, 1992, "Everything"),
                                                     (1992, 2007, "Phones"), (2007, 2013, "The fall"), (2013, 2025, "Networks")])

# ------------------------------------------------------------------ PART ONE: THE RIVER (28-53)
mp(28, [(28, 22, 58, 50), (30, 26, 63, 24)], empire=[(28, 1865, ["Russian Empire"])],
   places=[("Saint Petersburg", SPB, 28, -1), ("Helsinki", HEL, 30, -1), ("Stockholm", STO, 28, -1)],
   labels=[("Grand Duchy of Finland", 25.5, 63.5, 30, -1)])
art(31, "finnish_forest", "pan_right")
mp(32, [(32, 24, 61.3, 4)], places=[("Tampere", TAM, 32, -1)])
art(33, "tammerkoski", detail="the rapids", focus=(.5, .6))
art(35, "tammerkoski", "pan_right")
mp(37, [(37, 23.6, 61.48, 1.4)], places=[("Tampere", TAM, 37, -1), ("Nokia", NOK, 37, -1)],
   routes=[(37, [TAM, NOK], 2.0)])
art(38, "nokia_river", "in_center")
art(40, "nokia_mill", "in_left")
art(41, "marten", "in_center")
art(43, "mechelin", "in_top", portrait=True)
art(46, "nokia_mill", detail="the mill", focus=(.35, .4))
art(49, "power_plant", "pan_right")
art(50, "power_plant", detail="the power station", focus=(.5, .5))
art(52, "mechelin", detail="the dreamer", focus=(.5, .3))
ov("year_title", 28, 28, "A Finnish river", year=1865)
ov("name_card", 33, 34, "Fredrik", "Idestam", "Mining engineer, founder of Nokia")
ov("statement", 39, 40, "The river gives the name")
ov("note", 41, 42, "Probably")
ov("year_title", 43, 44, "Nokia Ab", year=1871)
ov("name_card", 45, 47, "Leo", "Mechelin", "Co-founder")
ov("statement", 51, 53, "Stay with what works · or push into the new")

# ------------------------------------------------------------------ PART TWO: RUBBER BOOTS (54-77)
art(54, "nokia_town", "out")
art(56, "rubber_boots", "in_left")
art(57, "cable_works", "pan_right")
mp(58, [(58, 24.3, 60.85, 7)], places=[("Nokia", NOK, 58, -1), ("Tampere", TAM, 58, -1), ("Helsinki", HEL, 58, -1)],
   routes=[(58, [NOK, HEL], 2.0)])
art(60, "cable_old", "in_center")
art(62, "nokian_tyres", "in_center")
art(65, "rubber_boots", detail="the boots", focus=(.5, .6))
art(67, "cable_works", detail="the cable works", focus=(.6, .5))
art(69, "nokia_tv", "in_center")
art(70, "rubber_boots", "out")
art(73, "talkman", "in_center")
art(76, "cell_tower", "in_top")
ov("year_title", 60, 61, "Nokia Corporation", year=1967)
ov("statement", 62, 62, "Almost everything")
ov("statement", 71, 71, "For wet feet · not for phones")

# ------------------------------------------------------------------ PART THREE: THE CAR PHONE (78-107)
art(78, "kairamo", "in_top", portrait=True)
mp(80, [(80, 25, 60, 40)], empire=[(80, 1960, [FIN])], rivals=[(80, 1960, ["USSR"])],
   places=[("Helsinki", HEL, 80, -1), ("Moscow", MOS, 80, -1), ("Stockholm", STO, 80, -1)])
art(81, "nokia_tv", detail="the televisions", focus=(.5, .5))
art(84, "nokia_tv", detail="the electronics", focus=(.4, .5))
art(86, "senator", "in_center")
art(89, "senator", detail="the handset", focus=(.5, .5))
art(92, "cityman", "in_center")
art(95, "cityman", detail="the Cityman", focus=(.5, .4))
art(97, "gorbachev", "in_top", portrait=True)
art(99, "cityman", "out")
art(101, "kairamo", detail="Kairamo", focus=(.5, .35))
art(104, "helsinki", "pan_right")
art(106, "nokia_hq", "out")
ov("name_card", 78, 79, "Kari", "Kairamo", "Chief executive, 1977–1988")
ov("statement", 80, 80, "Go global · or disappear")
ov("year_title", 86, 88, "The Mobira Senator", year=1982)
ov("statement", 89, 89, "About 10 kg")
ov("year_title", 92, 94, "The Mobira Cityman", year=1987)
ov("statement", 95, 95, "About 800 g · 24,000 marks")
ov("name_card", 97, 97, "Mikhail", "Gorbachev", "Soviet leader")
ov("statement", 98, 99, "The Gorba")
ov("year_title", 105, 105, "December", year=1988)

# ------------------------------------------------------------------ PART FOUR: THE CRASH (108-130)
mp(108, [(108, 30, 58, 50), (110, 28, 61, 30)], empire=[(108, 1960, ["USSR"]), (110, 1994, ["Russia"])],
   rivals=[(108, 1960, [FIN])], places=[("Helsinki", HEL, 108, -1), ("Moscow", MOS, 108, -1)])
art(112, "helsinki", detail="the banks", focus=(.5, .5))
art(115, "nokia_tv", "out")
art(119, "base_station", "in_center")
art(120, "holkeri", "in_top", portrait=True)
mp(123, [(123, 10, 52, 50)], empire=[(123, 1994, [FIN, "Germany", "Italy", "France", "Sweden", "United Kingdom", "Denmark", "Norway"])],
   places=[("Helsinki", HEL, 123, -1), ("Berlin", BER, 124, -1), ("Rome", ROM, 124, -1), ("Paris", PAR, 124, -1)])
art(126, "ollila", "in_top", portrait=True)
art(129, "nokia1011", "in_center")
ov("year_title", 108, 108, "The Soviet Union collapses", year=1991)
ov("statement", 114, 114, "Unemployment towards 20%")
ov("year_title", 120, 121, "July 1st · the first GSM call", year=1991)
ov("name_card", 120, 120, "Harri", "Holkeri", "Prime minister of Finland")
ov("statement", 123, 124, "GSM", "one standard for many countries")
ov("name_card", 130, 130, "Jorma", "Ollila", "Chief executive from 1992")

# ------------------------------------------------------------------ PART FIVE: FOCUS (131-159)
art(131, "ollila", detail="Ollila", focus=(.5, .35))
art(134, "nokian_tyres", "out")
art(137, "senator", "out")
art(139, "nokia1011", detail="the 1011", focus=(.5, .5))
art(142, "nokia2110", "in_center")
art(143, "tarrega", "in_top", portrait=True)
art(146, "nokia6110", "in_center")
art(148, "nokia6110", detail="the screen", focus=(.5, .35))
art(151, "nokia2110", detail="the keypad", focus=(.5, .6))
art(155, "nokia6110", "out")
art(157, "nokia3310", detail="the classic", focus=(.5, .5))
ov("statement", 132, 132, "Telecoms")
ov("year_title", 139, 140, "The Nokia 1011", year=1992)
ov("year_title", 142, 142, "The Nokia 2110", year=1994)
ov("name_card", 143, 144, "Francisco", "Tárrega", "Composer · Gran Vals, 1902")
ov("year_title", 146, 146, "The Nokia 6110", year=1997)
ov("statement", 148, 148, "Snake")
ov("statement", 151, 154, "Simple · tough · long battery · cheap")
ov("year_title", 155, 156, "Number one in the world", year=1998)

# ------------------------------------------------------------------ PART SIX: THE KING (160-193)
art(160, "nokia3310", "in_center")
art(165, "chart_value", "in_center")
mp(168, [(168, 25, 64, 14)], empire=[(168, 2000, [FIN])], places=[("Helsinki", HEL, 168, -1), ("Espoo", ESP, 168, -1)])
art(169, "chart_finland", "in_center")
art(172, "helsinki", "pan_right")
art(174, "nokia1100", "in_center")
art(177, "nokia1100", detail="the 1100", focus=(.5, .5))
art(181, "communicator2", "in_center")
art(184, "communicator", detail="the Communicator", focus=(.5, .5))
art(187, "symbian", "in_center")
art(189, "nokia_hq", "pan_right")
art(192, "n95", "in_center")
ov("year_title", 160, 160, "The Nokia 3310", year=2000)
ov("statement", 164, 164, "More than 100 million sold")
ov("statement", 166, 167, "~$250 billion", "the most valuable company in Europe")
ov("year_title", 174, 175, "The Nokia 1100", year=2003)
ov("statement", 176, 177, "250 million+", "the best-selling phone ever")
ov("year_title", 178, 180, "The billionth phone", year=2005)
ov("year_title", 184, 186, "The Nokia 9000 Communicator", year=1996)
ov("note", 188, 188, "According to people who worked there")

# ------------------------------------------------------------------ PART SEVEN: JANUARY 9TH (194-219)
art(194, "jobs", "in_top", portrait=True)
art(195, "iphone", "in_center")
art(198, "nokia_hq", detail="Espoo", focus=(.5, .45))
art(199, "iphone", detail="the first iPhone", focus=(.5, .5))
art(203, "chart_2007", "in_center")
art(207, "n95", "in_center")
art(211, "iphone", "out")
art(214, "iphone2", "in_center")
art(215, "htc_dream", "in_center")
art(217, "iphone", detail="the iPhone", focus=(.5, .4))
ov("year_title", 194, 194, "January 9th · San Francisco", year=2007)
ov("name_card", 194, 195, "Steve", "Jobs", "Apple")
ov("year_title", 207, 208, "The Nokia N95", year=2007)
ov("statement", 211, 212, "Not a phone · a computer")
ov("year_title", 214, 215, "App Store · Android", year=2008)
ov("statement", 216, 219, "Two problems")

# ------------------------------------------------------------------ PART EIGHT: THE FEAR (220-267)
art(220, "symbian", "in_center")
art(222, "nokia2110", "out")
art(226, "n97", "in_center")
art(229, "n97", detail="the N97", focus=(.5, .5))
art(231, "aalto", "in_center")
art(236, "nokia_hq", "out")
art(243, "nokia_hq", detail="the tower", focus=(.5, .35))
art(246, "samsung", "in_center")
art(251, "vanjoki", "in_top", portrait=True)
art(252, "finnish_winter", "pan_right")
art(255, "meego", "in_center")
art(259, "htc_dream", "out")
art(261, "iphone", "out")
art(264, "kallasvuo", "in_top", portrait=True)
art(266, "elop", "in_top", portrait=True)
ov("year_title", 226, 226, "The Nokia N97", year=2009)
ov("name_card", 232, 233, "Timo Vuori", "& Quy Huy", "Aalto University · INSEAD")
ov("statement", 236, 236, "Fear")
ov("statement", 240, 241, "Delays became small delays", "problems became challenges")
ov("statement", 243, 244, "Not blind · flinching")
ov("name_card", 251, 251, "Anssi", "Vanjoki", "Nokia executive")
ov("note", 251, 254, "Reported")
ov("name_card", 264, 265, "Olli-Pekka", "Kallasvuo", "Chief executive, 2006–2010")
ov("name_card", 267, 267, "Stephen", "Elop", "Chief executive from September 2010")

# ------------------------------------------------------------------ PART NINE: THE BURNING PLATFORM (268-316)
art(268, "elop", detail="Elop", focus=(.5, .35))
art(269, "oil_platform", "in_center")
art(272, "oil_platform", detail="the platform", focus=(.5, .45))
art(275, "nokia_hq", "out")
art(277, "elop_ballmer", "in_center")
art(281, "microsoft", "out")
art(283, "nokia_hq", detail="the building", focus=(.5, .5))
art(287, "symbian", "out")
art(292, "n9", "in_center")
art(295, "n9", detail="the N9", focus=(.5, .5))
art(299, "meego", "out")
art(300, "lumia800", "in_center")
art(302, "lumia920", "in_center")
art(304, "samsung", "out")
mp(309, [(309, 24, 60.6, 4)], places=[("Salo", SALO, 309, -1), ("Helsinki", HEL, 309, -1), ("Espoo", ESP, 309, -1)])
art(311, "finnish_winter", "pan_right")
art(312, "chart_share", "in_center")
art(313, "elop", detail="Elop", focus=(.5, .35))
ov("statement", 274, 274, "\"We too, are standing on a burning platform\"")
ov("year_title", 277, 279, "February 11th · Windows Phone", year=2011)
ov("statement", 282, 282, "Shares fell ~14%")
ov("statement", 285, 285, "Elopocalypse")
ov("year_title", 293, 293, "The Nokia N9", year=2011)
ov("year_title", 300, 301, "The Lumia range", year=2011)
ov("statement", 307, 308, "Few apps · few buyers · few apps")
ov("note", 313, 314, "No evidence")

# ------------------------------------------------------------------ PART TEN: THE SALE (317-337)
mp(317, [(317, 24.7, 60.3, 3)], places=[("Espoo", ESP, 317, -1), ("Helsinki", HEL, 317, -1)])
art(319, "ballmer", detail="Ballmer", focus=(.5, .35))
art(320, "elop_ballmer", detail="the deal", focus=(.5, .45))
art(322, "microsoft", "in_center")
art(324, "chart_microsoft", "in_center")
art(327, "lumia920", detail="the Lumia", focus=(.5, .5))
art(329, "hmd3310", "in_center")
mp(330, [(330, 13, 48, 52)], places=[("Barcelona", BCN, 330, -1), ("Helsinki", HEL, 330, -1)], routes=[(330, [HEL, BCN], 2.5)])
art(331, "mwc", "in_center")
art(333, "nokia3310", "out")
art(335, "hmd3310", detail="the new 3310", focus=(.5, .5))
ov("year_title", 318, 319, "Microsoft buys the phones", year=2013)
ov("statement", 319, 319, "€5.44 billion")
ov("year_title", 321, 322, "The deal closes", year=2014)
ov("year_title", 329, 329, "HMD Global", year=2016)
ov("year_title", 330, 330, "The 3310 returns", year=2017)
ov("statement", 335, 336, "Nokia lost · The end")

# ------------------------------------------------------------------ PART ELEVEN: THE OTHER NOKIA (338-355)
art(338, "holkeri", detail="the first call", focus=(.5, .4))
art(340, "base_station", "in_center")
art(342, "base_station", detail="the antennas", focus=(.5, .4))
mp(344, [(344, 15, 54, 42)], places=[("Espoo", ESP, 344, -1), ("Munich", MUN, 344, -1), ("Paris", PAR, 345, -1)],
   routes=[(344, [ESP, MUN], 2.0), (345, [ESP, PAR], 2.0)])
art(346, "bell_labs", "in_center")
art(348, "transistor", "in_center")
art(350, "bell_labs", detail="the lab", focus=(.5, .5))
art(352, "nokia_hq", "out")
art(354, "cell_tower", "out")
ov("statement", 341, 342, "The invisible business")
ov("year_title", 344, 344, "Nokia Siemens Networks bought out", year=2013)
ov("year_title", 345, 345, "Alcatel-Lucent · ~€15.6 billion", year=2016)
ov("statement", 347, 347, "Bell Labs")
ov("statement", 353, 353, "4G · 5G")

# ------------------------------------------------------------------ PART TWELVE: WHAT REMAINS (356-388)
mp(356, [(356, 25, 64, 14)], empire=[(356, 2010, [FIN])], places=[("Helsinki", HEL, 356, -1), ("Salo", SALO, 356, -1)])
art(357, "finnish_winter", detail="winter", focus=(.5, .5))
art(361, "slush", "in_center")
art(364, "helsinki", "out")
art(366, "nokia_hq", "out")
art(369, "communicator", "out")
art(371, "symbian", detail="Symbian", focus=(.5, .5))
art(372, "nokia2110", detail="the keypad", focus=(.5, .6))
art(373, "nokia1100", "out")
art(374, "finnish_winter", "out")
art(375, "elop", detail="the CEO", focus=(.5, .35))
art(378, "espoo", "out")
art(381, "nokia3310", "in_center")
art(383, "nokia_river", "pan_right")
art(384, "nokia_mill", "out")
art(385, "rubber_boots", "out")
art(386, "nokia3310", detail="the 3310", focus=(.5, .5))
art(387, "cell_tower", "in_center")
ov("statement", 365, 365, "So what is the lesson?")
ov("statement", 370, 370, "Afraid to break what made it great")
ov("note", 375, 378, "The legend")
ov("statement", 387, 388, "Still here · just not in your pocket")

CHAPTERS = [("THE RIVER", "1865 – 1900s"), ("RUBBER BOOTS", "1898 – 1967"), ("THE CAR PHONE", "1977 – 1988"),
            ("THE CRASH", "1991 – 1992"), ("FOCUS", "1992 – 1998"), ("THE KING", "1996 – 2005"),
            ("JANUARY 9TH", "2007 – 2008"), ("THE FEAR", "2008 – 2010"), ("THE BURNING PLATFORM", "2011 – 2013"),
            ("THE SALE", "2013 – 2017"), ("THE OTHER NOKIA", "2013 – today"), ("WHAT REMAINS", "today")]
music = {"calm": [[0, 2], [11, 17], [28, 36], [105, 107], [356, 364], [375, 382]],
         "pulse": [[18, 27], [119, 130], [139, 156], [160, 180], [194, 206], [268, 291], [319, 327]],
         "hits": [5, 18, 105, 121, 156, 194, 236, 274, 282, 319, 347, 388],
         "drops": [[13, 16], [105, 106], [273, 274], [376, 377]]}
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
plan = {"atlas": {"lon0": -12, "lat0": 34, "lon1": 46, "lat1": 71}, "chapter_map_center": {"lon": 25, "lat": 62},
        "chapter_dates": [{"title": t, "dates": d} for t, d in CHAPTERS],
        "shots": shots, "overlays": sorted(overlays, key=lambda o: o["start"]), "music": music}
(FILM / "plan.json").write_text(json.dumps(plan, indent=1, ensure_ascii=False))
print("skipped", SKIPPED)
print(len(shots), "shots,", len([s for s in shots if s["visual"]["kind"] == "map"]), "maps,", len(idx), "artworks,",
      len(overlays), "overlays")
