---
slug: usa-history-ep01-first-peoples
stage: 10 — Visual Sourcing
agent: visual-prompt-engineer
date: 2026-12-11
inputs: [CLAUDE.md, WORKFLOW.md (Step 10), templates/visual-prompts.md, .claude/skills/visual-standards/SKILL.md, .claude/skills/complete-history-studio/references/doc.md, .claude/skills/complete-history-studio/engine/doc.py (ParchmentMap API), .claude/skills/complete-history-studio/engine/history.py (Atlas projection), .claude/skills/complete-history-studio/scripts/photos.py, output/storyboards/usa-history-ep01-first-peoples/storyboard.md, output/scripts/usa-history-ep01-first-peoples/script-v2.md, output/topic-research/usa-history-ep01-first-peoples/research-dossier.md (§11 maps, §12 visual leads, §14 sensitive content), output/fact-checks/usa-history-ep01-first-peoples/fact-check-report.md (C-001–C-191, P-01–P-04, Q-01–Q-07)]
status: DRAFT
---
# Visual Sourcing Plan — The First Peoples (Ep. 01, script v2)

**How to use this file.** The video-editor works top to bottom: Look summary, Art list, Map plan, Drawings, On-screen text, then the flags. Nothing here was checked live: this agent has no network or shell, so **every Commons file name is UNVERIFIED** until the editor runs `scripts/photos.py search "<terms>"` and `get "File:<name>"` and reads the licence on the file page. `photos.py` only accepts Commons files with PD, CC0, CC BY or CC BY-SA; any source that is not on Commons (NPS.gov, USGS, LOC/HABS, archive.org, Saint Louis Art Museum, Denver Museum) must be saved by hand into `media/` with a `.credit.txt` line (author, date, source URL, licence) written by the editor. Nothing is assumed cleared.

**Hard stops for the editor (apply to every row).**
1. If a file page says "All rights reserved", NC, ND, "fair use" or "non-free", refuse it and use the fallback in the same row.
2. Credit lines that name a university or a private photographer (for example Bournemouth University, Ohio History Connection, a named photographer) are **not** US-government works. Use them only if the file page itself shows a free licence.
3. No human remains, no photographs of burials, no film stills, no game art, no AI images, no modern book illustrations, no living people.
4. Every picture gets a caption (kind / line / source). Captions below are the plan; the editor fills `[credit]` from the saved credit file.

---

## Look summary
- House look: complete-history-studio documentary look (fixed by the engine; no AI images). Cinzel and Cormorant Garamond, parchment atlas, italic captions, engraved timeline, light paper chapter cards.
- **Borders:** the `historical-basemaps` dataset has no polities for this period. **No `MAP.empire` layer is used anywhere in this episode** and the credit line "Borders: historical-basemaps by A. Ourednik (GPL-3.0)" is not used. Base map credit: Natural Earth (PD). Overlays (ice, shoreline, corridor, glows) are hand-drawn and labeled approximate.

### Atlas boxes (ParchmentMap lon0, lat0, lon1, lat1)
The Atlas projection is equirectangular with x scaled by cos(mid-latitude) and a fixed world width of 9,000 px (`history.py`, `Atlas`). So the camera zoom needed for a desired **visible width V in degrees of longitude** is **zoom = 0.2133 × L / V**, where L is the box's longitude span (check: the Mediterranean box, L = 58, zoom 0.22 shows about 56°). The "zoom constant" below is 0.2133 × L. Calibrate on the first still of each map and adjust.

| Box name | lon0, lat0, lon1, lat1 | L | Zoom constant (0.2133 × L) | Used for |
|---|---|---|---|---|
| BOX-NA | -180, 12, -20, 84 | 160 | 34.1 | M-00, M-01, M-03, M-05, M-05s, M-08, M-10 (Alaska, Canada, Beringia east edge, Greenland, Puerto Rico) |
| BOX-L48 | -128, 15, -64, 52 | 64 | 13.65 | M-04, M-06, M-06a, M-07, M-09, M-11, M-11p, M-13, M-15, M-16, M-17, M-19, M-20 (lower 48 plus central Mexico and Puerto Rico) |
| BOX-NH | -180, 24, 60, 85 | 240 | 51.2 | M-02 (Ice Age northern hemisphere: North America, Greenland, Europe) |
| BOX-AM | -130, -58, -30, 52 | 100 | 21.3 | M-04i (hemisphere inset for Monte Verde, Chile) |
| BOX-PAC | -180, -25, -110, 45 | 70 | 14.9 | M-18 (Hawaii, North Pacific) |

**Antimeridian limit (engine note for the editor).** `Atlas` reads land and rivers from `assets/geo/*.geojson` in -180..180 longitude and has no wrap. Beringia straddles 180°, so BOX-NA starts at -180 and shows only the Chukotka land east of the antimeridian (about 10° of it, to Cape Dezhnev at about -169.7). Siberia west of 180° is **not drawn**. Cover the west edge with a hand-set label "Chukotka · northeast Siberia →" at the left edge. If the editor wants the full strait, add a copy of the land and river geojson with lon+360 for lon<0 and a box such as (150, 50, 230, 80); this is an engine change, so only do it if the first render looks wrong.

### Timeline eras (name, start, end). Dates are the script's own; "ya" = years ago
Before the BC/AD switch at C08-S003 the ribbon counts in years ago; after it, in BC/AD. Only one conversion appears on screen: about 5,400 years ago = c. 3400 BC [C-104]. Do not convert any other date.

