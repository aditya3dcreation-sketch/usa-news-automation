# Asset check: usa-history-ep01-first-peoples (early asset preparation, script v3 pending)

Date: 2026-12-11 · Agent: video-editor · Inputs: `output/visual-prompts/usa-history-ep01-first-peoples/visual-prompts.md` (draft, script v2 basis) · Not a render: no voice, timestamps or video was run.

## Summary

- **Metadata verified, files NOT downloaded.** Commons metadata (exact title, author, date, licence, size) was read through the Commons API for every row below. **Downloading failed:** `scripts/photos.py get` fetches the 1920 px copy from `thumb.wikimedia.org`, and this session's proxy refuses that host (HTTP 403, "no rule or network setting allows this host"). I did not look for another host. `media/` is therefore empty and no `.credit.txt` files exist yet. The "Planned local file" column is the name the files will get once the host is allowed (pattern `<asset code>__<Commons file name>`; credit line format identical to photos.py: `author / Wikimedia Commons / licence` plus the page URL).
- **Commons API was heavily rate-limited (HTTP 429 on a shared IP)**: about one query per minute for most of the session. 55 + 21 + 6 queries were made with spacing; a few searches returned nothing only because of wording and could be retried.
- **Result (41 asset codes + T-01):** 33 codes have at least one cleared candidate (OK), 8 are NOT FOUND (A-043, A-044, A-058, A-061, A-065, A-081, A-082, A-085). No candidate that I selected has a non-free licence. Items found but rejected as NEEDS CLEARANCE are listed at the end.
- **Licences to credit on screen and in the description** (CC BY / CC BY-SA, not PD): A-003, A-004, A-005 (alternates), A-052, A-056 (CC BY 4.0), A-057, A-063, A-064, A-066, A-067 (Mound A), A-069 (aerial, CC BY 2.5), A-070, A-071. All others chosen are PD or CC0.
- **Do before use (caveats):** (1) Knight paintings A-010/011/012: Commons shows only "Public domain"; confirm the pre-1931 publication basis on each file page. (2) A-060 McJunkin: PD "pre-1923", unknown author, identity from file title only. (3) A-059 is Capulin Volcano, not Folsom: caption must say so. (4) A-041 and A-042 plate numbers (XXV Newark, XIX Mound City) are from the Commons file names; check against the book. (5) Four files are low resolution (A-040 190x300, A-056 726x806, A-042 743x1000, A-041 1000x733): fine as insets or slow pushes, not as full-screen holds.
- **Fonts and caches:** fonts OK; Kokoro model and voices present; Whisper small.en present; borders cache not needed (no borders in this episode). Details below.
- **Engine gaps:** none of the plan's 7 gaps exist in `engine/doc.py`; all are covered by custom layers in `episode.py` (no engine edit). One extra gap found (timeline ribbon is BC/AD only). Details below.

## Art table

