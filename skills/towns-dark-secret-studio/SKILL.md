---
name: towns-dark-secret-studio
description: Makes episodes of "Your Town's Dark Secret", a faceless, fully animated, serialized YouTube series for a US audience (10-14 min episodes, or any length, plus Shorts). Retired archivist Eli Graves follows anonymous typed letters from one real American town to the next and uncovers each town's documented dark history (mine fires, toxic waste, dam failures, buried disasters). Sitcom-cartoon look at night - thick-outlined, big-eyed characters, Eli and his beagle Biscuit, a green station wagon, a welcome sign whose population counts down, the typed letter, a red-string case map of the US, and real photos taped onto the page at every big moment - plus a free narrator, a generated noir score and a full upload pack. Use for "your town's dark secret", "Eli Graves", "dark history of [US town]", "ghost town episode", "abandoned American town", "Centralia/Picher/Love Canal episode".
---

# Your Town's Dark Secret Studio

This skill turns any real American town with a documented dark history into a finished episode of one continuing series. Every episode has two layers:

- **The real story (factual):** the town, what happened, who it happened to, what it is like today. Every date, number and name is sourced.
- **The frame story (fiction, runs all season):** Eli Graves receives a typed letter signed "- R." that sends him to the town. In every town he finds the next letter. The letters are slowly leading him home.

Never mix the two layers. No fictional event happens in a real town, and no real person does or says anything fictional.

The reference film is `examples/centralia/`, a 28-second cold open for Episode 1. Copy it for every new episode.

## The look: night-time Sitcom Toon + case map + real photos

The cartoon uses the toon kit's grammar: thick near-black outlines that wobble (boil) at 12 fps, flat colours with one hard shadow shape, big white eyes with tiny pupils, brows that carry the emotion, and a reaction close-up after every shock. This series lives **at night**:
- blue-grey fog sets (`NIGHT`)
- one warm amber light per shot (headlights, a lamp, a flashlight)
- red (`WARN`) only for warnings and dates

There is no time portal. Era jumps go through a **spinning newspaper front page** (`paper_wipe`).

Three layers take turns, and a new picture lands every 3-4 seconds:

| Layer | Where (`engine/`) | Use it for |
|---|---|---|
| **Cartoon scenes** | `town.py`: `main_street`, `wagon`, `pickup`, `town_sign`, `smoke_vents`, `steeple`, `fog`; `toon.py`: `outdoor`, `room`, `person`, `bubble`, `tag`, `closeup` | Acting the story out with the town cast (`SPEC`: miner, firefighter, townsman, townswoman, kid, official, reporter, epa, worker, farmer), short speech bubbles and name/date tags |
| **Guide** | `town.eli()` + `town.biscuit()` | Eli Graves is the on-screen host: he arrives in the wagon, points, reacts, and holds the yellow legal pad. Biscuit howls at abandoned buildings |
| **The letter** | `town.letter_card()` | Full-frame typed letter (every "e" faded, signed "- R."), typed on while the narrator reads it. Once per episode, near the end |
| **Welcome sign** | `town.town_sign()` | Population counts down from the peak to today. Pass a string ('1,000+') when only an estimate is sourced |
| **Giant number** | `town.big_number()` | One shocking figure per episode: people left, years burning, tons dumped |
| **Case map** | `usmap.case_map()` | **Every time a place is named.** An old paper map of the US: the state turns red, push pins with paper labels, and a red string from town to town in the order Eli visited them. It needs no download |
| **Satellite map** (optional) | `satmap.SatMap().draw(...)` | Real NASA Earth for big geography (rivers, coal fields, a dam valley). It works only if `setup.sh` fetched the imagery |
| **Real photos** | `town.auto_photos()` from `photos.json` (automatic), `town.photo()` by hand | Real photos, newspaper pages and government documents in a thick wobbly frame with a caption tag, for every big moment, person and place. Until a file is downloaded it draws a labelled placeholder, which must never ship |
| **Telestrator marks** | `toon.scribble_circle()`, `toon.scribble_arrow()` | Red loops and arrows on photos and documents: circle the crack, the signature, the date |
| **Hard light** | `toon.light_cone()` | Grim moments (a mine shaft, an evacuation at night): one flat cone of light, and everything else sinks into shadow. No blood, ever |
| **Title card** | `town.case_title()` | "YOUR TOWN'S DARK SECRET" + the town name slammed in, with a red underline and the episode number |
| **Era jump** | `town.paper_wipe(c, v, CUTS)` at the end of every scene | A spinning front page fills the frame. `CUTS = [(t, '1962'), ...]` puts the year on the page |

