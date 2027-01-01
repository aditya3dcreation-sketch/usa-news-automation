"""Shot plan for the Do Kwon film (sentence-cued), written by hand.

Art shots name a key; ART[key] (filled after looking at the candidates) gives file, caption, credit
and focus. Writes film/plan.json.
"""
import json, shutil, sys
from pathlib import Path

FILM = Path("/home/user/usa-news-automation/projects/the-40-billion-dollar-collapse/film")
ART = json.loads((Path(__file__).parent / "kwon_art.json").read_text())

# places
SEO = (126.98, 37.57); SIN = (103.82, 1.35); POD = (19.26, 42.44); DXB = (55.27, 25.2); NYC = (-74.0, 40.71)
STA = (-122.17, 37.43)
KOR = "Korea, Republic of"; MNE = "Montenegro"; USA = "United States"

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



# ------------------------------------------------------------------ cold open (0-19)
art(0, "airport", "in_center", label="2023")
mp(1, [(1, 20, 42, 60), (1, 19.3, 42.5, 5)], empire=[(1, 2010, [MNE])], places=[("Podgorica", POD, 1, 12)])
art(2, "airport2", "pan_right")
art(3, "passport", "in_center")
mp(4, [(4, 37, 34, 44)], places=[("Podgorica", POD, 4, 6), ("Dubai", DXB, 4, 6)], routes=[(4, [POD, DXB], 2.5)])
art(5, "passport", detail="the passports", focus=(.5, .55))
art(7, "airport", detail="the departures hall", focus=(.5, .5))
art(8, "crowd", "in_center")
art(9, "conference", "pan_right")
art(10, "chart_luna", "out")
art(11, "frances", "in_top", portrait=True)
art(12, "seoul", "in_center")
art(13, "chart_value", "out")
art(14, "domino", "in_center")
art(16, "sdny", "in_top")
art(17, "crowd", detail="the believers", focus=(.5, .5))
art(18, "interpol", "in_center")
art(19, "moon", "in_center")
ov("year_title", 0, 1, "March 23rd · Podgorica, Montenegro", year=2023)
ov("statement", 6, 6, "Fake passports")
ov("statement", 9, 9, "The Lunatics")
ov("name_card", 12, 12, "Do", "Kwon", "Founder of Terraform Labs")
ov("statement", 15, 15, "In days")
ov("statement", 16, 16, "\"Fraud on an epic, generational scale\"")
ov("title_card", 19, 19, "Do Kwon and the $40 billion", "Collapse")

# ------------------------------------------------------------------ THE PROMISE (20-39)
mp(20, [(20, 128, 36, 30), (20, 127.2, 37.3, 6)], empire=[(20, 2010, [KOR])], places=[("Seoul", SEO, 20, 21)])
art(21, "seoul2", "pan_right")
art(22, "gangnam", "in_center")
art(23, "stanford", "in_center")
art(24, "stanford", detail="the Main Quad", focus=(.5, .5))
art(25, "server", "pan_right")
art(27, "hongdae", "in_center")
art(28, "bitcoin", "in_center")
art(29, "gangnam", detail="Seoul, 2018", focus=(.5, .45))
art(30, "hongdae2", "in_center")
art(31, "bitcoin2", "in_center")
art(32, "phone_pay", "in_center")
art(33, "dollars", "in_center")
art(35, "phone_pay", detail="the phone", focus=(.5, .5))
art(36, "dollars", detail="the dollar", focus=(.5, .5))
art(38, "wall_street", "in_center")
art(39, "seoul", detail="Seoul", focus=(.5, .55))
ov("year_title", 20, 20, "Seoul, South Korea", year=1991)
ov("statement", 22, 22, "Stanford · computer science")
ov("year_title", 29, 29, "Terraform Labs", year=2018)
ov("name_card", 30, 30, "Daniel", "Shin", "Co-founder of Terraform Labs")
ov("statement", 33, 34, "A stable coin · always $1")
ov("statement", 38, 38, "$1 in a coin · $1 in a bank")