Status: OK = file exists on Commons with an accepted licence (PD, CC0, CC BY, CC BY-SA); NOT FOUND = no usable cleared file located. Rows with a letter suffix (a001b...) are second or alternate frames for the same code. Author/date are exactly as Commons returns them (the Artist field has HTML stripped by the studio's own cleaner).

| Code | Status | Commons title | Author / date (as Commons gives) | Licence | Size (px) | Planned local file (NOT FETCHED) | Notes |
|---|---|---|---|---|---|---|---|
| A-001 | OK | File:Human fossil tracks at White Sands New Mexico.jpg | US Geological Service / 2021-11-30 | Public domain | 4032x3024 | `A-001__Human_fossil_tracks_at_White_Sands_New_Mexico.jpg` | Three cleared frames for the ~8 scenes; all NPS/USGS (PD-USGov), no Bournemouth credits. |
| A-001b | OK | File:Ice Age Human Footprints (a45c5031-d519-43f0-8d64-7b81d653c3ff).JPG | NPS / Taken on 30 January 2020 | Public domain | 6000x4000 | `A-001b__Ice_Age_Human_Footprints_a45c5031-d519-43f0-8d64-7b81d653c3ff_.JPG` | alternate / second frame |
| A-001c | OK | File:Footprints of Human Adolescent and Teen (b47488a1-0f52-4d94-9da3-b7b8fea91d0e).JPG | NPS / Taken on 30 January 2020 | Public domain | 6000x4000 | `A-001c__Footprints_of_Human_Adolescent_and_Teen_b47488a1-0f52-4d94-9da3-b7b8fea91d0e_.JPG` | alternate / second frame |
| A-002 | OK | File:Footprints in the Trench (102bfaa8-3486-4923-8999-dc7f9b565a00).JPG | NPS / Taken on 22 January 2020 | Public domain | 4032x3024 | `A-002__Footprints_in_the_Trench_102bfaa8-3486-4923-8999-dc7f9b565a00_.JPG` | Excavated surface, NPS Jan 2020. |
| A-002b | OK | File:Footprints at the Trench (5f00efce-524f-4981-9286-8d2a83af5fa8).JPG | NPS / Taken on 23 January 2020 | Public domain | 4592x3448 | `A-002b__Footprints_at_the_Trench_5f00efce-524f-4981-9286-8d2a83af5fa8_.JPG` | alternate / second frame |
| A-003 | OK | File:White Sands National Park, New Mexico, USA10.jpg | dconvertini / Taken on 10 May 2024, 16:37:04 | CC BY-SA 2.0 | 6000x4000 | `A-003__White_Sands_National_Park_New_Mexico_USA10.jpg` | No NPS dunes photo with a PD tag found; first is CC BY-SA 2.0 (credit on screen + description), second PD but only 1024x679. |
| A-003b | OK | File:Yardangs in dunes, White Sands National Park, New Mexico, United States.jpg | Ken Redeker / 2016-05-06 | Public domain | 1024x679 | `A-003b__Yardangs_in_dunes_White_Sands_National_Park_New_Mexico_United_States.jpg` | alternate / second frame |
| A-004 | OK | File:Paleoindian tools Moosehead Lake.JPG | Hans-Jürgen Hübner / 2013-07 | CC BY-SA 3.0 | 3264x2448 | `A-004__Paleoindian_tools_Moosehead_Lake.JPG` | Candidate only: Maine Paleoindian tools, CC BY-SA 3.0; not a museum row. Caption must not name a catalogue no. we do not have. |
| A-005 | OK | File:Clovis point, 11500-9000 BC, Sevier County, Utah, chert - Natural History Museum of Utah - DSC07376.JPG | Daderot / 2013-03-17 15:12:21 | CC0 | 3240x4320 | `A-005__Clovis_point_11500-9000_BC_Sevier_County_Utah_chert_-_Natural_History_Museum_of_Utah_-_DSC07376.JPG` | First is CC0 (simplest credit). USDA 2006 photo NOT FOUND. The two named in the plan both exist and are CC BY-SA. |
| A-005b | OK | File:Clovis Rummells Maske.jpg | Bill Whittaker (talk) / 2010-04-09 14:21 | CC BY-SA 3.0 | 1316x565 | `A-005b__Clovis_Rummells_Maske.jpg` | alternate / second frame |
| A-005c | OK | File:Clovis spearpoints - Cleveland Museum of Natural History.jpg | Tim Evanson / 2014-12-26 15:33:50 | CC BY-SA 2.0 | 2500x1162 | `A-005c__Clovis_spearpoints_-_Cleveland_Museum_of_Natural_History.jpg` | alternate / second frame |
| A-040 | OK | File:Hand Hopewell mica.jpg | (none given) / (none given) | Public domain | 190x300 | `A-040__Hand_Hopewell_mica.jpg` | LOW-RES (190x300), no author or date on Commons: inset only, or substitute A-084 NPS object photos. Not the Ohio History Connection photo. |
| A-041 | OK | File:Newark Works Squier and Davis Plate XXV.jpg | Ephraim George Squier and en:Edwin Hamilton Davis / 1848 | Public domain | 1000x733 | `A-041__Newark_Works_Squier_and_Davis_Plate_XXV.jpg` | Found by guessing the title pattern; plate number must be checked against the book (Newark). Only 1000x733. |
| A-042 | OK | File:Ancient Works Squier and Davis Plate XIX.jpg | Ephraim George Squier and en:Edwin Hamilton Davis / 1848 | Public domain | 743x1000 | `A-042__Ancient_Works_Squier_and_Davis_Plate_XIX.jpg` | Plan said Plate XIX: file exists; check it is Mound City. Only 743x1000. |
| A-050 | OK | File:Along-the-npnht-lower-salmon-river-at-coopers-ferry-near-cottonwood-id-07212011-rogermpeterson-006 (6081074906).jpg | Forest Service Northern Region from Missoula, MT, USA / 2011-07-21 01:22 | Public domain | 4206x2794 | `A-050__Along-the-npnht-lower-salmon-river-at-coopers-ferry-near-cottonwood-id-07212011-rogermpeterson-006_6081074906_.jpg` | Forest Service photo labelled at Cooper's Ferry; caption "Lower Salmon River" only, do not claim it shows the dig. BLM alternates exist (e.g. Lower Salmon River (46398422641).jpg, PD). |
| A-051 | OK | File:Meadowcroft Rockshelter 15.jpg | Jbarta / 2012-07-01 | CC0 | 3264x1952 | `A-051__Meadowcroft_Rockshelter_15.jpg` | CC0; check frame has no people. Jbarta set 02-15 all CC0. |
| A-052 | OK | File:Florida I10wb Aucilla River.jpg | Michael Rivera / 2022-06-18 10:03:42 | CC BY-SA 4.0 | 5184x3456 | `A-052__Florida_I10wb_Aucilla_River.jpg` | CC BY-SA 4.0. Interstate bridge crossing: check frame is river only. |
| A-053 | OK | File:Kelp forest, Channel Islands NMS.jpg | NOAA Photo Library / 2010-10-13 10:14 | Public domain | 1792x1164 | `A-053__Kelp_forest_Channel_Islands_NMS.jpg` | NOAA Photo Library, PD. |
| A-054 | OK | File:Santa Rosa Island 3.jpg | Mx. Granger / 2025-05-26 12:52:03 | CC0 | 4624x3472 | `A-054__Santa_Rosa_Island_3.jpg` | CC0 (2025). NPS CHIS8069/8063/8079 are PD but not labelled Santa Rosa on Commons. |
| A-055 | OK | File:Blackwater Draw archaeological site, entrance from E 1.JPG | Ammodramus / 2016-04-09 | CC0 | 2337x1077 | `A-055__Blackwater_Draw_archaeological_site_entrance_from_E_1.JPG` | CC0. Shows the site entrance, may include signage; check crop. Not a quarry-edge shot: second crop S008 may need D-30d. |
| A-056 | OK | File:Various Trackways White Sands National Park.png | U.S. National Park Service / 2025-03-19 | CC BY 4.0 | 726x806 | `A-056__Various_Trackways_White_Sands_National_Park.png` | LOW-RES (726x806), CC BY 4.0 NPS. No out-and-back trackway photo found: use D-29 for S018 if this does not read. |
| A-057 | OK | File:Shields River Park County Montana 01.JPG | Mike Cline / 2015-07-08 05:58:54 | CC BY-SA 4.0 | 3264x2448 | `A-057__Shields_River_Park_County_Montana_01.JPG` | CC BY-SA 4.0 Mike Cline (many frames 01-15). Check for fences or buildings. |
| A-059 | OK | File:Capulin Volcano National Park CAVO1265.jpg | National Park Service Digital Image Archives / Unknown date | Public domain | 3072x2048 | `A-059__Capulin_Volcano_National_Park_CAVO1265.jpg` | PD NPS archive. It is Capulin Volcano (about 30 miles from Folsom, NM), not Folsom itself: caption must say Capulin Volcano. |
| A-060 | OK | File:George McJunkin photo.jpg | Unknown authorUnknown author / unknown but pre-1923 | Public domain | 2000x1389 | `A-060__George_McJunkin_photo.jpg` | PD "unknown but pre-1923", unknown author; landscape-orientation 2000x1389: view it before using portrait mode. Identification rests on the Commons title only; confirm with NPS/other record. |
| A-062 | OK | File:Tanana River ENBLA07.jpg | Enrico Blasutto / 2016-09-21 18:27:17 | CC BY-SA 4.0 | 8688x5792 | `A-062__Tanana_River_ENBLA07.jpg` | CC BY-SA 4.0. Wide braided river valley. PD alternate Braided Stream FairbanksTananaRiver.jpg is only 720x482. |
| A-063 | OK | File:Kennewick-ColumbiaRiverAerial (31695765421).jpg | formulanone from Huntsville, United States / 2016-02-05 12:38 | CC BY-SA 2.0 | 2400x1800 | `A-063__Kennewick-ColumbiaRiverAerial_31695765421_.jpg` | CC BY-SA 2.0 formulanone. Check for buildings/bridges; no marker. Other results were railway, temple, bridges. |
| A-064 | OK | File:Merritt Island National Wildlife Refuge.jpg | Bill Golladay / 2016-10-31 12:05:48 | CC BY-SA 4.0 | 2272x1704 | `A-064__Merritt_Island_National_Wildlife_Refuge.jpg` | CC BY-SA 4.0 Bill Golladay; not USFWS. Check it shows marsh/pond. Caption must not say Windover. |
| A-066 | OK | File:Watson Brake Mounds - Map.png | Maximilian Dörrbecker (Chumwa) / see file history | CC BY-SA 2.5 | 1509x1484 | `A-066__Watson_Brake_Mounds_-_Map.png` | Modern redrawn map CC BY-SA 2.5 (Maximilian Doerrbecker); optional, D-18 can carry the scene. |
| A-067 | OK | File:Mound A at Poverty Point.jpg | https://www.flickr.com/photos/15308454@N06/ Kniemla / 2008-03-24 | CC BY-SA 2.0 | 1024x768 | `A-067__Mound_A_at_Poverty_Point.jpg` | Mound A CC BY-SA 2.0 (Flickr Kniemla); 1938 Army Corps aerial is PD and shows the ridges. |
| A-067b | OK | File:Poverty point 1938 USACE.jpg | United States Army Corps of Engineers / 1938 | Public domain | 1329x1856 | `A-067b__Poverty_point_1938_USACE.jpg` | alternate / second frame |
| A-068 | OK | File:Grave Creek Mound, Moundsville, West Virginia, USA, 2 Nov 2019.jpg | Shonebrooks / 2019-11-02 11:20:19 | CC0 | 3264x1836 | `A-068__Grave_Creek_Mound_Moundsville_West_Virginia_USA_2_Nov_2019.jpg` | CC0. |
| A-069 | OK | File:SD35 Serpent Mound Squier and Davis Plate XXXV.png | Ephraim George Squier and Edwin Hamilton Davis / 1848 | Public domain | 6541x9622 | `A-069__SD35_Serpent_Mound_Squier_and_Davis_Plate_XXXV.png` | Squier & Davis Plate XXXV (PD, 6541x9622) as planned fallback; aerial is CC BY 2.5 but only 909x1355. |
| A-069b | OK | File:Serpent Mound (aerial view).jpg | Timothy A. Price and Nichole I.; uploaded by the authors. / Stump in March of 2002 | CC BY 2.5 | 909x1355 | `A-069b__Serpent_Mound_aerial_view_.jpg` | alternate / second frame |
| A-070 | OK | File:2024-06-08 Mesa Verde National Park - 165.jpg | mark byzewski / Taken on 8 June 2024, 12:50:32 | CC BY 2.0 | 6240x4160 | `A-070__2024-06-08_Mesa_Verde_National_Park_-_165.jpg` | CC BY 2.0; view to confirm it is a mesa landscape. CC0 alternates: Canyon, Mesa Verde National Park, CO.jpg. |
| A-071 | OK | File:Mesa Verde National Park Pithouse 2006 09 12.jpg | Andreas F. Borchert / 2006-09-12 | CC BY-SA 4.0 | 3414x2211 | `A-071__Mesa_Verde_National_Park_Pithouse_2006_09_12.jpg` | CC BY-SA 4.0 Andreas F. Borchert. |
| A-080 | OK | File:Mather Brown - Thomas Jefferson - Google Art Project (3x4 cropped).jpg | Mather Brown / 1786date QS:P571,+1786-00-00T00:00:00Z/9 | Public domain | 3459x4612 | `A-080__Mather_Brown_-_Thomas_Jefferson_-_Google_Art_Project_3x4_cropped_.jpg` | Mather Brown, 1786, PD. Rembrandt Peale 1800 (PD, 2512x2996) also confirmed as File:Thomas Jefferson by Rembrandt Peale, 1800.jpg. |
| A-083 | OK | File:Andrew Jackson circa 1836 by Ralph E. W. Earl.jpg | Ralph E. W. Earl / 1836 | Public domain | 1056x1417 | `A-083__Andrew_Jackson_circa_1836_by_Ralph_E._W._Earl.jpg` | Earl c.1836 first choice (1056x1417); Sully 1824 is a digital restoration file. Caption states the painting year. |
| A-083b | OK | File:Andrew Jackson (Thomas Sully) Restoration.png | Thomas Sully / 1824 | Public domain | 1220x1478 | `A-083b__Andrew_Jackson_Thomas_Sully_Restoration.png` | alternate / second frame |
| A-084 | OK | File:Image of a copper effigy of a dog, bear, or composite mythological creature, made during the Hopewell Period 2000 years ago and (61c308cd-df72-4290-b206-0eebe77f624d).jpg | NPS / Taken on 1 June 2019 | Public domain | 1656x912 | `A-084__Image_of_a_copper_effigy_of_a_dog_bear_or_composite_mythological_creature_made_during_the_Hopewell_Period_2000_years_ago_and_61c308cd-df72-4290-b206-0eebe77f624d_.jpg` | NPS Hopewell objects, PD (stand-in for the mica hand). |
| A-084b | OK | File:Large, flat piece of a mica "book", around two feet wide. Brown and shiny with natural striations. (266136c8-870e-470a-849d-24f2e08bde2a).jpg | NPS / Taken on 20 October 2022 | Public domain | 1656x912 | `A-084b__Large_flat_piece_of_a_mica_book_around_two_feet_wide._Brown_and_shiny_with_natural_striations._266136c8-870e-470a-849d-24f2e08bde2a_.jpg` | alternate / second frame |
| A-010 | OK | File:Columbian mammoth.jpg | Charles Robert Knight / 1909 | Public domain | 2000x1325 | `A-010__Columbian_mammoth.jpg` | Charles R. Knight 1909 (Commons: "Charles Robert Knight"). Commons licence short name is only "Public domain": confirm the PD-US basis (pre-1931 publication) on the file page before use. |
| A-011 | OK | File:American mastodon at Field Museum.jpg | Charles R. Knight / 1929[1] | Public domain | 1976x1578 | `A-011__American_mastodon_at_Field_Museum.jpg` | Knight 1929[1] (Commons date has a footnote mark) and 1897 (only 700x423). Same PD-US check. |
| A-011b | OK | File:Knight Mastodon.jpg | Charles Robert Knight / 1897 | Public domain | 700x423 | `A-011b__Knight_Mastodon.jpg` | alternate / second frame |
| A-012 | OK | File:Imperial mammoth by Knight.jpg | Charles R. Knight / 1908 | Public domain | 1009x689 | `A-012__Imperial_mammoth_by_Knight.jpg` | Knight 1908. A different work from A-010. Same PD-US check. |

### NOT FOUND (with best candidate, if any)

| Code | Status | Searches tried | Best candidate on Commons (if any) | Fallback |
|---|---|---|---|---|
| A-043 Mound City pipes engraving | NOT FOUND | "Squier Davis effigy pipes Mound City", "Squier Davis pipes" | none (only Ohio Archaeological Quarterly 1887 book images, "No restrictions", not the 1848 plate) | Squier & Davis Plate XIX (A-042) pan instead, or NPS Hopewell effigy pipe photo (`Hopewell culture nhp raven effigy pipe chillicothe ohio 2006.jpg`, CC BY-SA 3.0, Rdikeman, 3072x2048, found, not selected) |
| A-044 Title page, Ancient Monuments | NOT FOUND | "Ancient Monuments of the Mississippi Valley title page" | `File:Ancient monuments cover image marietta oh.jpg` is PD, 1888, 1000x790, but it is an 1888 item, not the 1848 title page | Save the Smithsonian repository or Gutenberg #49668 scan by hand (off-Commons) |
| A-058 Human prints inside sloth track | NOT FOUND | "sloth track human footprints White Sands" | `File:Fossil footprint, Harlan's ground sloth, White Sands National Park, New Mexico, United States.jpg` (National Park Service, 2019-08-03, Public domain, 489x326): sloth track alone, low-res | D-28 |
| A-061 1927 Folsom point between ribs | NOT FOUND | "Folsom site 1927 point bison ribs", "Folsom site excavation 1927", "Folsom point in situ bison" | `File:Carl Schwachheim shows the Folsom point.jpg` (Unknown author, 1927-09-04, Public domain, 1280x858) shows a person holding a point, not the in-situ shot and has a face in frame | Plan note: DMNS photo is off-Commons (save by hand after confirming 1927 first publication); else D-08 only |
| A-065 Stallings sherd | NOT FOUND | "Stallings pottery", "fiber-tempered pottery", "Stallings Island" | `File:St. Simons fiber tempered pottery, partially reconstructed bowl, St. Simons Period, 3000-1000 BC - Fernbank Museum of Natural History - DSC00167.JPG` (Daderot, 2012-03-17, CC0) is Late Archaic fiber-tempered ware but **not Stallings**: caption would have to say St. Simons | D-17 |
| A-081 Jefferson, Notes on the State of Virginia, 1780s edition | NOT FOUND | "Notes on the State of Virginia 1787 page", "Notes on the State of Virginia" | Commons has an **1853 edition**: `File:Notes on the State of Virginia (1853) p. 73.jpg` ... p. 77, p. 101, p. 112-114 (Thomas Jefferson / 1853, Public domain, about 3000x1700). The barrow passage page was not identified; caption must say "1853 edition" | archive.org `notesonstateofvir00injeff` by hand for the 1780s edition |
| A-082 Dickeson/Egan panorama scene | NOT FOUND | "Dickeson Egan Panorama Monumental Grandeur Mississippi Valley" | Only the advertising broadside: `File:Facsimile of broadside advertising "The Monumental Grandeur of the Mississippi Valley," (1850).jpg` (Unknown author / 1850, Public domain, 4918x13400): text and a small scene, not a panorama scene | Saint Louis Art Museum record by hand; else drop the scene |
| A-085 Cyrus Thomas 1894 report | NOT FOUND | "Mound Explorations Bureau of Ethnology Cyrus Thomas" | Only `File:Bat-creek-inscription.jpg` (Cyrus H. Thomas, 1894, PD, 332x150): a contested inscription figure, **do not use** | Smithsonian repository 10088/91661 title page by hand |
| T-01 | OK | n/a | typographic card, built in-house | none needed |

### Found but not selected (NEEDS CLEARANCE or unsuitable)

- `File:Clovis Point.jpg` (licence field "Attribution" only, no author, 178x261): licence text too vague to credit. NEEDS CLEARANCE.
- Internet Archive Book Images and SMU items (licence field "No restrictions", e.g. Ohio archaeological and historical quarterly 1887 images, Roosevelt at Emery Gap 1905): not a recognised free-licence string, so photos.py would refuse them. NEEDS CLEARANCE.
- USDA 2006 Clovis photo (plan's preferred PD source): not found on Commons.
- NPS/DPLA "No restrictions" Serpent Mound pages (DPLA 3f0b10e2...): same issue.
- No file seen carries NC/ND/non-free/fair-use text; none of the chosen rows is credited to Bournemouth University.

## Fonts and caches

| Item | Status |
|---|---|
| Cinzel-Variable.ttf, CormorantGaramond-Variable.ttf, CormorantGaramond-Italic-Variable.ttf | present in `assets/fonts/`, SIL OFL 1.1 (FONTS-LICENSES.txt) |
| Studio packages (skia-python, numpy, scipy, soundfile, pillow, faster-whisper, kokoro-onnx, onnxruntime, opencv, rembg) and system ffmpeg/ffprobe | installed; `engine/selftest.py` ran OK (test frame saved to `output/renders/usa-history-ep01-first-peoples/selftest.png`, moved there from the skill folder) |
| Kokoro: `~/.hds/kokoro/kokoro-v1.0.onnx` (325 MB), `voices-v1.0.bin` (28 MB) | present (full model, as voice.py wants for am_michael) |
| Whisper `small.en` for `timestamps.py` | present in the Hugging Face cache |
| Borders cache `~/.hds/borders` | holds only `world_100.geojson` and `world_1783.geojson`. **Not needed**: this episode uses no `MAP.empire` layer and no borders credit. Not tested whether the dataset host is reachable. |
| Natural Earth land/rivers/regions | shipped in `assets/geo/` (1:50m, PD) |
| rembg `u2net` model (for `depth=True` paintings) | **not cached** (`~/.u2net` missing); it downloads on first use. The engine falls back to a flat push if it cannot. Only the Knight paintings and portraits would use it; I did not test the download. |
| Natural Earth bathymetry (naciscdn.org) | **blocked** by the proxy (HTTP 403). Not retried or worked around. |
| Natural Earth admin-1 state lines from GitHub raw (HEAD request only, 200) | reachable, not downloaded |
| Commons API | reachable but rate-limited; `thumb.wikimedia.org` blocked (see summary) |

## Engine gaps (plan list vs `engine/doc.py`)

Checked by reading `ParchmentMap` and `Doc` (methods: draw_base, draw_top, empire, route, place, label, army; `Doc.map/art/scene`). World layers are functions `draw(c, t, z)` with `draw.world = True` (drawn under the coast); screen layers are `draw(c, t, proj)`. All fallbacks below live in `episode.py` as small custom layers; **`engine/doc.py` is not edited.**

| # | Gap in plan | In doc.py? | Fallback I will use |
|---|---|---|---|
| 1 | Soft polygon wash with dashed edge (ice, exposed plain, corridor, glows) | No | World layer: skia path from hand-set lon/lat points through `m.xy`, `fp()` fill + blurred edge + `skia.DashPathEffect` stroke (the pattern in `history.py` route, line 217). Ice margins traced from the Clark et al. 2009 anchors in the plan; every area labelled "approximate". |
| 2 | Dashed arrow | No (`ParchmentMap.route` is solid only; `history.py` Board route has a dash flag) | Copy `route()` into `episode.py` with a dash path effect on the shaft and the same arrowhead. |
| 3 | Modern state lines | No (geo has only land, rivers, regions) | Preview: plan Option B (small state names via `m.label`, no lines). Option A (GitHub admin-1 lines) only if the owner wants it, since it adds a dataset. |
| 4 | Lowered shoreline (-400 ft) | No; bathymetry host blocked | Plan Option B: hand-traced shelf polygon on the Bering/Chukchi/Atlantic shelves as a gap-1 wash, dashed, "coastline: -400 ft (approximate)". No bathymetry file. |
| 5 | Antimeridian | No wrap (`Atlas` reads -180..180) | Box starts at -180; hand-set "Chukotka . northeast Siberia ->" label at the left edge, as the plan says. Add shifted geojson copies only if the first still looks wrong. |
| 6 | Land resolution for insets | Checked: 1:50m. Puerto Rico main island has 41 points (plus Vieques and Culebra). Santa Rosa, San Miguel and Santa Cruz islands exist but with only 7-10 points each | Puerto Rico: use the map. Santa Rosa (M-05s): expect angular coasts at zoom 4.6; check the first still, else use a drawn ink inset. |
| 7 | Hollow pins | No (`place()` always fills the dot) | Copy `place()` and draw ring only (no fill). |
| extra | Years-ago timeline | `timeline()` positions by year number and labels its `now` marker with `fmt_year()` (BC/AD only) | Use negative year numbers for the ribbon, pass `now=None` and draw the "years ago" labels with `marks` / a small screen layer; switch to BC/AD at C08-S003 as the plan says. |
| extra | Depth layers | Needs rembg model (see above) | Flat push if unavailable. |

## Next steps (for the manager)

1. Ask for `thumb.wikimedia.org` (or the Commons file host) to be allowed for this session, then run the downloads and write the `.credit.txt` files with photos.py. Nothing else in this list needs a new host.
2. After v3 lands, re-run the sourcing list against the v3 scene IDs; this file is keyed to asset codes, which should survive.
3. Off-Commons hand saves still needed: A-044, A-061, A-081 (1780s), A-082, A-085, and the NPS/USGS/LOC items the plan marks off-Commons.