| Era label on the ribbon | Start → end | Claim IDs |
|---|---|---|
| Last Glacial Maximum | about 26,000 → 20,000 ya | C-003, C-004 |
| Beringia dry land | last rose about 35,700 ya; drowned about 13,000–11,000 ya (debated) | C-009, C-010 |
| White Sands footprints (debated) | about 23,000 → 21,000 ya (a 2026 study: 23,500 → 21,700) | C-022, C-028 |
| Earliest firm sites ("the floor") | Cooper's Ferry 16,560 → 15,280; Page-Ladson about 14,550; Paisley about 14,300 ya | C-033, C-038, C-041 |
| Ice-free corridor | open about 15,000 ya; habitable about 12,600 ya (bison genetics about 13,000) | C-052, C-053 |
| Clovis | about 13,050 → 12,750 ya (one leading study) | C-059 |
| Younger Dryas (cold-blue band) | about 12,900 → 11,700 ya | C-077, C-078 |
| Folsom (by one recent model) | begins about 12,800 ya | C-080 |
| Paleoindian (archaeologists' label) | ends about 10,000 ya | C-096 |
| Archaic (East; label) | after Paleoindian; ends where Woodland begins, c. 1000 BC (bar end drawn soft) | C-097, C-124 |
| Woodland (label) | from about 1000 BC | C-124 |
| Adena (label) | "centuries before and around the turn of the era"; Grave Creek built about 250–150 BC | C-125, C-127 |
| Hopewell (label) | roughly AD 1 → 400 | C-132 |
| Bow and maize | AD 400 → 800 (chapter span); Late Basketmaker about AD 500–750 | C-163, C-164 |
| Discovery clock (second track, Legacy only) | 1780s · 1830 · 1838 · 1848 · 1891–92 · 1894 · 1990 · 2014 · 2017 · 2022 · 2023 · 2026 | C-150, C-158, C-155, C-154, C-142, C-157, C-159, C-066, C-093, C-056, C-131 |

### Chapter card subtitles (chapter title → dates) for `chapter_subs`
| Card | Subtitle |
|---|---|
| Chapter 1 · The Land Bridge | about 36,000 – 19,000 years ago |
| Chapter 2 · The Footprints | about 23,000 – 21,000 years ago (debated) |
| Chapter 3 · Before Clovis | about 20,000 – 14,300 years ago |
| Chapter 4 · Two Roads South | about 16,000 – 12,600 years ago |
| Chapter 5 · Clovis | about 13,050 – 12,750 years ago |
| Chapter 6 · The Lost Giants | about 13,000 – 11,500 years ago |
| Chapter 7 · Settling In | about 11,000 – 5,000 years ago |
| Chapter 8 · First Monuments | c. 3400 – 1100 BC |
| Chapter 9 · Adena | c. 1000 BC – AD 1 |
| Chapter 10 · Hopewell | c. AD 1 – 400 |
| Chapter 11 · Bow and Maize | c. AD 400 – 800 |
| Legacy · The Rediscovery | AD 1780s – 2026 |

Note for the editor: the script header for Chapter 7 says "c. 9000 – c. 3000 BC" while the card says "about 11,000 – 5,000 years ago" (script-v2 card text). Use the card text as written in the script (it is what the narrator-side file carries); the storyboard matches it.

---

## Art sourcing list

**Reading the table.** Crops are `doc.art` keys: `frm=(focus x, focus y, zoom)` → `to=(...)`; x, y are 0..1 of the picture, zoom 1 = fills the screen. "Caption" = `kind` / `line` / `sub` (source) for `caption()`. Licence = what I expect, to be confirmed on the file page. Status: OK = known to exist and cleared in principle; UNVERIFIED = a file name or source I believe exists, editor must confirm; FIND = no specific work known, search terms given.

### A. Photographs of places and objects (ARTIFACT)

| Scene ID(s) | Must show | Commons search / file | Artist, date | Crops (focus x, y, zoom) | Caption (kind / line / source) | Depth | Licence | Status |
|---|---|---|---|---|---|---|---|---|
| **A-001** C00-S001, S002, S009, S010, S017, S025; C02-S006, S022 | A single human footprint in the White Sands lakebed surface, toe and heel clear. Needs **two or three different cleared photos** (this image carries about eight scenes). | Search: `White Sands fossil footprints`, `White Sands National Park human footprint`, `Ice Age footprints White Sands USGS`. Off-Commons: NPS WHSA "Fossilized Footprints" page; USGS Fact Sheet 2025-3046 figures (save by hand). Fallback: D-27. | NPS / USGS staff photographs, 2019–2025 (exact photographer and year from the file page) | S001: (.50,.55,1.0)→(.46,.60,1.35) toe and heel. S002: pan (.25,.50,1.15)→(.75,.50,1.15) along the line of prints (needs a wide frame). S009/S010: (.50,.50,1.0)→(.50,.48,1.2) held. S017 and S025: as S001 | kind: *About 23,000 – 21,000 years ago · debated* / line: *Human footprint, White Sands National Park, New Mexico* / sub: *Photograph: [NPS or USGS photographer, year]* | No | NPS/USGS employee works are PD (PD-USGov). **Images credited to Bournemouth University or a named academic are not PD: refuse unless the file page shows a free licence.** | UNVERIFIED |
| **A-002** C00-S003, C02-S007 | The excavated footprint surface: small and large prints side by side | Search: `White Sands footprints excavated surface`, `White Sands trackway Bennett Bustos`. Same NPS/USGS set. Fallback: D-02 cross-section (already planned for C00-S003) | NPS / USGS, 2019–2025 | (.40,.50,1.0)→(.60,.55,1.4) push to the smallest print | kind: *Traces left in mud* / line: *Footprints in the lakebed surface, White Sands* / sub: *[NPS/USGS photographer, year]* | No | as A-001 | UNVERIFIED |
| **A-003** C00-S004, C02-S003 | Wide white gypsum dunefield, horizon | Search: `White Sands National Park dunes`, `White Sands National Monument NPS`. Plenty of NPS PD photographs exist on Commons | NPS, various | (.50,.62,1.0)→(.52,.55,1.3) toward the far dunes | kind: *The setting* / line: *Gypsum dunefield, White Sands National Park* / sub: *National Park Service, [photographer]* | No | PD-USGov-NPS expected | UNVERIFIED (very likely to exist) |
| **A-004** C00-S030, S031 | A row of stone projectile points in a museum collection, plain ground | Search: `Paleoindian projectile points`, `Archaic projectile points museum`, `stone points Texas Archeological Research Laboratory`, `projectile points Smithsonian NMNH`. Prefer a PD-USGov or CC0 museum release | Collection photograph; maker unknown | (.15,.50,1.0)→(.85,.50,1.15) slow pan along the row | kind: *The evidence* / line: *Stone projectile points, [collection, catalogue no.]* / sub: *[photographer, licence]* | No | needs clearance (FIND) | FIND |
| **A-005** C00-S043; C03-S005; C04-S005, S021; C05-S027 | A Clovis fluted point, flute channel visible, raking light | Prefer (PD): the USDA 2006 photograph of Clovis points (Commons name not found in the dossier; search `Clovis points USDA`). Then: `File:Clovis_Rummells_Maske.jpg` (Bill Whittaker, Iowa Office of the State Archaeologist; CC BY-SA); `File:Clovis_spearpoints_-_Cleveland_Museum_of_Natural_History.jpg` (CC BY-SA 2.0). Both UNVERIFIED | Photographer on file page; the points are c. 13,000 years old | C00-S043 (.50,.50,1.0)→(.50,.40,1.3) up the flute. C03-S005 (.48,.55,1.2)→(.50,.40,1.45). C04-S021 (.50,.70,1.0)→(.50,.30,1.5) the groove catching light (hold 12 s). C05-S027 slow push then fade | kind: *The old account* (C00, C03) or *Clovis, about 13,000 years ago* (C04, C05) / line: *Clovis point* / sub: *[photographer / collection], [licence]* | No | PD-USGov-USDA preferred; CC BY-SA 2.0/3.0 needs credit in screen and description | UNVERIFIED |
| **A-040** C00-S013; C10-S010 | Hopewell mica cutout in the shape of a hand | Search: `Hopewell mica hand`, `Hopewell mica cutout`, `Hopewell Culture National Historical Park museum collection`. Source in the storyboard: NPS Museum page hocu2656 (UNVERIFIED that it shows the mica hand) | Hopewell culture, c. AD 1–400; found at Hopewell Mound Group (to confirm on the record) | (.50,.50,1.0)→(.50,.50,1.35) into the outline | kind: *Hopewell culture, c. AD 1–400* / line: *Mica cutout in the shape of a hand* / sub: *[holder: NPS Museum or Ohio History Connection], [photographer, year]* | No | **The best-known mica hand may be held by Ohio History Connection, whose photos need clearance (dossier §12).** Use only a photograph whose file page shows PD/NPS or a free licence. Fallback: another NPS Hopewell mica or copper object (see A-084) | UNVERIFIED / FIND |
| **A-041** C00-S013, S018, S032; C09-S018; C10-S002–S006 (map base M-14); C11-S017; C12-S018 | Squier & Davis 1848 plate of the Newark earthworks (Octagon, Great Circle, Observatory Circle and Mound) | Search: `Squier Davis Ancient Monuments Mississippi Valley Newark`, `Ancient Works Newark Licking County Ohio Squier Davis plate`. Commons uses names like `Ancient Works Squier and Davis Plate XXXVIII Figure 4.jpg` (Oak Ridge, LA) per the dossier. Newark is, as I recall, **Plate XXV** (UNVERIFIED; check the book). Higher-resolution scans: archive.org / Smithsonian repository 10088/7486 / Gutenberg #49668 (save by hand). Fallback: Library of Congress copy of the plate | E. G. Squier and E. H. Davis, *Ancient Monuments of the Mississippi Valley*, Smithsonian Contributions to Knowledge vol. 1, 1848 | Wide: (.50,.50,1.0). Octagon alone (C09-S018): (.38,.52,1.0)→(.36,.50,1.8). Details for C10-S004: circle (.62,.45,1.9), square (.50,.70,1.9), octagon (.36,.50,1.9), 3 s each. Rotate or crop only; do not redraw the plate | kind: *1848* / line: *E. G. Squier and E. H. Davis, Ancient Monuments of the Mississippi Valley* / sub: *Plate, Newark, Ohio · Smithsonian Contributions to Knowledge, 1848 · public domain* | No | PD (1848) | UNVERIFIED (plate number and Commons file) |
| **A-042** C10-S012; C12-S018 | Mound City (Ross County, Ohio) plan plate | Search: `Mound City Ross County Ohio Squier Davis plate`, `Ancient Works Mound City Chillicothe plate`. As I recall **Plate XIX** (UNVERIFIED). Same alternate sources as A-041 | Squier and Davis, 1848 | (.50,.50,1.0)→(.45,.45,1.5) into the enclosure | kind: *Mound City, Ohio · 1846* / line: *Squier and Davis, Ancient Monuments of the Mississippi Valley, 1848* / sub: as A-041 | No | PD | UNVERIFIED / FIND |
| **A-043** C10-S013 | The 1848 engraving of carved stone pipes from the Mound City cache | Search: `Squier Davis effigy pipes Mound City engraving`, `Mound City pipes Ancient Monuments figure`. Plate/figure number not known to me | Squier and Davis, 1848 | (.20,.50,1.2)→(.80,.50,1.2) pan along the row | kind: *Squier and Davis, 1848* / line: *Carved stone pipes from Mound City, as engraved in 1848* / sub: *Ancient Monuments of the Mississippi Valley* | No | PD | FIND |
| **A-044** C12-S017 | Title page of the 1848 book | Search: `Ancient Monuments of the Mississippi Valley title page`. Source: Gutenberg #49668, Smithsonian repository, archive.org | Squier and Davis, 1848 | (.50,.40,1.0)→(.50,.30,1.3) to the title | kind: *1848* / line: *Title page, Ancient Monuments of the Mississippi Valley* / sub: *Smithsonian Contributions to Knowledge, vol. 1 · [source scan]* | No | PD | UNVERIFIED |
| **A-050** C03-S003 | Lower Salmon River, Idaho: riverbank and canyon only | Search: `Salmon River Idaho Cottonwood`, `Lower Salmon River canyon Idaho`, `BLM Salmon River Idaho` (BLM and USFS photos are PD). Do not claim the photo shows the dig | BLM / USFS or Commons contributor | (.30,.60,1.0)→(.65,.55,1.25) along the bank | kind: *The landscape* / line: *Lower Salmon River, Idaho* / sub: *[credit]* | No | PD-USGov if BLM/USFS; else CC BY/BY-SA | FIND. Fallback: D-30a |
| **A-051** C03-S016 | Meadowcroft Rockshelter overhang, Pennsylvania (site view, no people, no excavation shots with workers in frame) | Search: `Meadowcroft Rockshelter`, `Meadowcroft Rockshelter and Historic Village Avella`. Commons has several; licences vary | Contributor on file page | (.50,.55,1.0)→(.45,.45,1.35) into the overhang | kind: *Rockshelter, Pennsylvania* / line: *Meadowcroft Rockshelter* / sub: *[credit]* | No | CC BY-SA likely; verify | FIND. Fallback: D-30b |
| **A-052** C03-S021 | Aucilla River, Florida | Search: `Aucilla River`, `Aucilla River Florida`, `Aucilla Sinks`. State/federal photos preferred | Contributor | (.20,.55,1.0)→(.70,.50,1.25) | kind: *The river* / line: *Aucilla River, Florida* / sub: *[credit]* | No | verify | FIND. Fallback: D-30c |
| **A-053** C04-S010 | Giant kelp forest underwater, light through the canopy | Search: `giant kelp forest Macrocystis NOAA`, `kelp forest Channel Islands NOAA`, `kelp forest California`. NOAA Photo Library images are PD (US government) | NOAA / NPS divers, various | (.50,.30,1.0)→(.50,.65,1.3) down through the kelp | kind: *The coast* / line: *Giant kelp forest, [location]* / sub: *NOAA, [photographer]* | No | PD-USGov-NOAA expected | FIND |
| **A-054** C04-S014 | Santa Rosa Island coastline (Channel Islands NP); no remains, no dig | Search: `Santa Rosa Island Channel Islands National Park`, `Santa Rosa Island coast NPS` | NPS, various | (.20,.55,1.0)→(.80,.50,1.2) along the shore | kind: *1959 · about 13,000 years ago* / line: *Santa Rosa Island, Channel Islands National Park* / sub: *National Park Service, [photographer]* | No | PD-USGov-NPS expected | UNVERIFIED |
| **A-055** C05-S003, S008 | Blackwater Draw near Clovis/Portales, New Mexico: dry draw on the Llano Estacado; a second crop for the quarry edge | Search: `Blackwater Draw`, `Blackwater Draw National Historic Landmark`, `Llano Estacado New Mexico`, `Portales New Mexico`. Likely few; do not use a photo that cannot be tied to the draw | Contributor | S003 (.45,.60,1.0)→(.55,.52,1.25). S008 (.70,.55,1.4)→(.50,.50,1.15) | kind: *Type site* / line: *Blackwater Draw, New Mexico* / sub: *[credit]*; S008 adds tag *1932–1937 · Edgar B. Howard* | No | verify | FIND. Fallback: D-30d |
| **A-056** C05-S018, S019 | The White Sands out-and-back trackway: prints of a walking person; second crop on the large animal track | Search: `White Sands trackway`, `White Sands mammoth track`, `White Sands ground sloth track`. Source named in the storyboard: NPS release nr100920 (Bennett et al. 2020) | NPS / USGS / Bournemouth University photographs | S018 pan (.20,.55,1.1)→(.80,.50,1.1). S019 (.50,.50,1.0)→(.60,.45,1.5) onto the large print | kind: *Traces left in mud · more than 11,000 years ago* / line: *Trackway, White Sands National Park* / sub: *[credit]*. Caption says the researchers read it as a person carrying a child; the photograph does not show that | No | **check each credit; Bournemouth = not PD**. Fallback: D-29 | FIND |
| **A-057** C05-S020, S024 | Shields River Valley near Wilsall, Montana: open valley, mountains, sky. No ranch house, no rock shelter close-up, no burial or tools | Search: `Shields River Montana`, `Wilsall Montana`, `Shields River Valley Crazy Mountains` | Contributor | S020 (.30,.55,1.0)→(.65,.50,1.2) hold 10 s. S024 (.65,.45,1.3)→(.45,.50,1.0) pull back, sky | kind: *1968 · Anzick site* (S020); *June 28, 2014* (S024) / line: *Shields River Valley, Montana* / sub: *[credit]* | No | verify | FIND. Fallback: D-30e |
| **A-058** C06-S007, S008 | Human prints set inside a giant ground sloth track | Search: `White Sands sloth track human footprints`, `Bustos 2018 footprints sloth`. The 2018 paper's figures are not necessarily open licence (PNAS) | Bustos et al., 2018 (photos by the research team) | (.50,.50,1.0)→(.48,.52,1.4) into the track; S008 slow pull | kind: *What the researchers think* / line: *Human prints inside a giant ground sloth track, White Sands* / sub: *[credit]* | No | likely not cleared. Fallback: D-28 | FIND |
| **A-059** C06-S016 | Landscape near Folsom, New Mexico: creek valley, grassland | Search: `Folsom New Mexico`, `Dry Cimarron River`, `Capulin Volcano National Monument view`, `Johnson Mesa`. NPS Capulin Volcano images are PD | NPS / contributor | (.30,.60,1.0)→(.65,.52,1.25) | kind: *August 1908* / line: *Landscape near Folsom, New Mexico* / sub: *[credit]* | No | verify | FIND. Fallback: D-30f |
| **A-060** C06-S017 | Portrait photograph of George McJunkin, shown complete over a blurred copy (`portrait=.3`), name card on the right | Search: `George McJunkin`. I recall a Commons file `George McJunkin.jpg` (UNVERIFIED). Also the NPS Capulin Volcano page | Photographer unknown; late 19th or early 20th century (date from the record) | `doc.art(..., portrait=.3)`, push (.50,.40,1.0)→(.50,.35,1.12) | kind: *Folsom, New Mexico* / line: *George McJunkin, ranch foreman* / sub: *Photograph, [date], [holder]* | No (portrait mode) | likely PD by age; **confirm the person identification and date on the record**. If not confirmed, drop the portrait and keep the landscape and the text | UNVERIFIED |
| **A-061** C06-S018, S019, S020 | The 1927 Denver Museum excavation: a wide of the site, then the stone point lying between the ribs of an extinct bison (animal bones only; crop out any workers' faces if the frame is wide) | Search: `Folsom site 1927 point bison ribs`, `Folsom point in situ 1927`, `Figgins Folsom Denver Museum 1927`. The photograph was first published in 1927–28 (for example in *Natural History* or in Figgins' paper), so a **first-publication date of 1930 or earlier makes it PD in the US**; verify the date and the holder (DMNS) before use. Off-Commons if needed (save by hand) | Denver Museum of Natural History (now Denver Museum of Nature & Science), photograph, 1927 | S018 wide (.50,.55,1.0)→(.45,.50,1.2). S019 (.55,.55,1.0)→(.50,.50,1.8) onto the point (hold 10 s). S020 pull back (.50,.50,1.6)→(.50,.50,1.0) | kind: *August 29, 1927* / line: *The Folsom point in place between bison ribs* / sub: *Photograph, Denver Museum, 1927 · [source]* | No | PD-US if published before 1931; **licence risk: holder claims** | FIND |
| **A-062** C06-S024 | Tanana River valley, central Alaska | Search: `Tanana River Alaska`, `Tanana River valley`, `Delta Junction Tanana`, `Tanana Flats`. NPS Denali/BLM Alaska images are PD | contributor / BLM | (.30,.55,1.0)→(.65,.50,1.2) | kind: *About 11,500 years ago* / line: *Tanana River valley, Alaska* / sub: *[credit]* · tag *Upward Sun River* | No | verify | FIND. Fallback: D-30g |
| **A-063** C07-S003, S006, S007, S010 | The Columbia River bank near Kennewick, Washington. **No marker, no memorial site shot; no excavation scenes** | Search: `Columbia River Kennewick Washington`, `Columbia Park Kennewick`, `Columbia River Tri-Cities` | contributor | S003 (.30,.55,1.0)→(.70,.50,1.2). S007 second crop (.70,.55,1.4). S010 pull back (.55,.50,1.3)→(.50,.50,1.0) | kind: *About 8,500 years ago* / line: *Columbia River near Kennewick, Washington* / sub: *[credit]* | No | verify | FIND. Fallback: D-30h |
| **A-064** C07-S012 | A Florida wetland near Titusville (pond, marsh, cypress) | Search: `Merritt Island National Wildlife Refuge marsh`, `St. Johns River marsh Titusville`, `Florida pond cypress`. USFWS photos are PD. **Do not caption it as the Windover pond** | USFWS / contributor | (.40,.60,1.0)→(.60,.50,1.25) | kind: *More than 7,000 years ago* / line: *Wetland near Titusville, Florida* / sub: *[credit]* | No | PD-USGov-USFWS if so | FIND. Fallback: D-30i |
| **A-065** C07-S018; C13-S008 | A Stallings fiber-tempered potsherd | Search: `Stallings pottery`, `fiber-tempered pottery Savannah River`, `Stallings Island Peabody Museum`, `Late Archaic fiber-tempered sherd`. Museum open-access releases (CC0) would be ideal | museum collection | (.30,.50,1.2)→(.70,.50,1.2) along the surface | kind: *About 5,000 years ago* / line: *Stallings fiber-tempered pottery sherd* / sub: *[museum, catalogue no.]* | No | needs clearance | FIND. Fallback: D-17 |
| **A-066** C08-S005 | Watson Brake survey map or LiDAR image, or a mound photograph | Search: `Watson Brake mounds`, `Watson Brake Louisiana LiDAR`, `Watson Brake Ouachita River`. Saunders et al. 1997 survey plan: published in *Science*, copyright; **do not copy it** | Louisiana / contributor | (.50,.50,1.0)→(.50,.50,1.25) | kind: *About 5,400 years ago* / line: *Watson Brake mound complex, Louisiana* / sub: *[credit]* | No | licence unknown. **If nothing is cleared, drop A-066; the D-18 plan carries both scenes** | FIND (optional) |
| **A-067** C08-S017, S020; C12-S024; C13-S008 | Poverty Point: Mound A from the ground, and an aerial or LiDAR of the ridges | Search: `Poverty Point State Historic Site`, `Poverty Point Mound A`, `Poverty Point aerial`, `Poverty Point LiDAR`. Several Commons photographs exist; licences vary (CC BY-SA likely). UNESCO WHC 1435 dossier images: check terms | contributor / State of Louisiana / USGS | S017 (.50,.75,1.0)→(.50,.40,1.35) up the slope (hold 10 s). S020 (.55,.50,1.5)→(.50,.50,1.0) raking light | kind: *c. 1300 BC · about 70 feet* / line: *Mound A, Poverty Point, Louisiana* / sub: *[credit]* | No | verify | UNVERIFIED / FIND |
| **A-068** C09-S003, S007; C12-S015 | Grave Creek Mound, Moundsville, West Virginia: the cone against the sky | Search: `Grave Creek Mound`, `Grave Creek Mound Moundsville`; HABS record at the Library of Congress (HABS WV) is PD (save by hand) | contributor / HABS | S003 (.50,.80,1.0)→(.50,.45,1.3) up the cone. S007 (.50,.45,1.4)→(.50,.55,1.0) | kind: *Around 250 BC* / line: *Grave Creek Mound, Moundsville, West Virginia* / sub: *[credit]*. C12-S015 adds tag *1838* | No | verify | FIND |
| **A-069** C09-S011 | Serpent Mound seen from above, curves clear | Commons `File:The_Great_Serpent_Mound.jpg` (Eric Ewing, CC BY-SA 3.0; **aerial not confirmed**). LOC HABS record loc.gov/pictures/item/oh2016/ (likely PD). Romain figure (CC BY 4.0, verify). **Do not use Stephen Alvarez aerials** (copyright). Fallback: **Squier and Davis plate of the Serpent (as I recall Plate XXXV, UNVERIFIED)**, which is PD and period-correct | contributor / HABS / Squier and Davis 1848 | (.20,.50,1.0)→(.80,.50,1.25) along the curves | kind: *Date disputed* / line: *Serpent Mound, Adams County, Ohio* / sub: *[credit]* | No | CC BY-SA 3.0 / PD | UNVERIFIED |
| **A-070** C11-S003 | Mesa Verde landscape (mesa, canyon) | Search: `Mesa Verde National Park`, `Mesa Verde mesa top`, NPS images | NPS | (.30,.55,1.0)→(.70,.50,1.25) | kind: *Around AD 550* / line: *Mesa Verde National Park, Colorado* / sub: *National Park Service, [photographer]* | No | PD-USGov-NPS | UNVERIFIED (very likely to exist) |
| **A-071** C11-S009 | A Mesa Verde early-village or pithouse site, no remains | Search: `Mesa Verde Basketmaker pithouse`, `Mesa Verde Step House`, `Chaco Basketmaker pithouse`. NPS meve/chcu | NPS | (.50,.55,1.0)→(.50,.45,1.3) | kind: *Around AD 750* / line: *[site], Mesa Verde National Park* / sub: *NPS, [photographer]* | No | PD-USGov-NPS | FIND. Fallback: D-23 |
| **A-081** C12-S004, S005 (ghost) | A page of Jefferson's *Notes on the State of Virginia*, Query XI, the barrow passage, legible lines | Source: archive.org `notesonstateofvir00injeff` (save by hand); Commons may also hold a scan: search `Notes on the State of Virginia 1787 page`. Do **not** state a page number until the editor finds the passage | Thomas Jefferson; first printed 1785, London ed. 1787 (edition on the scan) | (.50,.30,1.0)→(.50,.60,1.15) down the printed lines | kind: *1780s* / line: *Notes on the State of Virginia, Query XI* / sub: *[edition and date], [scan source]* | No | PD (age) | UNVERIFIED |
| **A-084** C12-S019 | A Hopewell object, such as a copper cutout or a mica piece | Search: `Hopewell copper cutout`, `Hopewell Culture NHP museum`, `Hopewell platform pipe`, `Hopewell mica`. NPS Museum treasures page hocu2656; **Ohio History Connection photos need clearance** | Hopewell culture, c. AD 1–400 | (.50,.50,1.0)→(.50,.50,1.3) | kind: *Named for the farm's owner* / line: *[object], Hopewell culture, c. AD 1–400* / sub: *[holder], [photographer]* | No | NPS PD if NPS-held; else needs clearance | FIND |
| **A-085** C12-S020 | A page or non-burial figure from Cyrus Thomas, *Report on the Mound Explorations of the Bureau of Ethnology*, 1894 (title page is safest) | Source: Smithsonian repository 10088/91661; archive.org `bureauofethnology00thomrich`. **No burial figures** | Cyrus Thomas, Bureau of Ethnology, 1894 | (.50,.35,1.0)→(.50,.30,1.25) | kind: *1894* / line: *Cyrus Thomas, Report on the Mound Explorations of the Bureau of Ethnology* / sub: *[source scan]* | No | "No Copyright – United States" per SI snippet; verify | UNVERIFIED |
| **T-01** C00-S042; C03-S004; C04-S005 | Typographic card, no image: "1964 · Science · Haynes" in Cinzel on parchment | none (built in-house) | — | static, faint push | no caption needed (it is itself the credit line) | No | OFL font | OK [C-054][C-179] |

### B. Paintings (PAINTING). Six scenes; two of them are portraits, one is a panorama, three need natural-history art

| Scene ID(s) | Must show | Commons search / file | Artist, date | Crops (focus x, y, zoom) | Caption (kind / line / source) | Depth | Licence | Status |
|---|---|---|---|---|---|---|---|---|
| **A-010 / A-011** C01-S019, S020 | A painted scene of Ice Age mammals: mammoth and mastodon first; a second crop or second painting on ground sloth, camel, horse, dire wolf, American lion | **Primary (American subjects):** Charles R. Knight (1874–1953), reconstructions painted for the American Museum of Natural History and others. Search: `Charles R. Knight mastodon`, `Charles R. Knight mammoth`, `Charles R. Knight Smilodon dire wolf Rancho La Brea`, `Charles R. Knight ground sloth`, `Knight Megatherium`, `Knight Pleistocene mammals mural`. Knight died in 1953, so life-plus-70 PD abroad since 2024, but **in the US only works first published before 1931 are PD**: use a work with a documented publication date of 1930 or earlier (for example reproduced in a pre-1931 book or in *Natural History*); the Commons page must carry a PD-US tag with that date. **Do not assume any later Knight mural is PD.** **Secondary:** Heinrich Harder (1858–1935), *Tiere der Urwelt* collector cards, 1916 onward (PD worldwide). Search: `Heinrich Harder Tiere der Urwelt`, `Harder Mammut`, `Harder Megatherium`. Harder's animals are largely Eurasian or South American: use only for the "Ice Age mammals" frame and keep the line general. **Third option:** a 19th-century engraved reconstruction (for example Édouard Riou for Figuier, *La Terre avant le déluge*, 1860s), flagged to QC as a period book illustration, not a painting; use only if nothing else clears. All file names UNVERIFIED | Knight c. 1897–1930 (exact work and year from the file page); Harder c. 1916–1920 | A-010 S019: (.55,.55,1.0)→(.60,.50,1.3) into the largest animal. A-011 S020: detail crops of a different animal, (.30,.55,1.5)→(.40,.50,1.8), then (.75,.50,1.5)→(.65,.50,1.8) | kind: *A later reconstruction* / line: *[title], painted [year]* / sub: *[Artist], [year] · a later reconstruction, not a record* | Try `depth=True`; keep it only if the cut-out on animals is clean | PD-US only if first published by 1930; Harder PD | FIND |
| **A-012** C06-S006 | Mammoths or a ground sloth, painted; a different image from A-010/011 | Same search family as above. Choose a **different work** (or a different animal from the same mural); the narration (Paul S. Martin, 1960s and 1973) is about hunters, but **do not show people hunting**: use animals only | as above | (.50,.55,1.0)→(.50,.48,1.35) | kind: *1960s · 1973 · Paul S. Martin* / line: *[title], painted [year]* / sub: *[Artist], [year] · a later reconstruction, not a record* | try, as above | as above | FIND. **If nothing clears, use D-06 (mammoth outline) for C06-S006 and say so in the handoff** |
| **A-080** C12-S003 | Portrait of Thomas Jefferson, shown complete over a blurred copy (`portrait=.3`), name card on the right | **First choice:** Mather Brown, *Thomas Jefferson*, 1786 (painted in London, the year before the *Notes* were printed there; search `Mather Brown Thomas Jefferson 1786`). **Second:** Rembrandt Peale, *Thomas Jefferson*, 1800 (search `Rembrandt Peale Thomas Jefferson 1800`; I recall `File:Thomas_Jefferson_by_Rembrandt_Peale,_1800.jpg`, UNVERIFIED). **Third:** Charles Willson Peale, 1791 | artist and year as above | `portrait=.3`, push (.50,.40,1.0)→(.50,.34,1.1) | kind: *The 1780s* / line: *Thomas Jefferson, as [artist] painted him in [year]* / sub: *[artist], [year] · [collection]* | No (portrait mode) | PD (age) | UNVERIFIED |
| **A-082** C12-S010 | One scene of the Dickeson/Egan panorama showing mounds as landscape. **No excavation of remains, no skeletons, no figures digging.** Review every scene frame; reject any that shows human remains | Source: Saint Louis Art Museum obj. 34:1953, slam.org/collection/objects/841/ (PD per the SLAM record, as seen in a snippet). Commons may hold a category `Panorama of the Monumental Grandeur of the Mississippi Valley` (search that phrase). Scene number to be chosen by the editor | John J. Egan for Dr. Montroville W. Dickeson, c. 1850; distemper on cotton muslin | (.25,.50,1.0)→(.75,.50,1.0) slow pan across the scene | kind: *The legend* / line: *Panorama of the Monumental Grandeur of the Mississippi Valley* / sub: *John J. Egan for Montroville W. Dickeson, c. 1850 · a 19th-century imagining, made when many Americans credited the mounds to a lost race* [C-156] | Maybe, if figures are clean; probably not | PD (2-D work of c. 1850); the museum's photograph terms to confirm | UNVERIFIED |
| **A-083** C12-S012 | Portrait of Andrew Jackson, complete over a blurred copy (`portrait=.3`), name card right | **First choice:** a portrait close to 1830, for example Ralph E. W. Earl (Jackson's studio painter, 1830s; search `Ralph Earl Andrew Jackson`). **Second:** Thomas Sully, *Andrew Jackson*, 1824 (search `Thomas Sully Andrew Jackson 1824`). **Third:** Asher B. Durand, 1835. Whichever is used, the caption states the painting's year, which may be earlier than 1830 | artist and year as above | `portrait=.3`, push (.50,.40,1.0)→(.50,.34,1.1) | kind: *President, 1830* / line: *Andrew Jackson, as [artist] painted him in [year]* / sub: *[artist], [year] · [collection]* | No (portrait mode) | PD (age) | UNVERIFIED |

**Art totals:** 41 asset codes (A-001–A-005, A-010–A-012, A-040–A-044, A-050–A-071 [22], A-080–A-085 [6, of which A-081, A-084, A-085 are documents or objects]) plus the typographic card T-01. Of the 41: 6 `PAINTING` scenes (A-010, A-011, A-012, A-080, A-082, A-083), 35 `ARTIFACT` items. Status: **23 FIND** (A-004, A-010–A-012, A-043, A-050–A-053, A-055–A-059, A-061–A-066, A-068, A-071, A-084) and **18 UNVERIFIED** (a file name or a named source that the editor must confirm: A-001–A-003, A-005, A-040–A-042, A-044, A-054, A-060, A-067, A-069, A-070, A-080–A-083, A-085, where A-040, A-042 and A-067 are also partly FIND); T-01 is OK. Lowest-risk (federal, very likely to exist): A-003, A-054, A-070, A-053 (NOAA).

---

## Map plan

**Applies to every map in this episode.**
- Base: Natural Earth land, coast and rivers (PD) via `ParchmentMap`. Mountain symbols and desert stipple come from the engine's `regions.geojson`. **No borders, no polities, no tribal territories, no `MAP.empire`.** Atlas source line for all maps: *Base map: Natural Earth (PD). Overlays hand-drawn after the sources named per map.*
- Cities / sites are drawn as `MAP.place` pins (sites are places, not settlements). Coordinates in the gazetteer below are **approximate placement points taken from general knowledge, not surveyed positions**; the editor checks each against the NPS, UNESCO or paper page and nudges the pin so it sits on the right river or valley. Never print coordinates on screen.
- Routes are `MAP.route` arrows (solid in the engine; **hypothesized routes need a dashed variant, see gaps**).
- Army blocks (`MAP.army`) are **not used**. No unit blocks, no "campaign" language.

### Engine gaps the editor must cover with small custom layers (follow the `route` pattern: `draw(c, t, z)` with `draw.world = True`)
1. **Soft polygon wash with dashed edge** for ice sheets, exposed plain, corridor shading, drowned shelf and "glow" areas (none in `ParchmentMap`).
2. **Dashed arrow** for every route labeled "hypothesized" or "debated".
3. **Modern state lines** for the locators M-00, M-01, M-19 (`assets/geo` has only land, rivers and regions). Option A: add Natural Earth admin-1 lines (PD) as a new geojson. Option B (fallback): no lines, only small-type state names via `MAP.label`.
4. **Lowered shoreline (about −400 ft)**: no bathymetry file ships with the engine. Option A: add the Natural Earth 200 m bathymetry layer (PD) as a stand-in and label it "approximate"; on the Bering and Chukchi shelves the difference from −400 ft (about 120 m) is small. Option B: hand-trace from Clark et al. 2009.
5. **Antimeridian**: see the Look summary.
6. **Land resolution**: check that `land.geojson` is detailed enough for the close insets (Puerto Rico, Santa Rosa Island and the Santa Barbara Channel). If coasts look jagged or missing at zoom above about 3, use a drawn ink inset instead.
7. **Hollow pins** ("debated") need a variant of `MAP.place` (a ring with no fill).

### Gazetteer (lon, lat), approximate placement points
White Sands (-106.2, 32.8) · Cooper's Ferry, lower Salmon River (-116.3, 45.6) · Gault (-97.7, 30.9) and Friedkin on Buttermilk Creek (-97.5, 30.95), same central-Texas district, use leader lines · Meadowcroft (-80.5, 40.3) · Page-Ladson, Aucilla River (-84.0, 30.2) · Paisley Caves (-120.6, 42.7) · Monte Verde (-73.2, -41.5) · Santa Rosa Island (-120.1, 34.0) · Santa Barbara Channel (-119.8, 34.2) · Blackwater Draw (-103.3, 34.3) · Naco (-109.95, 31.35) · Lehner (-110.2, 31.5) · Murray Springs (-110.15, 31.6) · Anzick, Shields River Valley near Wilsall (-110.6, 46.0) · Folsom (-103.9, 36.8) · Upward Sun River, **generalized to the Tanana valley** (-146.0, 64.1) · Kennewick (-119.1, 46.2) · Colville Reservation marker (-118.8, 48.4) · Windover, Titusville (-80.8, 28.6) · Phillips Spring, Missouri (-93.3, 37.9; UNVERIFIED) · Stallings Island, about eight miles upstream from Augusta (-82.1, 33.55; UNVERIFIED) · Watson Brake (-92.1, 32.6) · Poverty Point (-91.4, 32.64) · Las Capas (-111.1, 32.4) · Ortiz site, Cabo Rojo (-67.2, 18.0) · Grave Creek (-80.74, 39.92) · Adena estate, Chillicothe (-83.0, 39.35) · Serpent Mound (-83.43, 39.03) · Newark (-82.43, 40.06) · Mound City (-83.0, 39.37) · Mesa Verde (-108.45, 37.2) · Chaco Canyon (-107.96, 36.06) · Salt and Gila rivers, Phoenix area (-112.0, 33.4) · Edgar Hoener, American Bottom, southwest Illinois (about -90.2, 38.4; **location UNVERIFIED, check C-170's source**) · Obsidian Cliff (-110.7, 44.8) · Idaho obsidian (-112.2, 44.3) · Lake Superior copper (-88.4, 47.2) · southern Appalachian copper (-84.4, 35.0) · Blue Ridge mica (-82.1, 35.9) · Gulf coast shell origin (-85.5, 29.8) · Hawaiian Islands (-157.0, 20.5) · Mississippi bottomland near the future Cahokia (-90.1, 38.65; **no town drawn**).

### M-00 — Master continent (C00-S012, S026, S027, S037–S039, S046; C06-S027; C10-S017)
- **Box & camera keys:** BOX-NA. C00-S012 (-105, 42, 0.27) slow drift to (-95, 38, 0.27). C00-S026 start wide (-105, 42, 0.27) → Alaska (-152, 64, 0.76) → Florida (-82, 28, 1.14) → Puerto Rico (-66.4, 18.2, 2.8). C00-S027 push to the Mississippi valley (-92, 38, 0.68). C00-S037 hold, very slow drift (-100, 42, 0.27→0.30). C06-S027 slow pull to the full continent (-100, 42, 0.27). C10-S017 (-100, 42, 0.27).
- **Border snapshots:** none. Faint present-day state lines only in C00-S026 and fading out at C00-S027 (gap 3).
- **Labels / pins / arrows:** inset labels "Alaska", "Florida", "Puerto Rico" (`MAP.label`, small Cinzel). C00-S039: faint site pins White Sands, Cooper's Ferry, Watson Brake. C00-S046: pins White Sands, Cooper's Ferry, Page-Ladson. C06-S027: soft words "Plains" (-100, 41), "Northwest" (-120, 46), "Southeast" (-84, 33), fading in; they are regional names, not borders and not nations. C10-S017: a broad dashed arrow starting in the north (-105, 52) heading south (the bow) and a second, shorter arrow from the Southwest northward (the maize; start (-108, 33)); no labels beyond "a new weapon" and "a crop from Mexico".
- **Approximate areas:** none drawn. C00-S037 is deliberately **label-free**.
- **Atlas source:** Natural Earth (PD). Claims: C-015, C-038, C-143, C-187 (and C-188 for the C00-S037/038 silence).

### M-01 — Locator, White Sands (C00-S005; C02-S002; C05-S017)
- **Box & keys:** BOX-NA. (-100, 45, 0.30) → (-106.2, 32.8, 3.4) over the scene (zoom in on the Tularosa Basin, V about 10°).
- **Layers:** pin "White Sands · New Mexico" with a glow ring; small type "New Mexico, USA"; faint state lines (gap 3). C02-S002 adds the small italic tag "if the dates are right".
- **Approximate:** the pin is a place, not the extent of the footprint beds. **Atlas source:** Natural Earth (PD). Claim: C-022.

### M-02 — Ice Age northern hemisphere, about 26,000 years ago (C00-S014, S033, S049; C01-S002–S014; C02-S024, S025; C04-S018)
- **Box & keys:** BOX-NH (zoom constant 51.2). C00-S014 and S033 hold wide (-100, 60, 0.22). C01-S002 start at the strait (-158, 66, 1.16) with slow zoom in; C01-S004 pull out to the whole northern hemisphere (-70, 62, 0.27); C01-S005 push continues; C01-S006 hold on the gauge; C02-S024 pull from White Sands (-106, 33, 1.0) north to the ice wall (-110, 50, 0.8); C04-S018 hold (-125, 45, 0.7).
- **Border snapshots:** none.
- **Layers (all custom, all soft and dashed, all "approximate"):**
  1. Ice-sheet washes: Laurentide, Cordilleran, Greenland, and the northern Europe sheets. Label only "Laurentide" and "Cordilleran" (names the script uses) and "ice margins approximate"; label Greenland and Europe only as "ice (approximate)". Trace from the published reconstruction (Clark et al. 2009, *Science* 325), not from memory. Sanity anchors only (±3°): Laurentide south edge near 40°N across the Ohio–Illinois–Iowa belt; Cordilleran south to about 47–48°N near Puget Sound and Montana; Fennoscandian sheet to about 52°N in Germany and Poland.
  2. Coast animation: today's coast fades to the lowered shoreline (gap 4), dashed, labeled "coastline: −400 ft (approximate)". The Siberia–Alaska gap closes as the strait fills with land colour; a faint modern-coast outline stays, labeled "Bering Strait (today)".
  3. Sea-level gauge in screen space on the right margin: "sea level about −400 ft" [C-005]; at C04-S018 it rises to "risen about 400 feet".
  4. C01-S011: blue wash returns over the strait with the key "open water: from at least 46,000 years ago" [C-009].
- **Textbook picture (C01-S012–S014 and C00-S044/S045):** a thin land strip with one arrow across it, note "The old textbook picture"; then the strip widens into the plain and the arrow dissolves, text "A land, not a causeway" [C-180].
- **Approximate areas and notes:** everything above is approximate; note line in small italics at the first ice frame: "Ice and shoreline redrawn by hand from published reconstructions; margins approximate."
- **Atlas source:** Natural Earth (PD) + hand-drawn overlay after Clark et al. 2009 (*Science* 325). Claims: C-003, C-004, C-005, C-007, C-009, C-011, C-180.

### M-03 — Beringia close-up (C01-S008–S026; C06-S025; C13-S007)
- **Box & keys:** BOX-NA (constant 34.1). C01-S008 from the strait (-163, 66, 1.7) to the whole plain (-160, 65, 0.68). C01-S016 pan southeast (-140, 62, 0.85). C01-S017 push to the meeting line (-120, 58, 1.14). C01-S021–S025 (-150, 64, 0.85). C06-S025 push to Alaska (-148, 64, 1.14). C13-S007 first of three recap pushes (-158, 65, 0.85).
- **Layers:** (1) exposed-plain wash on the Bering and Chukchi shelves, **approximate** (gap 1, gap 4), label "Beringia" (Cinzel, wide tracking, drawn in like ink) at about (-168, 64) [C-006]; (2) "Bering Strait (today)" at (-169, 66); (3) a soft north–south arrow across the plain with **no distance figure**, text "width debated" [C-008]; (4) timeline tag "2022 study · land bridge last rose about 35,700 years ago" [C-009] (drawn in the engraved ribbon, not on the map); (5) steppe-tundra note "Steppe-tundra" [C-012]; (6) ice wash south and east with labels "Cordilleran" and "Laurentide" and "ice margins approximate"; they meet along the Rocky Mountain foothills (roughly -122 to -112, 52 to 62, approximate); a short dashed arrow runs south from Alaska and stops at the ice, "inland route closed" [C-011]; (7) founding-population glows: a stronger one over Beringia, a fainter one at the **left frame edge** for northeast Asia (label "northeast Asia (others)" set at (-176, 64) with an arrow-tip "→ beyond the map edge"), a bracket "in or near Beringia" [C-019], labels "Beringia (Moreno-Mayar et al., 2018)" and "northeast Asia (others)"; (8) split at "about 20,000 years ago": northern pool labeled "Ancient Beringians" over interior Alaska, second glow slides south of the ice edge, dashed, "all other Native Americans (ancestors)" [C-016, C-017, C-018]; (9) pin "Upward Sun River, Alaska — Chapter 6" at the generalized Tanana-valley point [C-015], **no photo, no remains**.
- **Approximate / debated:** plain extent, width, and where the founding population lived are all labeled "approximate" or "debated". **Atlas source:** Natural Earth (PD) + hand-drawn overlay after Clark et al. 2009 (ice) and the NPS Beringia pages (dossier M2; verify). Claims: C-006, C-008, C-009, C-011, C-012, C-015–C-020.

### M-04 — Earliest sites (C03-S002–S036; C13-S007)
- **Box & keys:** BOX-L48 (constant 13.65). C03-S002 start (-100, 40, 0.30) → Idaho (-116.3, 45.6, 1.4). S006 (-98, 31, 2.3). S010 back to Idaho (-116.3, 45.6, 1.4). S013 for the Pacific arc, use BOX-NA instead: (-135, 50, 0.49). S015 (-80.5, 40.3, 2.3). S018 (-97.5, 30.9, 2.3). S022 (-84.0, 30.2, 2.3). S032 (-120.6, 42.7, 2.3). S034 and S036 pull to the lower 48 (-96, 38, 0.30).
- **Pins (hollow = debated, solid = established; legend "established" / "debated"):** solid: Cooper's Ferry [C-033, grade B], Friedkin [C-036, A], Page-Ladson [C-038, A], Paisley Caves [C-041, B]. Hollow: Gault [C-040, C], Meadowcroft [C-046, C]. Each pin carries its state in small type (Idaho, Texas, Pennsylvania, Florida, Oregon). White Sands appears hollow in the S034–S036 summary views [C-022].
- **C03-S013 Pacific arc:** BOX-NA; a dashed arc starting at the **left edge of the frame** labeled "stone tools from Japan (off the map)" runs to Cooper's Ferry; label 1 "excavators: a resemblance"; label 2 "Ben Potter and others: superficial" [C-034]. Hold 12 s.
- **C03-S014:** faint coast arrow, dashed, "hypothesized", "see Chapter 4" [C-035].
- **C03-S035:** four pins ring (Florida, Texas, Oregon, Idaho) and a caption line "People in Florida, Texas, Oregon and Idaho by a little over 14,000 years ago"; the ribbon draws a "floor" line [C-033, C-036, C-038, C-041].
- **C03-S036:** question mark in ink between Idaho, Texas and Florida, ghosted corridor, "Which way did they come?" [C-053].
- **Approximate areas:** none drawn besides the ghosted corridor (see M-05). **Atlas source:** Natural Earth (PD); pins from the ledger.

### M-04i — Hemisphere inset, Monte Verde (C03-S025)
- **Box & keys:** BOX-AM (constant 21.3). (-85, 0, 0.22) pull out to the hemisphere, then push to (-73.2, -41.5, 0.9).
- **Layers:** pin "Monte Verde · Chile — date disputed" (hollow) [C-045, C-048, C-049, C-051]. No site photo. **Source:** Natural Earth (PD).

### M-05 — Two roads south (C04-S002–S019)
- **Box & keys:** BOX-NA. S002 (-122, 56, 0.9) push to the gap; S003 pan south to north along the corridor (-118, 52, 0.9)→(-122, 60, 0.9); S004–S007 hold (-120, 56, 0.9); S011 pan along the coast (-160, 58, 0.9)→(-122, 42, 0.9); S012 slow pull (-130, 50, 0.7); S017 push over the drowned shelf (-128, 48, 1.14).
- **Layers:** ice washes Cordilleran and Laurentide with a thin dark gap widening "about 15,000 years ago · ice margins approximate" [C-052]; the gap fills pale: "the ice-free corridor · about 1,500 km · hypothesized route" with a **scale bar measured as 1,500 km in this projection (about 13.5° of latitude)** [C-052]; dashed arrow along the corridor "the textbook road", note "The old textbook picture" [C-054]; five or six small unlabeled sample dots along the corridor for the 2016 sediment DNA, tag "2016 · Willerslev and colleagues · ancient DNA in sediments" [C-053] (dots only, no count; the paper's sample sites are not in the ledger, so the dots are schematic); corridor shading pale "open: about 15,000 years ago" → green "habitable: about 12,600 years ago", bison note "genetics about 13,000" [C-052, C-053]; coast arrow dashed from Beringia down the Pacific coast, "kelp highway — hypothesized" [C-055]; today's coast solid and the Ice Age shoreline dashed and softer, label "the old shoreline lies under the sea"; second arrow (corridor) "joins at a later key"; S017 the dashed shelf is tinted blue "earliest camps probably drowned" [C-055].
- **Approximate:** both routes, the shoreline, the corridor limits. Every route label contains "hypothesized". **Source:** Natural Earth (PD) + overlay after Pedersen et al. 2016 (*Nature*; **redrawn, never copied**: copyright Nature) and Clark et al. 2009.

### M-05s — Santa Rosa Island (C04-S013–S015)
- **Box & keys:** BOX-L48 (constant 13.65), zoom from the coast (-122, 36, 1.4) to the island (-120.0, 34.1, 4.6) (gap 6).
- **Layers:** label "Santa Rosa Island · California"; the channel shown as open water; dashed line mainland (-119.7, 34.4) → island (-120.1, 34.0) labeled "watercraft needed" and "capable of crossing the Santa Barbara Channel" [C-056]. **No distance figure, no remains, no photo of the dig.** **Source:** Natural Earth (PD).

### M-06 — Clovis sites (C05-S002–S026) and M-06a San Pedro Valley (C05-S013–S016)
- **Box & keys:** BOX-L48. S002 (-103.3, 34.3, 1.4). S009 pan northeast (-103.9, 36.8, 1.4). S010 pull (-105, 36, 0.46). M-06a: S013 (-110.1, 31.5, 3.4). S026 pull back (-100, 38, 0.30).
- **Pins:** Blackwater Draw "type site" [C-058]; Naco [C-068]; Lehner [C-069]; Murray Springs [C-070]; Anzick [C-062]; Gault; Friedkin; Folsom "1927 · see Chapter 6" [C-082]. Lehner label counts: "mammoth remains · 13 points · butchering tools · 2 hearths" [C-069].
- **S010 note:** the narration says "ten Clovis sites" (Waters 2020) [C-059]; **only seven site names are in the ledger**. Draw the seven and put "10 sites" in the caption text only. **Do not invent three more pins.**
- **No distribution layer** (dossier: not found). S026 "pins fill in" means these seven only, plus a line from Anzick to "today" on the ribbon [C-064].
- **Source:** Natural Earth (PD); sites from the ledger.

### M-07 — Megafauna (C06-S004)
- **Box & keys:** BOX-L48, (-100, 40, 0.28).
- **Layers:** **no ranges.** The seven group names (mammoth, mastodon, ground sloth, camel, horse, dire wolf, American lion [C-013]) are set as a **column of words over the empty continent** (not at geographic spots, because a place would imply a range) and fade one by one; a counter "about three dozen kinds of large animals lost" [C-071]; extinction ticks on the ribbon. **Source:** Natural Earth (PD); labeled "schematic".

### M-08 — Bering Strait flooding (C06-S022)
- **Box & keys:** BOX-NA, (-162, 65.5, 0.85) zoom to (-166, 65.5, 1.7).
- **Layers:** the plain wash from M-03 shrinks over two keys, "about 13,000 years ago" and "about 11,000 years ago"; the strait reopens. Only a fade of the plain; **no intermediate coast positions are invented** (a gap between 13,000 and 11,000 is the ledger's range [C-010, grade C]). Caption "drowned between about 13,000 and 11,000 years ago (debated)". **Source:** Natural Earth (PD) + overlay after Jakobsson et al. 2017 and Pico et al. 2020 (per C-010); approximate.

### M-09 — Settling in, lower 48 (C07-S002–S025)
- **Box & keys:** BOX-L48. S002 (-119.1, 46.2, 1.4); S009 Colville (-118.8, 48.4, 1.4); S011 Florida (-80.8, 28.6, 2.3); S017 Missouri (-93.3, 37.9, 2.3); S019 Savannah River (-82.1, 33.55, 2.3); S022 and S023 full (-96, 38, 0.30); S025 push to northeast Louisiana (-92, 32.6, 1.4) with a single ring of light.
- **Pins:** Kennewick [C-089], Colville marker "Confederated Tribes of the Colville Reservation: closely related" **as a point, never as an outline** [C-092]; Windover [C-100]; Phillips Spring "local or brought in? debated" [C-111]; Stallings Island "about eight miles upstream from Augusta · freshwater mussels" [C-108, C-109].
- **S023 labels:** pins pulse with "burial", "crops", "pottery" [C-101, C-110, C-108]. **No image of remains.** **Source:** Natural Earth (PD).

### M-10 — Arctic Small Tool arrow (C07-S020, S021)
- **Box & keys:** BOX-NA, (-100, 70, 0.49) pan along the arrow from (-150, 68, 0.6) to (-70, 74, 0.6).
- **Layers:** soft dashed arrow Alaska → across the Arctic → Greenland, passing approximately (-165, 67), (-140, 69), (-115, 69), (-95, 71), (-75, 74), (-60, 76); label "Arctic Small Tool tradition · some 4,000 – 5,000 years ago" [C-123]. **Approximate path** (the claim gives only the endpoints). **Source:** NPS summary (C-123); Natural Earth (PD).

### M-11 / M-11p — Monuments, maize, canals; Puerto Rico (C08-S002–S026)
- **Box & keys:** BOX-L48. S002 Watson Brake (-92.1, 32.6, 1.14) with a small inset of North America; S009 pan along the maize arrow (-104, 26, 0.68) → (-108, 33, 0.68); S010 hold; S015 Poverty Point plan (see M-12); S022 Las Capas (-111.1, 32.4, 2.3); S024 pull back (-100, 32, 0.46). M-11p: S012 zoom to Puerto Rico (-66.5, 18.2, 4.6) (gap 6); S014 pin Cabo Rojo (-67.2, 18.0, 4.6).
- **Layers:** pins Watson Brake [C-104] ("about 5,400 years ago · Louisiana"), Poverty Point [C-115], Las Capas [C-160], "Ortiz site · Cabo Rojo · published dates differ" [C-144]; maize arrow from central Mexico (-101, 20) via (-106, 26) to Arizona and western New Mexico (-109, 33), dashed, "maize, by about 2100 BC" [C-114]; **debate S010:** one dotted chain of small pins "Merrill et al.: passed group to group" and one solid single arrow "Jane Hill, Peter Bellwood: migrating farmers" [C-113]; the chain's intermediate pins are **schematic dots, not sites**, and the caption says "schematic"; S025 three labeled marks "monuments · crops · irrigation" [C-104, C-114, C-160]; Puerto Rico label "Puerto Rico · an age before pottery" [C-143].
- **Approximate:** arrows and chains (both are schematic). **Source:** Natural Earth (PD); ledger C-104, C-113, C-114, C-160.

### M-12 — Poverty Point plan (C08-S015, S016) — built as an ink plan, `doc.scene` on parchment
- **Geometry (follow the published plan, UNESCO WHC 1435 / State of Louisiana; confirm before drawing):** six concentric C-shaped ridges around an open plaza, open on the east side toward the bayou bluff; Mound A outside the outer ridge on the west; Mound B to the north-northwest. Draw each ridge on in turn (about 0.6 s each). Scale bar and a bracket for "outer ridge about 0.7 mile across" [C-116]; Mound A highlighted "c. 1300 BC · about 70 feet" [C-119, C-122]. No other dimensions on screen.
- **Source:** drawn by hand after the published plan; credit "Plan redrawn after [source]". A copy of a copyrighted survey drawing must not be used. FIND a PD plan or LiDAR product (USGS) if available; otherwise the redrawn plan stands. Approximate to the published geometry; labeled "after published plans".

### M-13 — Ohio Valley (C08-S027; C09-S002–S017; C10-S003)
- **Box & keys:** BOX-L48. C08-S027 push north up the Mississippi and Ohio (-92, 33, 0.97) → (-86, 38, 1.14). C09-S002 Grave Creek (-80.74, 39.92, 3.4); S005 hold (-83.0, 39.4, 3.4); S006 Chillicothe (-83.0, 39.35, 4.6); S010 Serpent Mound (-83.43, 39.03, 4.6); S016 slow pull (-82.5, 39.5, 2.3); S017 glow label.
- **Pins:** Grave Creek Mound · West Virginia · around 250 BC [C-127]; Adena estate · Chillicothe · "Thomas Worthington's estate" [C-126]; Serpent Mound · Adams County, Ohio · **"date disputed" (hollow)** [C-128, C-129, C-130].
- **Labels:** "ADENA (archaeologists' label)" and, in C10-S003, "HOPEWELL (archaeologists' label)" as **soft words only**. **I recommend against the shaded dots in the storyboard (C09-S005)**: dots at invented positions would read as a site list or a territory. S017 broad glow labeled "a ceremonial heartland" [C-124, C-125].
- **Approximate:** the glow and the two culture labels, all marked "archaeologists' label". **Source:** Natural Earth (PD).

### M-14 / M-14b — Newark plate with moonrise line (C10-S002–S006)
- **Built as a picture, not a ParchmentMap:** `doc.art` of the A-041 plate with screen-space overlays. Caption stays on screen: *E. G. Squier and E. H. Davis, Ancient Monuments of the Mississippi Valley, 1848 · Newark, Ohio* [C-132–C-134].
- **S002:** the Octagon drawn on (a stroke tracing the plate's octagon). **S004:** three pushes (circle, square, octagon). **S005:** horizon line along the plate's top edge; a gold marker shifts left and right across a short arc in a slow cycle labeled "an 18.6-year cycle" [C-134]. **S006:** the marker settles and a line is drawn **from the centre of the Observatory Mound (the small circle-and-mound attached at the Octagon's gateway on the plate) through the centre of the Octagon to the horizon**, text "northernmost moonrise, 18.6-year cycle", "1982 · Hively and Horn, Earlham College", "within half a degree" [C-134]. Direction follows the plate's own geometry; **do not print a compass bearing**.
- **Label the overlay:** small italic "Moonrise line added: after Hively and Horn, 1982. Not on the 1848 plate." **Source:** Squier and Davis 1848 (PD) + overlay.

### M-15 — Hopewell materials (C10-S007–S016)
- **Box & keys:** BOX-L48, (-96, 38, 0.21) wide; S011 slow push (-96, 40, 0.25); S016 push into Ohio (-83, 39.4, 1.4).
- **Arrows (one object per arrow, legend "materials", not "trade routes"):** obsidian from Obsidian Cliff (-110.7, 44.8) and Idaho (-112.2, 44.3); copper from Lake Superior (-88.4, 47.2) and the southern Appalachians (-84.4, 35.0); mica from the Blue Ridge (-82.1, 35.9); shell from the Gulf coast (-85.5, 29.8) "from the sea"; all end at Ohio (-83.0, 39.4) [C-135]. S011: the arrows redraw as **single long unbroken arcs with no intermediate points**, label "no trail of obsidian between source and Ohio · journeys or gift exchange (Lepper)" [C-136]. S014 arrows fade one by one; S016 the last fades and the Ohio Valley holds empty.
- **Approximate:** origins are source regions, not exact quarries; note "source regions". **Source:** Natural Earth (PD); NPS HOCU exotic-materials pages; ledger C-135, C-136.

### M-16 — Bow and maize (C11-S002–S016; C13)
- **Box & keys:** BOX-L48. S002 Mesa Verde (-108.45, 37.2, 2.3); S004 broad arrow north to south (-108, 44, 0.68); S006 pan east (-90, 40, 0.68); S008 Chaco (-107.96, 36.06, 2.3); S010 Salt and Gila (-112.0, 33.4, 2.3); S012 (M-17); S015–S016 pull back (-100, 38, 0.36).
- **Layers:** pin Mesa Verde "around AD 550" [C-168]; broad dashed arrow "the bow: north to south" [C-163]; branch east with "the East · second half of the first millennium AD · dates not settled" [C-165]; Chaco pin with a scatter of about 200 small dots **labeled "schematic"** (positions are not site positions) "about 200 village sites · one to 20 pithouses each" [C-166]; label "Hohokam communities (archaeologists' label)" along the Salt and Gila (hand-draw the two rivers if the engine's river file omits them) [C-161].
- **Source:** Natural Earth (PD); ledger C-161–C-170; NPS Chaco and Mesa Verde.

### M-17 — Edgar Hoener (C11-S012)
- **Box & keys:** BOX-L48, zoom from the Mississippi valley (-92, 39, 1.4) to the American Bottom (-90.2, 38.4, 3.4).
- **Layers:** **the twelve claims sit in a small inset row, not on the map** (their locations are not in the ledger); eleven fade, one stays solid and drops onto the map at the Edgar Hoener pin "AD 647–684" [C-170]. Text "2017 · 12 claims · 1 held up". **Source:** Natural Earth (PD).

### M-18 — Hawaii (C11-S013, S014)
- **Box & keys:** BOX-PAC (constant 14.9). Long pull-out from the islands (-157, 20.5, 1.24) to the North Pacific (-145, 15, 0.21).
- **Layers:** the Hawaiian Islands, no settlement mark, label "Hawaii · uninhabited, by current dating" [C-173]. A faint dashed arrow from the **south** with label "Polynesian voyagers: later" and "settled later". **The storyboard says "from the southwest": the ledger names no origin, so draw the arrow from the south edge without naming any island group.** **Source:** Natural Earth (PD).

### M-19 — Repatriation and heritage pins (C12-S023–S026)
- **Box & keys:** BOX-L48. S023 (-115, 40, 0.57) over Washington, Montana and California; S024 Poverty Point (-91.4, 32.64, 2.3); S025 southern Ohio (-83.0, 39.6, 3.9).
- **Pins:** Anzick "2014" [C-066], Kennewick "2017" [C-093], Santa Rosa Island "2022" [C-056, C-190] (no photos, no remains); Poverty Point "2014 · UNESCO" [C-117]; eight Hopewell Ceremonial Earthworks sites with the Newark Octagon plate inset "September 19, 2023" [C-131]. **Take the eight site names and positions from the UNESCO or NPS page cited in C-131 and check them there**; I list from memory only: Newark (Great Circle and Octagon), Mound City, Hopeton, Hopewell Mound Group, High Bank, Seip, Fort Ancient (UNVERIFIED).
- **Source:** Natural Earth (PD); ledger C-131.

### M-20 — c. AD 800 (C13-S002–S005)
- **Box & keys:** BOX-L48. S002 (-100, 38, 0.30) with the bow arrow ghost; S004 Mississippi valley (-91, 39, 0.97) with a single small drawn cob mark (D-24 style) [C-170]; S005 slow push to the bottomland near the future Cahokia (-90.1, 38.65, 2.3), hold 14 s. A faint question ring, **no town, no mound, no place name** [C-177].
- **Source:** Natural Earth (PD).

### Approximate areas at a glance
| Overlay | Maps | Label on screen |
|---|---|---|
| Ice-sheet margins | M-02, M-03, M-05 | "ice margins approximate" |
| Lowered shoreline, exposed plain, drowned shelf | M-02, M-03, M-05, M-08 | "coastline: −400 ft (approximate)", "the old shoreline lies under the sea" |
| Founding-population glows | M-03 | "debated", "in or near Beringia" |
| Corridor and coastal routes | M-05, C03-S014 | "hypothesized" |
| Merrill vs Hill/Bellwood maize arrows | M-11 | "schematic", author names |
| Hopewell material arrows | M-15 | "source regions" |
| Bow arrow, Chaco scatter | M-16 | "dates not settled", "schematic" |
| Adena, Hopewell, Hohokam labels | M-13, M-16 | "archaeologists' label" |
| Colville marker | M-09 | a point only, never a boundary |

**Map counts:** 21 numbered maps (M-00 to M-20) plus 5 sub-maps and insets (M-04i, M-05s, M-06a, M-11p, M-14b), 26 entries in all. M-12 (Poverty Point plan) and M-14/M-14b (Newark plate with overlay) are built as an ink plan and a plate overlay rather than as `ParchmentMap` shots.

---

## Ink-and-wash drawings (places and objects only; never people, never human remains)

Every drawing carries the on-screen small caption "Ink-and-wash drawing, not evidence" (`CAP-small`). Style in all drawings: `sketch` (inked contour lines, slightly uneven), `wash` (flat watercolour areas in the engine's palette: sepia, sea blue, aged paper, muted red), `hatch` (parallel shading lines for depth). Animate by drawing the sketch in over about 1.5 s, then the wash, then the hatch. No figures of people, no hands, no faces. Animals appear only as outlines of skeletons or as tracks (D-06, D-13). Each drawing is built once and reused where listed.

| Scene ID(s) | Place or object | Period details (claim IDs) | Composition | Drawn in |
|---|---|---|---|---|
| **D-01** C00-S007; C02-S010 | Spiral ditchgrass (*Ruppia*): one fruiting stem | A water plant whose seeds were radiocarbon-dated [C-023]. Draw thread-like leaves and a long stalk that coils like a spring, with a small cluster of tiny seeds at the tip; check the form against a public-domain botanical plate before inking | Close, centred seed cluster filling the frame (C00); in C02-S010 it sits on the left half beside D-02 | sketch + pale green-grey wash; light hatch on the seeds |
| **D-02** C00-S003 (fallback); C02-S005, S009–S011, S015–S018, S020 | Cross-section of the White Sands lakebed | Layer upon layer of lakebed mud preserved the prints [C-024]: 61 prints in eight layers (show two layers with hollows and label "two of eight layers"); date what lies above and below [C-023]; seed pins (radiocarbon) above and below [C-023]; the "old carbon" arc over a grey seed [C-025]; offsets as brackets [C-026]; pollen pin [C-027]; quartz-grain mark "minimum about 21,500 years" [C-027]; mud pin from two laboratories [C-028]; three pins converge on one bracket [C-028] | Side-on slice, mud strata like stacked pages, a dent in two layers; built once, staged in six steps (layers, hollow highlight, seed pins, objection, pollen and quartz, mud) | sketch of strata; wash in grey-brown bands; hatch under each hollow |
| **D-26** C02-S004 | Three small studies: a ditchgrass seed, a conifer pollen grain (two air sacs) with a small cone, a core of mud | "Seeds, pollen and the mud itself" [C-023][C-027][C-028] | Three small framed studies side by side, lifting in sequence | sketch + faint wash |
| **D-03** C01-S007 | An exposed sea-floor plain under cold light | The sea fell about 400 feet and the shallow floor between Asia and America became dry ground [C-005][C-007] | Flat plain, very low horizon, long shallow ridges, pale sky; **no animals, no people, no tracks** | wash (blue-grey to pale gold), little hatch; marked "imagined" |
| **D-04** C01-S015 | Steppe-tundra landscape, Beringia interior | Largely free of glaciers, steppe-tundra grassland [C-012] | Low grass tussocks and a few dwarf shrubs foreground, distant low hills, cold sky; **no animals** | sketch grass strokes, pale wash, hatch on hill shadows |
| **D-05** C05-S004 | A Clovis fluted point, front view and side view | A stone point with a long channel flake, the "flute", struck from its base [C-057]; type site Blackwater Draw [C-058] | Two views on parchment, labeled "flute"; the flute channel shaded; push along the flute from base to tip | sketch of flake scars; hatch in the flute |
| **D-06** C05-S014, S019 | Mammoth skeleton in outline with several Clovis points among the ribs | Naco, Arizona, Emil Haury, 1952: several Clovis points among the bones [C-068] | Side view of the animal's skeleton as a sparse line drawing, six small point shapes among the ribs; also used as a small inset in S019 [C-031] | sketch only, light wash on the ground line |
| **D-07** C00-S019; C07-S015, S016; C08-S011; C13-S008 | Botanical plate: sunflower, squash, marsh elder, chenopod (goosefoot) | Eastern North America as an independent center of domestication; these four crops [C-110]; eastern crop complex by about 1850 BC [C-112] | A single plate with four plants and plain-text names; quick pushes to each (C07-S016); sunflower head first (C00-S019) | sketch + wash in the style of a 19th-century plate; hatch on stems |
| **D-08** C06-S014, S026 | A Folsom point beside a Clovis point | A thinner, finer point made by bison hunters [C-079] | Two points side by side, labeled "Clovis" and "Folsom"; Folsom's flute drawn longer (drawing convention, not a claim on screen) | sketch + hatch in the flutes |
| **D-09** C07-S013, S014 | A fragment of woven fabric and a wooden stake | People were wrapped in woven fabric and held down with wooden stakes [C-102]; peat preserved even brain tissue [C-103] | Weave drawn large as a diagram of crossing strands; a pointed stake beside it; later a peat-layer wash fades in beneath. **No body shape, no outline of a person, no burial pit.** Do not state "twined" on screen (the ledger says "woven") | sketch of the weave; peat wash |
| **D-10** C03-S007 | Gault stratigraphic section | Small points unlike Clovis lie below the Clovis layers, dated by luminescence [C-040] | A square section, Clovis layer on top with one fluted point, lower layer with several small points; labels "Clovis layer" and "below" | sketch + layered wash |
| **D-11** C03-S012 | A stemmed point beside a fluted point | Cooper's Ferry's earliest points are stemmed, not fluted [C-034] | Two points labeled "stemmed" and "fluted" | sketch + hatch |
| **D-12** C03-S019 | A scatter of small flakes and a few tools on layered ground | 15,528 artifacts below a Clovis layer, mostly small flakes, a few dozen tools [C-036] | A pan across about 40 flakes and 4 tools on a ground line with a Clovis layer faintly above; the number appears as text, not as a count of drawn pieces | sketch + wash |
| **D-13** C03-S022, S024 | The Page-Ladson sinkhole pond, now underwater, with a mastodon skeleton in outline | People butchered or scavenged a mastodon beside a pond in a sinkhole of the Aucilla River [C-038]; the site now lies some 30 feet underwater [C-039] | Section view: pond edge, a mastodon skeleton in outline on the bank; then water floods the frame with a depth marker "about 30 ft". **No people, no cut marks drawn** | sketch + blue wash |
| **D-14** C03-S028 | Monte Verde creek-bank profile with an ash band | Surovell et al. say a volcanic ash layer about 11,000 years old lies beneath the site; Dillehay rejects that [C-049][C-050] | Creek bank in section: site layer above, a **dashed** ash band below with the on-screen text "ash · about 11,000 years old"; the dashing signals the disputed claim | sketch + grey wash |
| **D-15** C03-S032 | Paisley Caves: shallow cave mouths in a rimrock ridge above a dry basin | Paisley Caves, Oregon [C-041] | High-desert hills, sagebrush strokes, two shallow cave mouths; **no samples, no excavation** | sketch + sepia wash, hatch in the caves |
| **D-16** C07-S005; C11-S005 | An atlatl with a dart, side view | A rod or board with a hook at the back that acts as a lever to hurl a dart faster than by hand [C-099][C-164] | Long shaft, hook, dart resting against the hook, a thin arc showing the lever's swing; **no hand** | sketch + hatch |
| **D-17** C07-S018 | A fiber-tempered potsherd (fallback for A-065) | Stallings fiber-tempered pottery, about 5,000 years ago [C-108] | One curved sherd with small plant-fibre voids visible in the break | sketch + hatch + sepia wash |
| **D-18** C08-S004, S008 | Watson Brake: a ring of mounds seen from above | 11 earthen mounds joined by ridges [C-104]; built by people who did not farm [C-107] | A ring plan on parchment, 11 mounds connected by low ridges. **Follow Saunders et al.'s published survey plan if a PD version or the paper's geometry is found; otherwise draw a schematic ring and label it "schematic, not to scale"** | sketch + wash; hatch on the mounds |
| **D-19** C08-S018 | A mound in cutaway, stacked earth layers | Layers of earth with no sign of rain or erosion between them [C-121] | Section with ten or so even layers, a clean line between each; one faint, crossed-out "rain gully" mark off to the side to explain the point | sketch + layered wash |
| **D-20** C08-S023 | An irrigation canal through a desert field plot | Las Capas canals about 1200–1100 BC, among the earliest in North America [C-160] | Shallow ditch running into small field plots, desert stipple, a distant ridge; **no people** | sketch + wash |
| **D-21** C09-S008 | Grave Creek Mound in profile with a scale line | About 62 feet high today, 69 feet in 1838 [C-127] | A conical mound; solid outline for today's height, dashed cap for 1838; scale labeled "62 ft today · 69 ft in 1838" | sketch + hatch |
| **D-22** C11-S005 | A bow with an arrow | Bow replaced atlatl in the Southwest, Late Basketmaker, about AD 500–750 [C-164] | Placed beside D-16; **no hand**, string drawn slack | sketch + hatch |
| **D-23** C11-S007; C13-S003 | A pithouse in cutaway | Dug partly into the ground and roofed with timber, brush and earth [C-167]; Basketmaker villages were clusters of pithouses [C-166] | Cutaway: shallow pit, timber frame, brush-and-earth roof; a cluster of three roof mounds in the background; **no people, no remains** | sketch + wash + hatch on the earth |
| **D-24** C11-S011; C13-S004 | A maize plant with a small cob | Maize was present in the Mississippi valley only as a minor crop [C-170]; maize in the Southwest [C-166] | One plant, small cob, plain label "maize" | sketch + wash |
| **D-25** C12-S006, S009 | A mound cut by a trench, layers marked | Jefferson's perpendicular cut through the barrow; layers; built up over time [C-149][C-151][C-152] | Mound in section with a clean vertical trench; layers drawn as stripes; labels "layers · built up over time". **No bones, no skull shapes, no burial figures, no human forms** | sketch + wash |

### Contingent drawings (build only if the matching photograph does not clear)
| ID | Replaces | Subject | Notes |
|---|---|---|---|
| **D-27** | A-001 / A-002 in the cold open | A single footprint hollow in mud, seen from above in ink-and-wash, with a ghost of the layer beneath | A trace, not a person; caption "traces left in mud, ink-and-wash drawing, not evidence". If A-001 is not cleared, the cold open uses A-003 plus D-27 and D-02 |
| **D-28** | A-058 | Plan view of one large animal track with a few smaller human prints set in it | Traces only; no animal drawn, no person drawn [C-032] |
| **D-29** | A-056 | An out-and-back line of prints with larger animal tracks crossing it | Traces only [C-030][C-031]; caption states "interpreted by the researchers" |
| **D-30a–i** | A-050, A-051, A-052, A-055, A-057, A-059, A-062, A-063, A-064 | Place drawings: a river bank (Salmon River), a rockshelter (Meadowcroft), a river in woodland (Aucilla), a dry draw on a high plain (Blackwater Draw), a valley with mountains (Shields River), a creek valley (Folsom), a wide braided river (Tanana), a broad river bank (Columbia), a wetland pond (Florida) | Places only, no animals, no people, no markers or memorials (Kennewick and Anzick: **no marker, no site detail**); captioned "Ink-and-wash drawing of a place, not evidence" |

**Drawing counts:** 26 specified (D-01–D-26), 3 contingent object/trace drawings (D-27–D-29), 9 contingent place fallbacks (D-30a–i).

---

## On-screen text
Types: NC = name card, YT = year title or discovery tag, ST = statement, QU = quote card, NO = note, CAP = caption note, TC = title or chapter card. Claim IDs from `script-v2.md` and the ledger. "convention" = a production or navigation device that makes no historical claim.

### Prologue
| Scene | Type | Text | Claim ID |
|---|---|---|---|
| C00-S003 | ST (small tag) | 61 prints · 8 layers · up to 16 people | C-024 |
| C00-S006 | YT + NO | bracket "about 23,000–21,000 years ago, as dated by the team that found them"; note *debated* | C-022, C-004 |
| C00-S015 | TC | The Complete History of the United States / Episode 1 · The First Peoples (no series total shown) | P-03 (P-01 not frozen) |
| C00-S016, S022 | ST | The first peoples → 2011 · Episode 1: first arrivals → c. AD 800 | P-02, P-04 |
| C00-S023 | ST | WHAT HAPPENED · WHY · WHY IT MATTERS | P-03 |
| C00-S026 | NO (labels) | Alaska · Florida · Puerto Rico | C-015, C-038, C-143 |
| C00-S029 | ST | NO WRITING ≠ NO HISTORY | C-187 |
| C00-S032 | ST | radiocarbon · luminescence · DNA | C-023, C-027, C-064 |
| C00-S033 | NO | Pleistocene: ends about 11,700 years ago | C-001 |
| C00-S034 | ST | Paleoindian · Archaic · Woodland · Clovis · Adena · Hopewell — archaeologists' labels | C-098 |
| C00-S035 | ST | Clovis — a town · Adena — an estate · Hopewell — a farmer's surname | C-058, C-126, C-142 |
| C00-S036 | ST | Not names these people used for themselves | C-098 |
| C00-S038 | ST | *Traditions of the nations that hold them* | C-188 |
| C00-S040, S041 | NO | Dates in this film: "years ago" for the deep past · BC / AD from about 5,000 years ago | convention (script production note) |
| C00-S042 | ST | 1964 · *Science* · Haynes | C-054, C-179 |
| C00-S044 | NO | The old textbook picture | C-180 |
| C00-S047, S048 | ST | engraved chapter-tick names: Ice Age · settling in · monuments · mound builders · c. AD 800 | convention |

### Chapters 1 to 4
| Scene | Type | Text | Claim ID |
|---|---|---|---|
| C01-S002 | NO | year key "26,000 years ago"; "coastline: −400 ft (approximate)" | C-004, C-005, C-007 |
| C01-S003 | NO | Bering Strait (today) | C-007 |
| C01-S004 | NO | ice sheets, margins approximate | C-003 |
| C01-S005 | YT | Last Glacial Maximum · about 26,000 – 20,000 years ago | C-003, C-004 |
| C01-S006 | NO | sea level about −400 ft | C-005 |
| C01-S008 | NO | Beringia | C-006 |
| C01-S009 | NO | width debated | C-008 |
| C01-S010 | YT | 2022 study · land bridge last rose about 35,700 years ago | C-009 |
| C01-S011 | NO | open water: from at least 46,000 years ago | C-009 |
| C01-S012, S014 | NO / ST | The old textbook picture · A land, not a causeway | C-180 |
| C01-S015 | NO | Steppe-tundra | C-012 |
| C01-S017, S018 | NO | Cordilleran · Laurentide · ice margins approximate · inland route closed | C-011 |
| C01-S019 | CAP | *[title], [artist], [year] — a later reconstruction, not a record* | C-013 |
| C01-S021–S023 | NO | where the founding population lived: debated · founding population · isolated for thousands of years · Beringia (Moreno-Mayar et al., 2018) · northeast Asia (others) · in or near Beringia | C-019 |
| C01-S024, S025 | NO | split · about 20,000 years ago · Ancient Beringians · all other Native Americans (ancestors) | C-016, C-017, C-018 |
| C01-S026 | NO | Upward Sun River, Alaska — Chapter 6 | C-015 |
| C01-S027 | ST | begins on a land now partly under the sea | C-006 |
| C02-S002 | NO | White Sands · New Mexico · if the dates are right | C-022 |
| C02-S004 | ST | seeds · pollen · mud | C-023, C-027, C-028 |
| C02-S006 | YT | 2021 · Bennett, Bustos and colleagues · 61 footprints · 8 layers | C-024 |
| C02-S008 | YT | about 23,000 – 21,000 years ago | C-022 |
| C02-S009–S011 | NO | You date what lies above and below it · radiocarbon · spiral ditchgrass seeds · older below · younger above | C-023 |
| C02-S012 | NO | the objection: old carbon in hard water | C-025 |
| C02-S013 | ST | Madsen et al., *Science*, 2022 · Oviatt et al., *Quaternary Research* | C-025 |
| C02-S014 | YT | critics' offsets: about 15,000 – 13,000 · at least 7,500 years younger | C-026 |
| C02-S016 | YT | 2023 · US Geological Survey · pollen from conifers (land plants) | C-027 |
| C02-S017 | NO | luminescence · minimum about 21,500 years | C-027 |
| C02-S018 | YT | 2025 · Holliday and colleagues · the lake mud · two independent laboratories | C-028 |
| C02-S019 | YT | 2026 · about 23,500 – 21,700 years ago | C-028 |
| C02-S021 | ST | No stone tools · No campsites | C-029 |
| C02-S023 | NO | many specialists accept · some critics unconvinced | C-022, C-028 |
| C02-S024, S025 | NO | south of the ice · no route drawn · How did anyone get here? | C-022, C-011 |
| C03-S002 | NC/NO | Cooper's Ferry · Idaho · about 16,500 – 15,300 years ago | C-033 |
| C03-S004 | ST | The textbook story: Clovis-first | C-054, C-179 |
| C03-S006, S009 | NO | Gault · Texas · debated · awaiting confirmation | C-040 |
| C03-S008 | YT | about 20,000 – 16,000 years ago · one method: luminescence | C-040 |
| C03-S010, S011 | YT | 2019 · Davis and colleagues · 16,560 – 15,280 years ago | C-033 |
| C03-S012 | NO | stemmed · fluted | C-034 |
| C03-S013 | NO | excavators: a resemblance · Ben Potter and others: superficial | C-034 |
| C03-S014 | NO | a route? hypothesized · see Chapter 4 | C-035 |
| C03-S015 | YT | Meadowcroft Rockshelter · 1973 | C-046 |
| C03-S017 | ST | Critics: Tankersley and Munson, 1992 — coal contamination / Adovasio: rejects it | C-047 |
| C03-S018 | YT | Debra L. Friedkin site · Buttermilk Creek · 2011 · Michael Waters | C-036 |
| C03-S019, S020 | NO | 15,528 artifacts · as much as 15,500 years ago | C-036, C-037 |
| C03-S022–S024 | NO | Page-Ladson · Aucilla River · about 14,550 years ago · 71 radiocarbon dates · now about 30 feet underwater | C-038, C-039 |
| C03-S025 | NO | Monte Verde · Chile · date disputed | C-045 |
| C03-S026 | YT | January 1997 · visit by specialists · Dillehay: about 14,500 years ago | C-045, C-048 |
| C03-S027 | YT | March 2026 · Surovell et al., *Science* · about 8,000 – 4,000 years ago | C-049 |
| C03-S028 | NO | ash · about 11,000 years old | C-049 |
| C03-S029 | QU | *"There is no 11,000-year-old ash layer underneath the Monte Verde II site."* — Tom Dillehay, quoted by Live Science, 2026 | Q-07, C-050 |
| C03-S030 | QU | *"egregiously poor geological work"* — Michael Waters, same report | Q-07, C-050 |
| C03-S031 | NO | As of December 2026 · an open question | C-051 |
| C03-S032, S033 | YT / ST | Paisley Caves · 2008 · about 14,300 years ago; critics warned of contamination; 2020: fat biomarkers confirm 3 of 6 as human | C-041, C-042, C-043 |
| C03-S034, S035 | ST | People in Florida, Texas, Oregon and Idaho by a little over 14,000 years ago · the firm floor | C-033, C-036, C-038, C-041, C-179 |
| C03-S036 | NO | Which way did they come? | C-053 |
| C04-S002–S004 | NO | about 15,000 years ago · ice margins approximate · the ice-free corridor · about 1,500 km · hypothesized route · The old textbook picture | C-052, C-054 |
| C04-S005 | ST | Haynes and others: corridor → Clovis | C-054 |
| C04-S006 | YT | 2016 · Willerslev and colleagues · ancient DNA in sediments | C-053 |
| C04-S007 | NO | open about 15,000 · habitable about 12,600 · bison genetics about 13,000 | C-052, C-053 |
| C04-S009 | QU | *"Most likely, you would say that the evidence points to their having travelled down the Pacific Coast."* — Eske Willerslev, University of Cambridge news release, 2016 | Q-06, C-053 |
| C04-S011 | YT | 2007 · Erlandson and colleagues · the "kelp highway" · hypothesized | C-055 |
| C04-S012 | NO | not proven · the old shoreline lies under the sea · both routes may have been used | C-055 |
| C04-S014 | YT | 1959 · Phil Orr · about 13,000 years ago | C-056 |
| C04-S015 | NO | capable of crossing the Santa Barbara Channel · watercraft needed | C-056 |
| C04-S016 | ST | 2022 · returned to the Santa Ynez Band of Chumash Mission Indians | C-056, C-190 |
| C04-S017, S018 | NO | earliest camps probably drowned · risen about 400 feet | C-005, C-055 |
| C04-S019 | NO | failed on timing | C-053, C-179 |

### Chapters 5 to 8
| Scene | Type | Text | Claim ID |
|---|---|---|---|
| C05-S002, S005 | NO | Blackwater Draw · about 13,000 years ago · type site | C-058, C-059 |
| C05-S004 | NO | flute | C-057 |
| C05-S006 | ST | a town · a kind of point · the people who made it | C-058, C-098 |
| C05-S007 | YT | 1929 · Ridgely Whiteman writes to the Smithsonian | C-085 |
| C05-S008 | YT | 1932–1937 · Edgar B. Howard | C-086 |
| C05-S009 | NO | Folsom, New Mexico · 1927 · next chapter | C-082, C-085 |
| C05-S010 | YT | 2020 · Waters and colleagues · 32 radiocarbon dates · 10 sites | C-059 |
| C05-S011, S012 | NO | about 13,050 – 12,750 years ago · at most about three centuries — one leading study · older studies: longer ranges | C-059, C-060 |
| C05-S014–S016 | YT | Naco · Emil Haury · 1952 · Lehner · 1955–56 · Arizona State Museum · mammoth remains · 13 points · butchering tools · 2 hearths · Murray Springs · mammoth and bison | C-068, C-069, C-070 |
| C05-S017 | NO | A later trackway — more than 11,000 years ago | C-030 |
| C05-S019 | NO | mammoth and giant ground sloth tracks cross the trail | C-031 |
| C05-S020, S021 | YT | 1968 · Anzick site · about 12,600 years ago | C-062, C-063 |
| C05-S022 | YT | 2014 · genome published (Rasmussen et al., *Nature*) | C-064 |
| C05-S023 | NC | Sarah Anzick · molecular biologist · supported reburial | C-065 |
| C05-S024 | YT | June 28, 2014 · reburied in the Shields River Valley · six tribes · Crow Nation in the lead | C-066 |
| C05-S026 | NO | ancestors of many Native nations today | C-064 |
| C06-S002, S003 | YT | Younger Dryas · about 12,900 – 11,700 years ago · ended in warming over a few decades | C-077, C-078 |
| C06-S004 | NO | about three dozen kinds of large animals lost | C-071, C-061 |
| C06-S005 | ST | Why? Still debated | C-075 |
| C06-S006 | YT | 1960s · 1973 · Paul S. Martin | C-072 |
| C06-S008 | NO | What the researchers think | C-032 |
| C06-S009–S011 | ST | 2003 · Grayson and Meltzer · review of claimed kill sites · 14 of 76 · critics: 14 kill sites in so short a time is itself remarkable | C-073 |
| C06-S012 | YT | 2020 · Meltzer · climate | C-074 |
| C06-S013 | ST | many favor a combination · not yet settled | C-075 |
| C06-S015 | NO | Folsom · by one recent model · about 12,800 years ago | C-080 |
| C06-S016 | YT | August 1908 · Folsom, New Mexico | C-081 |
| C06-S017 | NC | George McJunkin · ranch foreman | C-081 |
| C06-S018 | YT | 1926 · Denver museum · Jesse Figgins | C-082 |
| C06-S019 | YT | August 29, 1927 · Carl Schwachheim | C-082 |
| C06-S020, S021 | NO / ST | left in place · scientists came to see it · The find persuaded most scientists | C-083, C-084 |
| C06-S022 | NO | drowned between about 13,000 and 11,000 years ago (debated) | C-010 |
| C06-S023 | YT | The Holocene begins · about 11,700 years ago | C-002 |
| C06-S024, S025 | NO | Upward Sun River · about 11,500 years ago · Ancient Beringians · still in Alaska | C-015, C-016, C-017 |
| C07-S002 | NO | Kennewick · Washington · about 8,500 years ago | C-089 |
| C07-S004 | NO | Paleoindian · Archaic (archaeologists' labels) | C-096, C-097 |
| C07-S005 | NO | atlatl: a lever that hurls a dart | C-099, C-164 |
| C07-S006 | NC | Kennewick Man · the Ancient One (the name used by the tribes of the Columbia Plateau) | C-095 |
| C07-S007 | YT | July 28, 1996 · found · 2004 · court ruling: study allowed | C-088, C-090 |
| C07-S008 | ST | An early claim: "Caucasoid." Refuted by his genome, 2015 | C-094, C-091 |
| C07-S009 | NO | Confederated Tribes of the Colville Reservation: closely related | C-092 |
| C07-S010 | YT | February 18, 2017 · about 200 members of five Columbia Basin tribes · reburied | C-093 |
| C07-S011–S014 | NO | Windover · Titusville, Florida · 1982 · more than 7,000 years ago · at least 168 people · peat preserved even brain tissue | C-100, C-101, C-102, C-103 |
| C07-S015, S016 | NO | Bruce Smith · marsh elder · chenopod · squash · sunflower | C-110 |
| C07-S017 | NO | Phillips Spring · about 5,000 years ago · local or brought in? debated | C-111 |
| C07-S018, S019 | NO | Stallings · about 5,000 years ago · Stallings Island · about eight miles upstream from Augusta · freshwater mussels | C-108, C-109 |
| C07-S020, S021 | NO | Arctic Small Tool tradition · some 4,000 – 5,000 years ago | C-123 |
| C07-S023, S024 | ST | burying their dead in chosen places · raising their own crops · making their own pots · A set of regional homelands · one of the few independent centers of plant domestication | C-101, C-110, C-108 |
| C08-S002, S003 | YT | Watson Brake · Louisiana · about 5,400 years ago = c. 3400 BC | C-104 |
| C08-S004–S006 | NO | 11 mounds · coring · 25 radiocarbon dates · 6 luminescence dates · Saunders and colleagues | C-104, C-105, C-106 |
| C08-S007, S008 | ST | The old assumption: monuments need farming and kings · built by people who did not farm | C-186, C-107 |
| C08-S009, S010 | NO | maize, by about 2100 BC · Merrill et al.: passed group to group · Hill, Bellwood: migrating farmers | C-114, C-113 |
| C08-S011 | YT | by about 1850 BC · eastern crop complex | C-112 |
| C08-S012–S014 | NO | Puerto Rico · an age before pottery · 2023 · more than a thousand years earlier · debated · Ortiz site · Cabo Rojo · published dates differ | C-143, C-144 |
| C08-S015, S016 | NO | Poverty Point · c. 1700 – 1100 BC · six ridges · outer ridge about 0.7 mile across | C-115, C-116 |
| C08-S017 | NO | c. 1300 BC · about 70 feet | C-119, C-122 |
| C08-S018, S019 | YT | 2013 · Ortmann and Kidder · less than 90 days · perhaps 30 | C-121 |
| C08-S020 | NO | by one estimate · thousands of people | C-120 |
| C08-S021 | ST | Ortmann and Kidder: communal, ritual building, no ranked elite / Earlier scholars: longer, staged building, possibly a hierarchy | C-118 |
| C08-S022, S023 | NO | Las Capas · near Tucson · c. 1200 – 1100 BC · among the earliest known canals | C-160 |
| C08-S025 | ST | monuments · crops · irrigation | C-104, C-114, C-160, C-107, C-186 |
| C08-S026 | YT | c. 1100 BC … 1780s (teaser, no art) | C-115, C-156 |

### Chapters 9 to 11, Legacy, Close, End card
| Scene | Type | Text | Claim ID |
|---|---|---|---|
| C09-S002 | NO | Grave Creek Mound · Moundsville, West Virginia · around 250 BC | C-127 |
| C09-S004 | YT | Woodland · from about 1000 BC · pottery · burial mounds · cultivation | C-124 |
| C09-S005, S006 | NO | Adena · centuries before and around the turn of the era · Adena · Thomas Worthington's estate · Chillicothe, Ohio | C-125, C-126 |
| C09-S007, S008 | NO | built between about 250 and 150 BC · 62 ft today · 69 ft in 1838 · tens of thousands of tons of earth | C-127 |
| C09-S009 | YT | 1838 · a man dug into it | C-155 |
| C09-S010–S012 | ST | Serpent Mound · Adams County, Ohio · Who built it, and when? Still disputed | C-128, C-129, C-130 |
| C09-S013 | YT | Herrmann et al. · c. 300 BC · Adena · sediment dating | C-129 |
| C09-S014 | YT | after AD 1000 · Fletcher et al. and Lepper · charcoal dates · Fort Ancient | C-130 |
| C09-S015 | ST | Serpent Mound: c. 300 BC (Adena) or after AD 1000 (Fort Ancient)? Archaeologists still disagree. | C-129, C-130 |
| C09-S017 | NO | a ceremonial heartland | C-124, C-125 |
| C10-S002 | CAP | E. G. Squier and E. H. Davis, *Ancient Monuments of the Mississippi Valley*, 1848 · Newark, Ohio | C-132 |
| C10-S003 | YT | Hopewell · c. AD 1 – 400 | C-132 |
| C10-S004 | NO | circles · squares · an octagon | C-133 |
| C10-S005, S006 | YT | an 18.6-year cycle · northernmost moonrise · 1982 · Hively and Horn, Earlham College · within half a degree | C-134 |
| C10-S007 | NO | materials, not "trade routes" | C-135 |
| C10-S010 | NO | Older accounts: a trade network | C-136 |
| C10-S011 | NO | no trail of obsidian between source and Ohio · journeys or gift exchange (Lepper) | C-136 |
| C10-S012 | CAP | Mound City, Ohio · 1846 · Squier and Davis, 1848 | C-140, C-147 |
| C10-S014, S015 | NO / ST | by about AD 400 · earthwork centers used less · climate · conflict · slow social change · debated | C-141 |
| C11-S002 | NO | Mesa Verde · around AD 550 | C-168 |
| C11-S004–S006 | NO | the bow: north to south · Late Basketmaker · about AD 500 – 750 · the East · second half of the first millennium AD · dates not settled | C-163, C-164, C-165 |
| C11-S008 | NO | about 200 village sites · one to 20 pithouses each · schematic | C-166 |
| C11-S009 | YT | around AD 750 | C-168 |
| C11-S010 | NO | the Salt and Gila rivers · Hohokam · first millennium AD (archaeologists' label) | C-161 |
| C11-S011 | NO | maize: a minor crop | C-170 |
| C11-S012 | YT | 2017 · 12 claims · 1 held up · Edgar Hoener · AD 647–684 | C-170 |
| C11-S013, S014 | NO | Hawaii · uninhabited, by current dating · settled later | C-173 |
| C11-S016 | ST | tools · crops · villages | C-164, C-166, C-170 |
| C12-S002 | YT | AD 800 → the 1780s · the discovery clock | convention; ticks C-150, C-158, C-155, C-154, C-142, C-157, C-159, C-066, C-093, C-056, C-131 |
| C12-S003 | NC | **Thomas Jefferson** (role line: see flag 7) | C-149, C-150 |
| C12-S005 | QU | *"I proceeded then to make a perpendicular cut through the body of the barrow, that I might examine its internal structure."* — Thomas Jefferson, *Notes on the State of Virginia*, Query XI | Q-01, C-149 |
| C12-S006, S009 | NO | layers · built up over time · one of the earliest recorded excavations to study layers | C-152, C-151 |
| C12-S007 | QU | *"no holes were discovered in any of them, as if made with bullets, arrows, or other weapons."* — Jefferson, Query XI | Q-03, C-152 |
| C12-S008 | ST | Jeffrey Hantman: the Native visitors Jefferson described were Monacan | C-153 |
| C12-S010 | NO | The legend · a 19th-century imagining | C-156 |
| C12-S011 | ST | a myth · refuted | C-181 |
| C12-S012 | NC | **Andrew Jackson** · President | C-158 |
| C12-S013 | QU | see "Jackson quotation" below | Q-05, C-158 |
| C12-S014 | ST | removal belongs to a later episode of this series | C-158 |
| C12-S015, S016 | NO | 1838 · The Grave Creek Stone · said to carry an Old World script · most experts: a hoax · note "The legend" / "What the evidence shows" | C-155, C-182 |
| C12-S017, S018 | CAP | 1848 · Squier and Davis · title page | C-154, C-147 |
| C12-S019 | YT | 1891–92 · 1893 World's Columbian Exposition · named for the farm's owner | C-142 |
| C12-S020 | YT | 1894 · Cyrus Thomas · Bureau of Ethnology | C-157 |
| C12-S021 | ST | All later archaeology has agreed | C-181 |
| C12-S022 | YT | November 16, 1990 · NAGPRA | C-159 |
| C12-S023 | YT | 2014 · 2017 · 2022 · reburied or returned with Native nations taking part | C-066, C-093, C-056, C-190 |
| C12-S024 | YT | 2014 · UNESCO · Poverty Point | C-117 |
| C12-S025, S026 | YT / ST | September 19, 2023 · Hopewell Ceremonial Earthworks · eight sites · Ohio's first · the 25th in the United States | C-131 |
| C12-S028–S030 | ST | 1 · Never neutral · 2 · The record corrects itself · 3 · It begins with the people whose descendants still live here | C-158; C-179, C-022, C-051; C-064, C-091 |
| C13-S001 | YT | c. AD 800 | convention |
| C13-S002–S005 | NO | the bow and arrow · villages of pithouses · maize, from Mexico · maize: still a minor crop · the Mississippi bottomland | C-164, C-166, C-168, C-170, C-177 |
| C13-S007, S008 | ST | in or near Beringia · Idaho and Florida · at least 14,500 years ago, perhaps much earlier · plants · pottery · monuments | C-019, C-020, C-033, C-038, C-022, C-064, C-110, C-108, C-104 |
| C14-S001, S002 | TC | The Complete History of the United States · Next: Episode 2 · Cahokia · Chaco Canyon · the eve of 1492 | C-176, C-177 |
| C14-S003 | TC | Subscribe · Episode 2 next | convention (CTA) |

### Jackson quotation (C12-S013), verbatim, to be proofed against the American Presidency Project text
Card text (italic, plain parchment, no portrait on the card, hold 17 s):

*"In the monuments and fortresses of an unknown people, spread over the extensive regions of the West, we behold the memorials of a once powerful race, which was exterminated or has disappeared to make room for the existing savage tribes."*

Source line: *Andrew Jackson, Second Annual Message to Congress, December 6, 1830.* Do not call it a speech (it was a written message; C-158 and Q-05 note).

---

## Period-accuracy flags

1. **Ice Age animal paintings (A-010/A-011/A-012).** Any painting is a 20th-century reconstruction (or a 19th-century one) painted long after the animals. Captions say "a later reconstruction, not a record" and give artist and year. Animal anatomy and colour in older reconstructions are out of date; Harder's animals are mostly Eurasian or South American, Knight's include La Brea animals; do not caption a painting as showing a particular North American site or species unless the file page does. The script's list (mammoths, mastodons, ground sloths, camels, horses, dire wolves, American lions [C-013]) is not matched by any single painting; use two or three crops and keep the narration line as general.
2. **Footprint photographs (A-001, A-002, A-056, A-058).** They are traces of events, not pictures of them. Captions say "traces left in mud" and carry the dating status "debated" for the 23,000–21,000-year prints [C-022]. The out-and-back trackway caption says the researchers read it as a person carrying a child [C-030]; the photograph does not show that. The A-058 caption keeps "What the researchers think" [C-032].
3. **Hopewell objects (A-040, A-084).** Confirm which institution holds the object and whether it was found at the site the caption names. Captions use "Hopewell culture, c. AD 1–400", which is an archaeologists' label [C-132].
4. **Squier and Davis plates (A-041–A-044, M-14).** The 1848 plates show earthworks as they were surveyed in the 1840s, and several have since been damaged or destroyed [C-146 on the Octagon's lease]. The moonrise line on the Newark plate is added by us (after Hively and Horn, 1982, [C-134]) and is labeled as an overlay, never as part of the plate. A-043 shows animal-and-human-shaped pipes as engraved in 1848; do not caption them as showing the pipes' find context.
5. **Egan/Dickeson panorama (A-082).** A c. 1850 work painted while the lost-race idea was current [C-156]. Caption says "a 19th-century imagining". Choose a scene without excavation of remains and without any "lost race" scene (for example a scene showing Israelites, giants or Old World figures). I have not seen the 25 scenes: **UNVERIFIED which scene qualifies**, and I do not state what Dickeson himself believed.
6. **Portraits (A-080, A-083).** The Jefferson portrait is not a record of the dig: Mather Brown's 1786 portrait is closest in time to the dig and the *Notes* [C-150]; Charles Willson Peale (1791) and Rembrandt Peale (1800) are later. The Jackson portrait may predate or postdate 1830. Both captions say "as [artist] painted him in [year]". No portrait is shown on a quote card.
7. **Jefferson name-card role line.** The storyboard's "Virginia planter and politician, later the third president" is not in the ledger and the script does not say it (architecture asked the fact-checker to tag or simplify). **Recommendation: name card "Thomas Jefferson" with the line "Virginia, the early 1780s" [C-150], and no role line, unless the fact-checker adds a claim ID.**
8. **McJunkin photograph (A-060).** The person identification and the photo's date must come from the record. Caption does not date the photograph to 1908. If the NPS page is the only source and it cannot be saved with a licence, drop the portrait.
9. **Folsom 1927 photograph (A-061).** Show the point in place, between ribs; crop out any workers if the wide frame shows them. First publication date must be 1930 or earlier for PD-US; the holder (Denver Museum) may still claim rights. No bones other than bison.
10. **Natural-history conventions in drawings.** D-06 and D-13 show animal skeletons only; D-14 draws the disputed ash layer dashed; D-08's longer Folsom flute is a drawing convention.
11. **Sacred and sensitive places.** Serpent Mound, Newark and Poverty Point appear without sensationalism. Kennewick and Anzick locations are landscapes only: no markers, no burial sites, no ceremony images. No human remains appear anywhere in the film.
12. **Hawaii arrow origin (M-18).** The storyboard says "from the southwest"; no origin is in the ledger [C-173]. Draw from the south, no island named.
13. **Adena culture dots (C09-S005).** Replaced by a soft label (see M-13) to avoid implying a site list or territory.
14. **Storyboard "ten pins" (C05-S010).** Only seven Clovis sites are in the ledger; no invented pins (see M-06).
15. **Chapter 7 date range.** The script header gives "c. 9000 – c. 3000 BC", the card text gives "about 11,000 – 5,000 years ago". The cards use the script's card text; the retention-editor or documentary-writer should reconcile the two in the next revision.

### Jackson quote: context for quality-control (sensitivity review)
- The quotation contains the period word "savage" (Q-05). It is **shown verbatim and attributed, not softened or censored**, and the script sets it up beforehand: "defending the policy of removing Native nations from their homelands", and after it: "The lost-race story was used to justify removal" [C-158]. The narration does not say "savage"; the narrator reads Jackson's sentence as a quotation.
- **Context the picture supplies:** the card carries the full source (Second Annual Message to Congress, December 6, 1830); the previous scene is the Jackson portrait with a name card "Andrew Jackson · President"; the quote card itself has **no portrait and no music sting beyond the planned soft drop**. A small italic line under the source is proposed for QC to accept or reject: "Quoted verbatim; 'savage' is Jackson's word." This adds no claim.
- **Flags for QC:** (a) confirm the card text against the American Presidency Project (the ledger notes capitalization of "West" varies in transcriptions; the card keeps "West" as in the ledger); (b) confirm "message to Congress" wording, not "speech"; (c) confirm that the 17-second hold on a plain text card, with silence after the drop, reads as grave and not as emphasis on the word; (d) consider whether the hold is longer than the viewer needs (storyboard note 5 suggests shortening the Jefferson sequence, not the quote).

### Licence risks (summary)
1. **Cold-open photograph (A-001/A-002):** the film opens on a photograph that may be credited to a university (not PD). Fallback is D-27 plus A-003 and D-02.
2. **CC BY-SA images** (Clovis point, Serpent Mound, Poverty Point): credit on screen and in the description; the share-alike clause is a moderate risk for a video; prefer PD alternatives first.
3. **Ohio History Connection and museum photographs** (Hopewell objects, Newark and Poverty Point aerials): need clearance; do not use unless the file page shows a free licence.
4. **Denver Museum 1927 photograph:** PD only if first published by 1930; holder terms unknown.
5. **Ice Age paintings:** PD in the US only if first published by 1930; verify per file; Harder is PD worldwide.
6. **Stephen Alvarez Serpent Mound aerials:** do not use.
7. **Pedersen et al. 2016 figure (M-05), Saunders et al. survey (D-18), Poverty Point published plan (M-12), Hively and Horn figures (M-14):** redraw from geometry and facts; copy no figure.
8. **Egan panorama:** PD per the SLAM record (snippet only); confirm the museum image terms.

## Compliance check (no AI images, no people drawn, no living people, no named channel/artist styles, every item licensed): PASS with conditions
- No AI images, film stills, game art or modern book illustrations are specified. The only 19th-century engraving option (Riou/Figuier) is flagged as a third-choice period illustration and needs QC approval before use.
- No person is drawn or animated. Drawings are places and objects (animal skeletons and tracks only). **No human remains** appear anywhere (no Kennewick, Anzick, Windover, Arlington Springs, Upward Sun River, Paisley coprolite or burial plates).
- The only images of people are the Jefferson and Jackson portraits and the McJunkin photograph, all by age PD, captioned with artist or photographer and date. No living person is shown.
- No other channel, studio or living artist is named as a style reference. Charles R. Knight and Heinrich Harder are named only as sources of public-domain art, never as a style target.
- Licences are expectations only. Nothing is cleared until the editor confirms each file page and writes it to `sources.md`.

---

---