# ------------------------------------------------------------------ THE MACHINE (40-62)
art(40, "diagram_machine", "out")
art(42, "dollars", "pan_right")
art(45, "moon2", "in_center")
art(47, "diagram_machine", "out")
art(50, "bitcoin2", detail="the coin", focus=(.5, .5))
art(51, "wall_street", detail="traders", focus=(.5, .5))
art(53, "diagram_machine", "out")
art(54, "gold", "in_center")
art(56, "server", "out")
art(57, "conference", detail="the pitch", focus=(.5, .5))
art(58, "frances", detail="the critic", focus=(.5, .35))
art(59, "moon2", detail="Luna", focus=(.5, .5))
art(61, "crowd", "pan_right")
art(62, "domino", detail="the first domino", focus=(.3, .5))
ov("statement", 42, 42, "Coin one · UST · $1")
ov("statement", 45, 46, "Coin two · Luna · free to move")
ov("statement", 54, 55, "No bank · no vault")
ov("statement", 57, 57, "Algorithmic stablecoin")
ov("statement", 61, 61, "It only works if people believe")

# ------------------------------------------------------------------ TWENTY PERCENT (63-93)
art(63, "singapore", "in_center")
art(64, "phone_pay", "pan_right")
art(66, "chart_interest", "out")
art(68, "chart_interest", "in_center")
art(70, "dollars", "out")
art(72, "hongdae2", "in_center")
mp(73, [(73, 5, 30, 250)], places=[("Seoul", SEO, 73, 74), ("New York", NYC, 73, 74), ("Singapore", SIN, 73, 74)])
art(74, "moon2", "out")
art(77, "moon2", detail="Luna", focus=(.5, .5))
art(78, "chart_luna", "in_center")
art(79, "chart_value", "in_center")
art(80, "conference", "in_center")
art(82, "crowd", "out")
art(85, "frances", "in_top", portrait=True)
art(87, "gangnam", "pan_right")
art(89, "singapore2", "in_center")
art(90, "bitcoin", detail="bitcoin", focus=(.5, .5))
art(92, "gold", "out")
art(93, "seoul2", "out")
ov("year_title", 64, 64, "Anchor", year=2021)
ov("statement", 75, 76, "Less Luna · higher price")
ov("year_title", 77, 77, "Luna's peak · ~$119", year=2022)
ov("statement", 80, 80, "The king of crypto")
ov("name_card", 85, 85, "Frances", "Coppola", "Economist and critic")
ov("statement", 86, 86, "\"I don't debate the poor\"")
ov("name_card", 89, 90, "Luna", "Foundation Guard", "Terra's reserve fund")
ov("statement", 91, 92, "Billions in bitcoin")

# ------------------------------------------------------------------ THE SECRET (94-108)
art(94, "crowd", detail="the Lunatics", focus=(.5, .5))
art(96, "hongdae", "out")
art(97, "chart_luna", "out")
art(98, "singapore", detail="the office towers", focus=(.6, .45))
art(99, "conference", "out")
art(102, "server", "in_center")
art(103, "sdny2", "in_center")
art(104, "wall_street", "in_center")
art(105, "diagram_machine", "out")
art(106, "dollars", detail="the money", focus=(.5, .5))
art(107, "phone_pay", "out")
art(108, "moon2", "in_center")
ov("year_title", 96, 96, "UST slips", year=2021)
ov("statement", 100, 101, "\"The algorithm worked\"")
ov("statement", 102, 102, "It was not true")
ov("note", 104, 104, "According to prosecutors")
ov("statement", 105, 106, "Not code · a hidden deal")

# ------------------------------------------------------------------ THE RUN (109-144)
art(109, "phone_pay", "in_center", label="2022")
art(111, "dollars", "pan_right")
art(113, "chart_luna", "out")
art(116, "domino", "in_center")
art(117, "hongdae", "out")
art(119, "diagram_spiral", "out")
art(121, "chart_supply", "in_center")
art(123, "bitcoin", "out")
art(124, "gold", detail="the reserve", focus=(.5, .5))
art(125, "diagram_spiral", "in_center")
art(129, "diagram_spiral", "out")
art(130, "seoul", "out")
art(132, "wall_street", "out")
art(133, "phone_pay", detail="the tweet", focus=(.5, .5))
art(134, "singapore2", "out")
art(135, "hongdae2", "pan_right")
art(136, "chart_supply", "out")
art(138, "chart_luna", "in_center")
art(139, "dollars", detail="cents", focus=(.4, .5))
art(140, "server", detail="the chain stops", focus=(.5, .5))
art(141, "bitcoin2", "out")
art(143, "chart_value", "out")
art(144, "domino", "out")
ov("year_title", 109, 109, "Saturday, May 7th", year=2022)
ov("year_title", 122, 122, "Monday, May 9th", year=2022)
ov("statement", 133, 133, "\"Deploying more capital - steady lads\"")
ov("statement", 144, 144, "~$40 billion · in a week")