Rules:
- **A case map every time a town, state or route is named.** Keep it short (3-5 s). Never fake a location.
- **About a third of the film is real photos and documents**, a third cartoon, and the rest maps, signs and cards. No scene holds longer than about 4 seconds without something changing.
- **What is on screen matches the words being said at that moment.** Cue on the narrator's words with `T('phrase')`.
- **Jokes live in the bubbles, Eli's deadpan and Biscuit.** They never appear in the narration of a death. For deaths, injuries and children in danger: cut to a real photo or a calm cartoon, keep a steady voice, and show no blood.
- **Hide the series' two Easter eggs in every episode:**
  - the white church steeple (`main_street` draws one, or call `steeple()`)
  - the blue pickup parked in the background (`pickup()`)

  Viewers hunt for them.
- **Real photos only:** public domain or free licences, credited on screen (bottom right) and in the description. Never use AI images of real people or real events.

## Length and preview (always)
Ask how many minutes the episode should be before writing or rendering anything long (default: 12 minutes). Always render a **60-90 second preview first**. It should cover:
- the cold open
- the title
- the case map
- the first real photo
- Eli arriving in town

Render the full episode only after the user approves it.

## 0. Setup (Claude does it; the user never types commands)
Say in one line: "Setting the studio up now. The first time takes a few minutes." Then run `bash setup.sh` from this folder. It does three things:
- installs the Python packages
- downloads the free narrator voice once (about 330 MB)
- tries to fetch the optional satellite Earth

If Python or ffmpeg is missing, give the user the one link the script prints, wait, then run it again. If Wikimedia is busy, the satellite map is skipped. The case map still works.

Make the project folder yourself: `~/TownsDarkSecret/ep<NN>-<town>/` with `media/`. Copy `examples/centralia/edit.py` there and set `TDS_ENGINE` to this skill's `engine` folder (or edit the `ENG` line).

## 1. Town
If the user has none, give the next town from the season lineup (below) or 5 options. Give each one:
- the one-line secret
- the cold-open moment
- how much free photography exists
- any sensitivity notes

Never invent numbers. Viewer-suggested towns from comments are welcome, but check them first:
- Is the dark story documented?
- Is it safe to cover without accusing living people?

## 2. Research and sources
Write `sources.md` before any script. It holds:
- peak and current population (with census year)
- a timeline (date - event - source)
- the documented people (and whether each is a public figure)
- legal outcomes in their exact wording ("settled without admitting wrongdoing", "was found liable")
- what is unknown or disputed
- at least 3 sources

Mark anything unverified `[VERIFY]` and keep it out of the script until it is checked.

## 3. Script
- **Cold open (20-35 s):** start on the strangest true fact about the town today. Centralia opens on "Right now, under this quiet road, a fire is burning."
- **Previously on (Episode 2 on):** three lines on the letters so far.
- **Then the title:** "This is Your Town's Dark Secret."
- **Then the episode beats.** Eli narrates in the first person when he is in town ("I drove in just before dawn"), and in documentary third person for the history.

| Beat | Length | Purpose |
|---|---|---|
| Arrival | ~1 min | Eli drives in; what the town looks like now |
| The good years | ~1.5 min | Make the viewer care about the town at its peak |
| The first crack | ~2 min | The decision, accident or warning sign that started it |
| The descent | ~3 min | Escalation, cover-ups, the people affected |
| The breaking point | ~1.5 min | The disaster, evacuation or exposure |
| What remains | ~1 min | The town today; laws and lawsuits that followed |
| The letter | ~45 s | Eli finds the next letter (`letter_card`); this episode's frame-story beat |
| Cliffhanger | ~20 s | The name of the next town |

