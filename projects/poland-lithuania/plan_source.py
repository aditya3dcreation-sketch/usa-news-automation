"""Shot plan for "Europe's Biggest Country Vanished From the Map. How?" (Poland-Lithuania, 1384-1918), sentence-cued, written by hand.

Art shots name a key; ART[key] (picked after looking at the candidates) gives file, caption, credit and focus.
A shot may name fallbacks: art(i, "alamo", alt=("san_jacinto",)) uses the first key that exists.
Maps use the hand-made '@' border shapes from maps/make_borders.py (no snapshot between 1783 and 1800).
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
KRK=(19.94,50.06); WAW=(21.01,52.23); VNO=(25.28,54.69); GRUN=(20.09,53.48); LUB=(22.57,51.25); KIR=(24.35,56.86); RIGA=(24.11,56.95)
SMO=(32.05,54.78); KLU=(35.0,55.6); MOS=(37.62,55.75); VIE=(16.37,48.21); KYIV=(30.52,50.45); GRO=(23.83,53.68); RAC=(20.2,50.33)
GDN=(18.65,54.35); MALB=(19.03,54.04); SPB=(30.32,59.94); LVIV=(24.03,49.84); BAR=(27.67,49.07); MACI=(21.56,51.69); CZE=(19.12,50.81)
ZAP=(35.1,47.8); PAR=(2.35,48.86); BERLIN=(13.4,52.52)
CW = ["Polish–Lithuanian Commonwealth"]
POWERS = ["Prussia", "Russian Empire", "Austrian Empire"]
V_CW = (25.5, 52.5, 50)        # the whole Commonwealth
V_PART = (24.0, 52.3, 38)      # partitions

# ------------------------------------------------------------------ cold open (0-11)
mp(0, [(0, V_CW[0], V_CW[1], V_CW[2])], empire=[(0, 1650, CW), (2, 1800, ["Poland"])], rivals=[(2, 1800, POWERS)],
   labels=[("PRUSSIA", 13.6, 52.9, 2, 2), ("RUSSIA", 33.5, 56.5, 2, 2), ("AUSTRIA", 17.0, 48.3, 2, 2)])
art(1, "plumb_cake", "in_center")
art(2, "plumb_cake", detail="the three crowns", focus=(.5, .4))
art(3, "rejtan", "in_center")
art(4, "rejtan", detail="the deputies", focus=(.35, .4))
art(5, "rejtan_d", "in_center")
art(6, "rejtan", detail="Rejtan", focus=(.72, .7))
art(7, "rejtan_d", "out")
art(8, "lublin", "in_center")
art(9, "vienna", "in_center")
art(10, "const", "in_center")
mp(11, [(11, V_CW[0], V_CW[1], V_CW[2])], empire=[(11, 1650, CW), (11.6, 1800, ["Poland"])])
ov("year_title", 0, 0, "Erased", year=1795)
ov("statement", 6, 7, "\u201cNie pozwalam\u201d", "I do not allow")
ov("title_card", 11, 11, "Europe's biggest country", "vanished from the map. How?")

# ------------------------------------------------------------------ part one: the pagan and the queen (12-31)
art(12, "baptism", "in_center")
art(13, "jadwiga", "in_center", portrait=True)
art(14, "jadwiga", detail="her crown", focus=(.5, .18))
art(15, "jadwiga", "out")
mp(16, [(16, 22.5, 53.5, 38)], empire=[(16, 1300, ["Lithuania"])], rivals=[(16, 1300, ["Teutonic Knights"])],
   places=[("Kraków", KRK, 16, 17), ("Vilnius", VNO, 16, 17)],
   labels=[("POLAND", 19.0, 51.5, 16, 17), ("LITHUANIA", 29.0, 53.0, 16, 17), ("TEUTONIC KNIGHTS", 16.8, 55.4, 16, 17)])
art(18, "jagiello", "in_center", portrait=True)
art(19, "krewo", "in_center")
art(20, "baptism", detail="the baptism", focus=(.45, .55))
art(21, "baptism", "out")
art(22, "jagiello", detail="his face", focus=(.5, .25))
art(23, "baptism", detail="the crowd", focus=(.7, .5))
mp(24, [(24, 23.5, 53.0, 40)], empire=[(24, 1400, ["Poland-Lithuania"])], rivals=[(24, 1400, ["Teutonic Knights"])],
   places=[("Kraków", KRK, 24, 27), ("Vilnius", VNO, 24, 27), ("Marienburg (Malbork)", MALB, 26, 27)],
   labels=[("POLAND–LITHUANIA", 26.0, 52.0, 24, 25), ("TEUTONIC KNIGHTS", 20.0, 55.0, 26, 27), ("BALTIC SEA", 18.0, 56.0, 26, 27)])
art(28, "jagiello_pray", "in_center")
mp(29, [(29, 20.3, 53.6, 20)], empire=[(29, 1400, ["Poland-Lithuania"])], rivals=[(29, 1400, ["Teutonic Knights"])],
   places=[("Grunwald", GRUN, 29, 29), ("Marienburg", MALB, 29, 29)])
art(30, "grunwald", "in_center")
art(31, "grunwald", detail="Vytautas", focus=(.5, .35))
art(30.5, "grunwald", detail="the Grand Master", focus=(.32, .55))
ov("name_card", 13, 13, "Jadwiga", "of Poland", "Crowned \u201cking\u201d at ten")
ov("year_title", 14, 14, "Kraków", year=1384)
ov("name_card", 18, 18, "Jogaila", "Grand Duke of Lithuania", "King W\u0142adys\u0142aw II Jagie\u0142\u0142o")
ov("year_title", 23, 23, "Baptism and wedding", year=1386)
ov("year_title", 28, 28, "Grunwald \u00b7 July 15th", year=1410)

# ------------------------------------------------------------------ part two: two nations, one crown (32-64)
art(32, "sigismund_aug", "in_center", portrait=True)
art(33, "lublin", "in_center")
art(34, "lublin", detail="the oath", focus=(.45, .5))
art(35, "sigismund_aug", detail="the king", focus=(.5, .3))
art(36, "lublin", detail="the Sejm", focus=(.2, .45))
art(38, "lublin", "out")
art(39, "const_series", "in_center")
art(41, "warsaw_bellotto", "in_center")
mp(42, [(42, 26.5, 51.5, 56)], empire=[(42, 1600, ["Poland-Lithuania"])],
   places=[("Kraków", KRK, 43, 45), ("Warsaw", WAW, 43, 45), ("Vilnius", VNO, 43, 45), ("Kyiv", KYIV, 43, 45), ("Moscow", MOS, 45, 45)],
   labels=[("BALTIC SEA", 18.5, 56.3, 44, 44), ("BLACK SEA", 34.0, 43.5, 44, 44)])
art(43.5, "chart_size", "in_center")
art(46, "lisowczycy", "in_center")
art(47, "chocim", "in_center")
art(48, "election", "in_center")
art(50, "election", detail="the nobles", focus=(.3, .7))
art(51, "lisowczycy", detail="the riders", focus=(.4, .5))
art(53, "election", detail="the crowd", focus=(.7, .75))
art(54, "sigismund_death", "in_center")
art(55, "election", "out")
mp(56, [(56, 21.0, 52.2, 20)], empire=[(56, 1600, ["Poland-Lithuania"])], places=[("Warsaw", WAW, 56, 56), ("Kraków", KRK, 56, 56)])
art(57, "henry", "in_center", portrait=True)
art(58, "henry", detail="the prince", focus=(.5, .35))
mp(59, [(59, 11.0, 50.0, 52)], empire=[(59, 1600, ["Poland-Lithuania"])], places=[("Kraków", KRK, 59, 60), ("Paris", PAR, 59, 60)],
   routes=[(59, [KRK, (17.0, 50.4), (12.5, 50.0), (8.0, 49.2), PAR], 3.5)])
art(61, "confed", "in_center")
art(62, "confed", detail="the seals", focus=(.5, .8))
art(63, "confed", "out")
art(64, "election", detail="the field", focus=(.5, .4))
ov("year_title", 33, 33, "The Union of Lublin", year=1569)
ov("statement", 35, 38, "One king \u00b7 One Sejm \u00b7 One currency", "Two nations")
ov("statement", 40, 40, "Rzeczpospolita", "\u201cthe common thing\u201d \u00b7 the republic")
ov("statement", 51, 52, "About one in ten", "was a noble")
ov("year_title", 56, 56, "The first free election", year=1573)
ov("name_card", 57, 57, "Henry", "of Valois", "King of Poland for five months")
ov("year_title", 61, 61, "The Warsaw Confederation", year=1573)
ov("statement", 63, 63, "No one persecuted", "for their faith")

# ------------------------------------------------------------------ part three: the winged hussars (65-83)
art(65, "batory", "in_center")
art(66, "hussar", "in_center", portrait=True)
art(67, "hussar", detail="the wings", focus=(.45, .25))
mp(68, [(68, 24.3, 56.6, 20)], empire=[(68, 1600, ["Poland-Lithuania"])], rivals=[(68, 1600, ["Sweden"])],
   places=[("Kircholm", KIR, 68, 68), ("Riga", RIGA, 68, 68)], labels=[("GULF OF RIGA", 23.3, 57.6, 68, 68)])
art(69, "lisowczycy", "out")
art(70, "chocim", detail="the charge", focus=(.4, .5))
mp(71, [(71, 33.0, 55.0, 28)], empire=[(71, 1600, ["Poland-Lithuania"])], rivals=[(71, 1600, ["Tsardom of Muscovy"])],
   places=[("Smolensk", SMO, 71, 73), ("Klushino", KLU, 71, 73), ("Moscow", MOS, 72, 73)],
   routes=[(71, [SMO, (33.5, 55.2), KLU], 2.0), (72, [KLU, (36.3, 55.7), MOS], 2.0)])
art(73, "szujscy", "in_center")
art(74, "szujscy", detail="the captive tsar", focus=(.6, .5))
mp(75, [(75, 19.0, 49.5, 24)], empire=[(75, 1650, CW)], rivals=[(75, 1650, ["Ottoman Empire"])],
   places=[("Vienna", VIE, 75, 77), ("Warsaw", WAW, 77, 77)], routes=[(77, [WAW, KRK, (18.3, 49.4), (16.6, 48.35)], 3.0)])
art(76, "kahlenberg", "in_center")
art(77.5, "sobieski", "in_center", portrait=True)
art(78, "vienna_brandt", "in_center")
art(79, "vienna_brandt", detail="the charge", focus=(.35, .5))
art(80, "vienna", detail="the king", focus=(.66, .4))
art(81, "vienna", "out")
art(82, "kahlenberg", "out")
art(83, "bielany", "in_center")
ov("name_card", 66, 66, "The winged", "hussars", "Polish heavy cavalry")
ov("year_title", 68, 68, "Kircholm", year=1605)
ov("statement", 68.5, 68.5, "4,000 against", "almost three times as many")
ov("year_title", 71, 71, "Klushino", year=1610)
ov("year_title", 73, 73, "Poles in the Kremlin", year=1610)
ov("year_title", 75, 75, "Vienna \u00b7 September 12th", year=1683)
ov("name_card", 77.5, 77.5, "Jan III", "Sobieski", "King of Poland, 1674 \u2013 1696")
ov("statement", 81, 81, "\u201cVenimus, vidimus, Deus vicit\u201d", "We came, we saw, God conquered")

# ------------------------------------------------------------------ part four: the deluge (84-96)
art(84, "khmel", "in_center", portrait=True)
mp(85, [(85, 30.0, 50.0, 30)], empire=[(85, 1650, CW)], rivals=[(85, 1650, ["Tsardom of Muscovy"])],
   places=[("Kyiv", KYIV, 85, 85), ("Lviv", LVIV, 85, 85), ("Zaporizhzhia", ZAP, 85, 85)],
   routes=[(85, [ZAP, (33.0, 49.0), KYIV, (27.0, 50.0), LVIV], 3.0)])
mp(86, [(86, 20.0, 53.5, 34)], empire=[(86, 1650, CW)], rivals=[(86, 1650, ["Sweden"])],
   places=[("Warsaw", WAW, 87, 89), ("Kraków", KRK, 88, 89)],
   routes=[(87, [(14.6, 53.4), (17.0, 52.9), WAW], 2.5), (88, [WAW, (20.6, 51.2), KRK], 2.0)])
art(90, "bielany", detail="the king", focus=(.5, .4))
art(91, "jasna", "in_center")
art(92, "khmel", "out")
art(93, "jasna", detail="the monastery", focus=(.5, .7))
mp(94, [(94, 31.0, 51.5, 30)], empire=[(94, 1715, CW)], rivals=[(94, 1715, ["Tsardom of Muscovy"])],
   places=[("Kyiv", KYIV, 94, 96), ("Moscow", MOS, 95, 96)], labels=[("DNIEPER", 31.4, 49.2, 94, 96)])
ov("name_card", 84, 84, "Bohdan", "Khmelnytsky", "Cossack hetman")
ov("year_title", 85, 85, "The Cossack rising", year=1648)
ov("year_title", 87, 87, "The Deluge", year=1655)
ov("statement", 93, 93, "Perhaps a quarter", "of its people lost")
ov("year_title", 94, 94, "The Truce of Andrusovo", year=1667)

# ------------------------------------------------------------------ part five: I do not allow (97-117)
art(97, "rejtan", detail="the hall", focus=(.5, .3))
art(98, "rejtan_king", "in_center")
art(99, "rejtan", detail="the deputies", focus=(.3, .45), alt=())
art(100, "lublin", detail="the deputies", focus=(.75, .5))
art(101, "rejtan_d", detail="his face", focus=(.5, .35))
art(103, "rejtan", "out")
art(104, "const_series", detail="the Sejm", focus=(.3, .5))
art(106, "rejtan_d", "out")
art(107, "election", detail="the Sejm", focus=(.5, .55))
art(108, "warsaw_bellotto", detail="the street", focus=(.5, .6))
art(110, "plumb_cake", detail="the cake", focus=(.5, .65))
art(112, "stanislaw_hour", "in_center")
art(115, "chart_armies", "in_center")
art(116, "lisowczycy", detail="the nobles", focus=(.6, .45))
art(117, "plumb_cake", "out")
ov("name_card", 100, 100, "W\u0142adys\u0142aw", "Sici\u0144ski", "Deputy from Upita, Lithuania")
ov("year_title", 100.5, 100.5, "The Sejm", year=1652)
ov("statement", 101, 101, "\u201cNie pozwalam\u201d", "I do not allow")
ov("statement", 104, 105, "Liberum veto", "the free veto")
ov("statement", 109, 109, "Why fight Poland", "when you could pay one deputy?")
ov("statement", 113, 114, "No new taxes", "So no army")
ov("statement", 116, 116, "\u201cThe Golden Freedom\u201d")

# ------------------------------------------------------------------ part six: she wept, but she took (118-133)
art(118, "catherine", "in_center", portrait=True)
art(119, "stanislaw", "in_center", portrait=True)
art(120, "election", "in_center")
art(121, "catherine", detail="her face", focus=(.5, .25))
art(122, "stanislaw", detail="his face", focus=(.5, .25))
art(123, "rejtan_king", "out")
art(124, "warsaw_bellotto", "out")
art(125, "bar", "in_center")
art(127, "bar", detail="the confederates", focus=(.4, .5))
mp(128, [(128, V_PART[0], V_PART[1], V_PART[2])], empire=[(128, 1715, CW), (129, 1783, ["Poland"])], rivals=[(129, 1783, ["@PL_TAKEN1772"])],
   labels=[("PRUSSIA", 16.0, 53.6, 129, 130), ("RUSSIA", 31.5, 55.8, 129, 130), ("AUSTRIA", 22.5, 48.6, 129, 130)])
art(130.5, "chart_partitions", "in_center")
art(131, "maria_theresa", "in_center", portrait=True)
art(132, "frederick", "in_center", portrait=True)
art(133, "rejtan", "in_center")
ov("name_card", 118, 118, "Catherine II", "the Great", "Empress of Russia")
ov("name_card", 119, 119, "Stanis\u0142aw August", "Poniatowski", "Last king of Poland")
ov("year_title", 125, 125, "The Bar Confederation", year=1768)
ov("year_title", 128, 128, "The First Partition", year=1772)
ov("statement", 130, 130, "About a third of the land", "over four million people")
ov("name_card", 131, 131, "Maria", "Theresa", "Habsburg empress")
ov("name_card", 132, 132, "Frederick II", "the Great", "King of Prussia")
ov("statement", 132.5, 132.5, "\u201cShe weeps, but she takes\u201d", "attributed to Frederick")
ov("year_title", 133, 133, "Rejtan at the Sejm", year=1773)

# ------------------------------------------------------------------ part seven: the last chance (134-167)
art(134, "rejtan", detail="Rejtan", focus=(.72, .7))
art(135, "const_series", "out")
art(137, "warsaw_bellotto", detail="the people", focus=(.4, .75))
art(138, "washington", "in_center")
art(139, "kosciuszko", "in_center", portrait=True)
art(140, "jefferson", "in_center")
art(141, "pulaski", "in_center", portrait=True)
art(142, "pulaski", detail="the general", focus=(.5, .35))
art(143, "washington", "out")
art(144, "const", "out")
art(145, "const", detail="the procession", focus=(.35, .5))
art(146, "const_bacc", "in_center")
art(147, "const", detail="the king", focus=(.52, .4))
art(148, "const_bacc", detail="the king", focus=(.5, .35))
art(149, "const", detail="the crowd", focus=(.75, .6))
art(151, "const", "in_center")
art(153, "catherine", "out")
mp(154, [(154, V_PART[0], V_PART[1], V_PART[2])], empire=[(154, 1783, ["Poland"])], rivals=[(154, 1783, ["Russian Empire"])],
   places=[("Warsaw", WAW, 154, 154)], routes=[(154, [(31.0, 54.5), (27.0, 53.6), WAW], 3.0), (154.5, [(30.0, 50.0), (25.5, 51.0), (22.0, 51.8)], 3.0)])
art(155, "maciejowice", detail="the battle", focus=(.5, .5))
art(156, "stanislaw_hour", "out")
mp(158, [(158, V_PART[0], V_PART[1], V_PART[2])], empire=[(158, 1783, ["Poland"]), (158.5, 1794, ["@PL_1793"])],
   rivals=[(158.5, 1794, ["@PL_TAKEN1793"])], places=[("Grodno", GRO, 159, 160)])
art(160, "rejtan_king", detail="the king", focus=(.5, .3))
art(161, "kosciuszko", "in_center")
art(162, "oath", "in_center")
art(163, "raclawice", "in_center")
art(164, "raclawice", detail="the scythemen", focus=(.35, .55))
art(165, "maciejowice", "in_center")
art(166, "paul_kosc", "in_center")
art(167, "praga", "in_center")
ov("year_title", 135, 135, "Commission of National Education", year=1773)
ov("name_card", 139, 139, "Tadeusz", "Ko\u015bciuszko", "Engineer at Saratoga and West Point")
ov("statement", 140, 140, "\u201cAs pure a son of liberty", "as I have ever known\u201d \u00b7 Thomas Jefferson")
ov("name_card", 141, 141, "Kazimierz", "Pu\u0142aski", "Father of the American cavalry")
ov("year_title", 144, 144, "The Constitution \u00b7 May 3rd", year=1791)
ov("statement", 147, 149, "No liberum veto \u00b7 A hereditary crown", "The law protects townspeople and peasants")
ov("year_title", 154, 154, "Russia invades", year=1792)
ov("year_title", 158, 158, "The Second Partition", year=1793)
ov("statement", 160, 160, "Silence", "declared to be consent")
ov("year_title", 162, 162, "Kraków \u00b7 March 24th", year=1794)
ov("year_title", 164, 164, "Rac\u0142awice", year=1794)
ov("year_title", 166, 166, "Maciejowice \u00b7 October", year=1794)
ov("year_title", 167, 167, "Praga \u00b7 November", year=1794)

# ------------------------------------------------------------------ part eight: erased (168-193)
mp(168, [(168, V_PART[0], V_PART[1], V_PART[2])], empire=[(168, 1794, ["@PL_1793"]), (169, 1800, ["Poland"])], rivals=[(169, 1800, POWERS)],
   places=[("Kraków", KRK, 169, 171), ("Warsaw", WAW, 170, 171), ("Vilnius", VNO, 171, 171)],
   labels=[("AUSTRIA", 21.0, 49.2, 169, 171), ("PRUSSIA", 19.0, 53.6, 170, 171), ("RUSSIA", 28.5, 54.0, 171, 171)])
art(172, "stanislaw", "out")
art(173, "stanislaw", detail="his face", focus=(.5, .25))
art(174, "troelfth", "in_center")
art(175, "troelfth", detail="the crowns", focus=(.5, .35))
art(176, "rejtan", detail="Rejtan", focus=(.72, .7))
art(177, "polonia", "in_center")
art(178, "lisowczycy", detail="the soldiers", focus=(.3, .5))
art(180, "polonia", detail="Polonia", focus=(.5, .45))
mp(181, [(181, V_CW[0], V_CW[1], V_CW[2])], empire=[(181, 1800, ["Poland"])], rivals=[(181, 1800, POWERS)])
art(182, "polonia", "out")
mp(184, [(184, V_CW[0], V_CW[1], V_CW[2])], empire=[(184, 1800, ["Poland"])], rivals=[(184, 1800, POWERS)])
art(185, "wilson", "in_center", portrait=True)
art(187, "pilsudski", "in_center", portrait=True)
mp(187.5, [(187.5, V_CW[0], V_CW[1], V_CW[2])], empire=[(187.5, 1920, ["Poland"])], rivals=[(188, 1920, ["Lithuania"])],
   labels=[("POLAND", 20.5, 52.0, 187.5, 188), ("LITHUANIA", 24.0, 55.6, 188, 188)])
mp(189, [(189, V_CW[0], V_CW[1], V_CW[2])], empire=[(189, 1650, CW)])
art(190, "lublin", detail="the union", focus=(.45, .5))
art(191, "const", detail="the crowd", focus=(.25, .55))
art(192, "rejtan", "in_center")
art(193, "rejtan_d", detail="his face", focus=(.5, .35))
ov("year_title", 168, 168, "The Third Partition", year=1795)
ov("statement", 174, 174, "The name \u201cPoland\u201d", "never to be used again")
ov("year_title", 178, 178, "Italy", year=1797)
ov("statement", 179, 179, "\u201cPoland has not yet perished,", "while we still live\u201d")
ov("statement", 184, 184, "123 years", "without Poland on the map")
ov("name_card", 185, 185, "Woodrow", "Wilson", "28th President of the United States")
ov("statement", 186, 186, "The Fourteen Points, 1918 \u00b7 Point XIII:", "\u201can independent Polish state should be erected\u201d")
ov("name_card", 187, 187, "J\u00f3zef", "Pi\u0142sudski", "Leader of the reborn Poland")
ov("year_title", 187.5, 187.5, "November 11th", year=1918)
ov("statement", 193, 193, "\u201cNie pozwalam\u201d", "I do not allow")

CHAPTERS = [("THE PAGAN AND THE QUEEN", "1384 \u2013 1410"), ("TWO NATIONS, ONE CROWN", "1569 \u2013 1573"), ("THE WINGED HUSSARS", "1605 \u2013 1683"),
            ("THE DELUGE", "1648 \u2013 1667"), ("I DO NOT ALLOW", "1652 \u2013 1763"), ("SHE WEPT, BUT SHE TOOK", "1764 \u2013 1773"),
            ("THE LAST CHANCE", "1773 \u2013 1794"), ("ERASED", "1795 \u2013 1918")]
music = {"calm": [[12, 27], [32, 64], [97, 107], [118, 127], [134, 153], [172, 193]],
         "pulse": [[0, 11], [28, 31], [65, 83], [84, 96], [108, 117], [128, 133], [154, 171]],
         "hits": [0, 6, 11, 28, 33, 56, 69, 77, 87, 101, 128, 132, 144, 154, 162, 168, 174, 187],
         "drops": [[174, 175], [192, 193]]}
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
plan = {"atlas": {"lon0": -15, "lat0": 33, "lon1": 60, "lat1": 68}, "chapter_map_center": {"lon": 24, "lat": 52},
        "chapter_dates": [{"title": t, "dates": d} for t, d in CHAPTERS],
        "shots": shots, "overlays": sorted(overlays, key=lambda o: o["start"]), "music": music}
(FILM / "plan.json").write_text(json.dumps(plan, indent=1, ensure_ascii=False))
print("skipped", SKIPPED)
print(len(shots), "shots,", len([s for s in shots if s["visual"]["kind"] == "map"]), "maps,", len(idx), "artworks,",
      len(overlays), "overlays")