# ------------------------------------------------------------------ THE DAMAGE (145-167)
art(145, "chart_value", "out")
art(146, "hongdae2", "out")
art(148, "seoul2", "in_center")
art(149, "sdny", "pan_right")
art(150, "phone_pay", "out")
art(151, "sdny2", "out")
art(152, "domino", "pan_right")
art(153, "wall_street", "pan_right")
art(155, "singapore", "out")
art(156, "nyc", "in_center")
art(158, "ftx", "in_center")
art(159, "sbf", "in_top", portrait=True)
art(160, "chart_luna", "out")
art(161, "domino", detail="the first domino", focus=(.3, .5))
mp(162, [(162, 128, 36, 30)], empire=[(162, 2010, [KOR])], places=[("Seoul", SEO, 162, 165)])
art(163, "seoul", "pan_right")
art(164, "gangnam", "out")
art(166, "seoul2", "out")
ov("statement", 147, 148, "Hundreds of thousands of victims")
ov("statement", 149, 149, "Maybe a million")
ov("statement", 151, 151, "$81,000 · down to $13")
ov("statement", 156, 156, "Three Arrows Capital · collapses")
ov("year_title", 158, 158, "FTX collapses", year=2022)
ov("name_card", 159, 159, "Sam", "Bankman-Fried", "Founder of FTX")
ov("statement", 161, 161, "The first domino")

# ------------------------------------------------------------------ NOT ON THE RUN (168-190)
art(168, "server", "pan_right")
art(170, "moon2", "in_center")
art(171, "moon", detail="Terra 2.0", focus=(.55, .45))
art(173, "bitcoin", "in_center")
art(174, "crowd", "out")
mp(176, [(176, 104, 2, 30), (176, 103.8, 1.4, 4)], places=[("Singapore", SIN, 176, 178)])
art(177, "singapore2", detail="Singapore", focus=(.5, .5))
art(178, "sdny", "out")
art(179, "seoul", "in_center")
art(181, "phone_pay", "in_center")
art(183, "singapore", "pan_right")
art(184, "interpol", "in_center")
mp(185, [(185, 20, 25, 300)], places=[("Seoul", SEO, 185, 187), ("Singapore", SIN, 185, 187), ("Podgorica", POD, 185, 187),
                                      ("Dubai", DXB, 185, 187), ("New York", NYC, 185, 187)])
art(186, "passport", "out")
art(187, "singapore2", "out")
art(188, "airport2", "out")
art(189, "sec", "in_center")
art(190, "airport", "in_center")
ov("statement", 171, 171, "Terra 2.0")
ov("statement", 173, 173, "Old chain · Terra Classic")
ov("year_title", 179, 179, "Arrest warrant · Seoul", year=2022)
ov("statement", 181, 182, "\"Not on the run\"")
ov("statement", 184, 185, "Interpol red notice")
ov("statement", 186, 186, "Passport cancelled")
ov("statement", 188, 188, "Where is Do Kwon?")
ov("year_title", 189, 189, "The SEC sues", year=2023)

# ------------------------------------------------------------------ MONTENEGRO (191-212)
mp(191, [(191, 17, 44, 30), (192, 19.2, 42.6, 5)], empire=[(191, 2010, [MNE])], places=[("Podgorica", POD, 191, 194)])
art(193, "airport2", "in_center")
art(194, "passport", detail="the passports", focus=(.5, .5))
art(195, "prison", "in_center")
art(196, "podgorica", "in_center")
art(197, "prison", detail="the cells", focus=(.5, .5))
mp(198, [(198, 30, 38, 200)], places=[("Podgorica", POD, 198, 201), ("Seoul", SEO, 199, 201), ("New York", NYC, 200, 201)],
   routes=[(199, [POD, SEO], 1.8), (200, [POD, NYC], 1.8)])
art(201, "sdny2", "in_center")
art(202, "prison", "out")
art(203, "podgorica", "pan_right")
art(205, "seoul2", "in_center")
art(206, "nyc", "in_center")
art(207, "gangnam", "in_center")
art(208, "wall_street", "in_center")
art(209, "kotor", "pan_right")
art(210, "podgorica", "out")
art(211, "airport", "out")
mp(212, [(212, -30, 42, 110)], places=[("Podgorica", POD, 212, 212), ("New York", NYC, 212, 212)],
   routes=[(212, [POD, NYC], 2.5)])