- **Find the hidden irony and use it.** For example, Love Canal's land was sold to the school board for $1.
- **Every 60-90 seconds, add a re-hook line:** "But that wasn't the worst part."
- **One call to action only, inside the story:** "If your town has a secret, leave its name below. Eli reads every letter."
- **Pace:** about 140 words a minute. Show the script to the user and wait for an OK.

## 4. Voice, timings, music
- **Voice:** `python3 tools/tts.py script.txt vo.wav am_michael 0.92` (free and offline; a deep, slow, older male read suits Eli). If the user has an ElevenLabs voiceover, use their file instead.
- **Timings:** `python3 tools/transcribe.py vo.wav words.json`. Cue every beat on the narrator's words with `T('phrase')`.
- **Music:** `python3 tools/score.py vo.wav score.wav mood=noir hits=<big moments> drops=<a:b,...>`. This generates a noir score (sub drone, low strings, glassy notes) that is never copyright-claimed. Put hits on the title and the giant number, and drops (near silence) under the letter and under any death.

## 5. Photos and documents (automatic)
Photos are found, downloaded, credited and placed without the user doing anything.

1. **Write the shot list.** As soon as the script is approved, write `photos.json` in the project folder: one entry per real photo, 15-25 per 80 seconds. Each entry has:
   - `file`: the name to save it under
   - `query`: what to search for (town + subject + era works best)
   - `also`: optional backup queries
   - `cue`: the narrator's words where the photo appears
   - `caption`: what the photo shows (true and specific)
   - optional: `shift` (seconds after the cue), `circle` ([x, y, rx, ry] as fractions of the photo, for the red loop), `year` ([1962, 2026], a counting year card), `focus`, `expr` (Eli's face), `eli` (false hides Eli)
2. **Fetch them:** `python3 tools/autophotos.py photos.json media/`. It searches three free sources in order:
   - Wikimedia Commons
   - Openverse (Flickr and other CC collections)
   - the Library of Congress (only items whose own record says "No known restrictions")

   It accepts only public domain, CC0, CC BY and CC BY-SA. It saves each photo at up to 1920 px with a `.credit.txt` and builds `media/_contact.jpg`.
3. **Check them with your own eyes.** Open `media/_contact.jpg` and look at every photo against its caption. A search can return the wrong town, a modern photo for a historical caption, or a map instead of a photo. Swap a wrong pick with `python3 tools/autophotos.py photos.json media/ --next <file>`, or change the query and run it again. Never caption a photo with something it does not show.
4. **They place themselves.** `auto_photos('photos.json', M, after=end)` in `edit.py` turns every shot with a `cue` into its own scene. Each scene starts on the narrator's words and runs until the next scene. It shows:
   - the dark wall and the photo in a frame with the photo's own aspect, with a slow push
   - the caption tag
   - the credit line, read from `.credit.txt`
   - the optional red circle and year card
   - Eli pointing from the corner

   To place a photo by hand inside a cartoon scene, use `photo(c, M + 'file.jpg', fit_rect(M + 'file.jpg'), v, t0, rot, 'caption')`. The credit is filled in automatically.
5. **If a source answers "busy" (429),** the tool waits, then moves on to the next source. Any shot still missing is listed with a search link, and the film shows a "PHOTO NEEDED" frame there. Run the tool again later, or download through the user's computer if you're connected to it. **Never render the final film with a placeholder showing.**
6. Good extra sources to name in queries:
   - FSA/OWI photos of coal towns (Library of Congress)
   - HABS/HAER building surveys
   - EPA and USGS images (US government works are public domain)

## 6. The edit file
Register scenes with `@S(t0)`. End every scene with `end(c, v)`, which runs `paper_wipe`.
- **Case map:** `case_map(c, v, MapCam([(t, lon, lat, zoom)]), states=[dict(name='Pennsylvania', t0=...)], pins=[dict(lon, lat, label, t0)], string=[(lon, lat), ...], string_t=(t0, dur), label=('County, State', t0), year=(y0, y1, ta, tb))`.
  - Zoom is in pixels per degree: about 30 for the whole US, 150-200 for a state, 600 for a county.
  - The string runs through every town visited so far this season, in order.
- **Cartoon scene:** draw a set (`main_street(c, v, 'fog'|'dusk'|'day', dead=...)` or `toon.outdoor` / `toon.room`), then people (`person(c, x, feet_y, scale, SPEC['miner'], v, pose, expr, talk=...)`), then Eli (`eli(...)`), then bubbles and tags.
  - Use `dead=True` for the town today (boarded windows, no lights).
- **Reaction close-up:** `closeup(c, x, y, zoom, shake, v)` ... `c.restore()`.
- **Chapter holds:** `SEGS = [('V', 0, t), ('H', 0, 2.8, 1000.0, 1.0), ('V', t, end)]` plus `@S(1000.0)`.

## 7. Check, render, deliver
1. Run `STILLS=1,5,9 python3 engine/render.py . /tmp/st` and look at a still from every scene. Check for:
   - text cut off
   - overlapping labels
   - the wrong year
   - a placeholder photo
2. Run `autophotos.py` once more and confirm no shot is missing.
3. Render: `python3 engine/render.py . out.mp4` (writes at -14 LUFS).
4. Transcribe the final MP4. Run `python3 tools/sheet.py out.mp4 words.json 0 <end> 2.5 sheet.jpg` and read every frame against the words under it. Fix, re-render and check again. Only then send.
5. Deliver the upload pack:
   - 3 titles (under 60 characters, e.g. "The Town That Has Been Burning Since 1962")
   - a description with chapters, every source and every credit line, plus this disclaimer: *"The historical events are real and based on the sources above. Eli Graves, the letters and Harlow Creek are fictional, created to tell these true stories."*
   - tags (town, state, topic, "dark history", "small town america", "ghost towns usa")
   - a pinned comment that asks viewers for their town
   - 3 thumbnail ideas (Eli in silhouette or the landmark in fog, one 2-4 word line like STILL BURNING, one red element, an episode badge)
   - 3 vertical Shorts (each 45-58 seconds, with text on screen in the first second):
     - the hook
     - the letter moment
     - then-vs-now with the population numbers
6. If the visuals depict realistic real events, turn on YouTube's "altered or synthetic content" disclosure.

## Series bible

### Cast

**Eli Graves (`SPEC['eli']`, `eli()`):**
- 67, retired newspaper archivist (38 years); lives above a closed bookstore in Pittsburgh.
- Look: grey trim beard, round glasses, flat cap, brown corduroy jacket, leather satchel, yellow legal pad.
- Drives a faded-green 1994 station wagon with a cassette player.
- Character: quiet, patient, dry humour, deeply respectful of the dead.
- Flaw: he has never gone back to where his hometown was.
- Catchphrases: "Records don't lie. People do." / "Let's see what this town forgot." / "Every secret has a paper trail."

**Biscuit (`biscuit()`):**
- An old beagle mix who rides in the passenger seat.
- Howls at abandoned buildings. Comic relief.

**"R." / Ruth Kessler (`SPEC['ruth']`):**
- 71, the letter writer.
- **Never shown before the finale.** Until then she appears only as a typed letter, a gloved hand, a silhouette, or the blue pickup.
- Wants truth, not revenge.

**Nora Vasquez (`SPEC['nora']`):**
- 34, Eli's former intern, now a county records clerk.
- Talks to him on the phone and pulls documents. Fast and funny.

**Dana Pierce (`SPEC['reporter']`):**
- A true-crime podcaster also chasing the letters.
- A red herring in episodes 7-9.

**Walter Graves:**
- Eli's late father, a state engineer.
- Appears only in sepia flashbacks, with his face in shadow until the finale.

### Season 1 mystery (reveal only in Episode 10)
- Eli's hometown, **Harlow Creek** (fictional), was flooded for a reservoir in 1971.
- His father signed the falsified survey that called it "uninhabitable."
- Ruth's family lost their farm under the water.
- Final image: a drought year, the church steeple rising out of the reservoir (`steeple(..., water=True)`), and Eli and Ruth standing on the cracked mud.

### Season 1 frame-story beats
| Ep | Beat |
|---|---|
| 1 | First letter. Eli is skeptical, but goes and finds letter #2 in Centralia. |
| 2 | Eli realises "R." has been following his old archive requests. |
| 3 | A letter holds a photo of a steeple in water. Eli doesn't recognise it yet. |
| 4 | Eli's own name appears in a letter for the first time. |
| 5 | A letter arrives on his father's old state-office stationery. |
| 6 | A page is missing from his family files. |
| 7 | Dana Pierce shows up chasing the letters. |
| 8 | Eli finds a 1971 relocation list with the Kessler family on it. |
| 9 | Eli drives to the lake where his town used to be. |
| 10 | Ruth reveals herself, and Eli reads the falsified survey aloud. |

### Season 1 town lineup (real and documented; verify every number in `sources.md` before scripting)
| Ep | Town | Secret |
|---|---|---|
| 1 | Centralia, Pennsylvania | A coal-mine fire has burned under the town since 1962; the 2020 census counted 5 residents |
| 2 | Times Beach, Missouri | Roads sprayed with dioxin-contaminated waste oil; a 1982 flood; a federal buyout; the town was disincorporated |
| 3 | Picher, Oklahoma | Lead-mining waste (Tar Creek Superfund site), poisoned children, a 2008 tornado, a buyout |
| 4 | Love Canal, New York | Homes and a school built on a chemical dump; a 1978 emergency declaration; led to the Superfund law |
| 5 | Johnstown, Pennsylvania | The 1889 South Fork Dam failure above the town |
| 6 | Libby, Montana | Asbestos from a vermiculite mine; the EPA's first public health emergency (2009) |
| 7 | Hinkley, California | Chromium-6 in the groundwater; the 1996 settlement (use exact legal wording) |
| 8 | St. Francis Dam, California | A dam collapsed in 1928, hours after it was inspected |
| 9 | Rosewood, Florida | A Black town destroyed by a white mob in 1923. **Treat it with full seriousness: no comedy, no howling dog, no spooky styling.** |
| 10 | Harlow Creek (fictional) | The finale |

Season 2 pool (research first): Treece KS, Bodie CA, Cairo IL, Kennecott AK, Thurmond WV, Cahawba AL, Glenrio TX/NM, Rhyolite NV, Jerome AZ, Pithole PA, Bannack MT, and towns that viewers send in.

## Files
- `engine/town.py`: this series' kit (Eli, Biscuit, town cast, main street, wagon, pickup, sign, letter, smoke, steeple, giant number, title card, newspaper wipe, photo with placeholder).
- `engine/usmap.py`: the case map of the US (state fills, push pins, red string).
- `engine/toon.py`: the base cartoon kit (people, sets, props, bubbles, photo cards, close-ups, telestrator, light cone).
- `engine/satmap.py`: the optional satellite map.
- `engine/history.py`, `engine/moves.py`, `engine/kit.py`: image loading, map camera, type and drawing helpers.
- `engine/timeline.py` and `engine/render.py`: the scene registry, render and mix.
- `engine/audio.py`: the generated score.
- `tools/`: voice (`tts.py`), timings (`transcribe.py`), score (`score.py`), automatic photos (`autophotos.py`), single-photo search (`photos.py`), contact sheets (`sheet.py`).
- `assets/`: fonts (OFL), Natural Earth countries, US state outlines.
- `examples/centralia/`: the reference cold open (`script.txt`, `words.json`, `photos.json`, `edit.py`, `media/`).

## Credits
- The engine is adapted from the Entire History Studio skill.
- US state outlines come from US Census-derived public data (PublicaMundi MappingAPI).
- Satellite imagery: NASA Blue Marble (public domain).
- Countries: Natural Earth (public domain).