ov("year_title", 191, 191, "Montenegro", year=2023)
ov("statement", 194, 194, "Costa Rica · Belgium · both fake")
ov("statement", 196, 196, "Four months in prison")
ov("statement", 198, 198, "Two countries want him")
ov("statement", 202, 202, "Decades in prison")
ov("statement", 205, 208, "Korea · America · Korea · America")
ov("year_title", 211, 211, "December 31st · Podgorica", year=2024)

# ------------------------------------------------------------------ THE PLEA (213-225)
art(213, "sdny", "in_center", label="2025")
art(215, "sec", "out")
art(216, "sdny2", "pan_right")
art(217, "chart_value", "out")
art(218, "diagram_machine", "out")
art(219, "sdny", detail="the courthouse", focus=(.5, .4))
art(221, "chart_luna", "out")
art(222, "wall_street", "out")
art(223, "prison", "out")
art(224, "chart_sentence", "in_center")
ov("year_title", 213, 213, "Not guilty", year=2025)
ov("statement", 216, 216, "SEC case · ~$4.5 billion")
ov("year_title", 219, 219, "August 12th · Guilty", year=2025)
ov("statement", 220, 220, "Conspiracy · wire fraud")

# ------------------------------------------------------------------ THE SENTENCE (226-240)
art(226, "nyc", "out", label="2025")
art(228, "sdny2", "in_center")
art(229, "sdny", "out")
art(230, "chart_value", "in_center")
art(232, "dollars", "out")
art(233, "bitcoin2", "out")
art(234, "sdny2", detail="the courtroom", focus=(.5, .45))
art(235, "chart_sentence", "out")
art(236, "prison", "in_center")
art(237, "gold", "out")
mp(239, [(239, 30, 40, 220)], places=[("New York", NYC, 239, 240), ("Seoul", SEO, 239, 240)])
art(240, "seoul", "out")
ov("year_title", 226, 227, "December 11th · New York", year=2025)
ov("name_card", 228, 229, "Paul", "Engelmayer", "U.S. District Judge")
ov("statement", 232, 232, "Real money · not a paper loss")
ov("statement", 234, 234, "\"Utterly unthinkable\"")
ov("statement", 236, 236, "15 years")
ov("statement", 239, 239, "Transfer to Korea · possible")

# ------------------------------------------------------------------ WHAT REMAINS (241-262)
art(241, "moon2", "out")
art(242, "diagram_machine", "out")
art(244, "sdny", "out")
art(246, "crowd", "out")
art(247, "chart_interest", "out")
art(249, "hongdae", "out")
art(251, "wall_street", "out")
art(252, "chart_luna", "out")
art(253, "conference", "out")
art(254, "sec", "out")
art(255, "dollars", "out")
art(256, "gold", "out")
art(258, "server", "out")
art(259, "crowd", "pan_right")
art(260, "chart_value", "out")
art(261, "frances", "out")
art(262, "moon", "out")
ov("statement", 248, 248, "As safe as a dollar · 20% a year")
ov("statement", 255, 255, "Backed by something real")
ov("statement", 262, 262, "Back to earth")

CHAPTERS = [("THE PROMISE", "1991 – 2018"), ("THE MACHINE", "2018 – 2020"), ("TWENTY PERCENT", "2021 – 2022"),
            ("THE SECRET", "May 2021"), ("THE RUN", "May 2022"), ("THE DAMAGE", "2022"),
            ("NOT ON THE RUN", "2022 – 2023"), ("MONTENEGRO", "2023 – 2024"), ("THE PLEA", "2025"),
            ("THE SENTENCE", "December 2025"), ("WHAT REMAINS", "today")]
music = {"calm": [[0, 2], [20, 28], [94, 97], [145, 151], [241, 247], [258, 262]],
         "pulse": [[8, 19], [63, 80], [109, 144], [176, 190], [198, 212], [226, 237]],
         "hits": [6, 13, 19, 102, 129, 142, 161, 190, 211, 219, 236, 262],
         "drops": [[12, 13], [102, 103], [142, 143], [235, 236]]}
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
plan = {"atlas": {"lon0": -128, "lat0": -12, "lon1": 140, "lat1": 64}, "chapter_map_center": {"lon": 60, "lat": 30},
        "chapter_dates": [{"title": t, "dates": d} for t, d in CHAPTERS],
        "shots": shots, "overlays": sorted(overlays, key=lambda o: o["start"]), "music": music}
(FILM / "plan.json").write_text(json.dumps(plan, indent=1, ensure_ascii=False))
print("skipped", SKIPPED)
print(len(shots), "shots,", len([s for s in shots if s["visual"]["kind"] == "map"]), "maps,", len(idx), "artworks,",
      len(overlays), "overlays")
