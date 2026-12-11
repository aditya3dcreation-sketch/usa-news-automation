---
slug: usa-history-ep01-first-peoples
stage: 11 — Thumbnails
agent: thumbnail-director
date: 2026-12-11
inputs: [CLAUDE.md, WORKFLOW.md (Step 11, as named in the brief), templates/thumbnail-concepts.md, .claude/skills/visual-standards/SKILL.md (thumbnail rules), output/scripts/usa-history-ep01-first-peoples/hooks.md (cold opens, alignment note), output/scripts/usa-history-ep01-first-peoples/script-v2.md (cold open, Ch 2, Ch 3, Ch 6 lines), output/scripts/usa-history-ep01-first-peoples/story-architecture.md, output/storyboards/usa-history-ep01-first-peoples/storyboard.md (Map list, Asset list), .claude/skills/complete-history-studio/engine/doc.py (palette). visual-prompts.md does NOT exist; art comes from the storyboard Asset list.]
status: DRAFT
---
# Thumbnail Concepts — The Complete History of the United States, Ep. 1: The First Peoples

Paired titles are proposals only; the final title belongs to youtube-seo-specialist.
Nothing is cleared: every image still goes through `scripts/photos.py` and `sources.md`, and a concept is dropped if its image fails clearance.

## Series layout system (reused by all 58 episodes)
Canvas 1280×720, safe margin 48 px. The layout is original to Untold Ledger.

| Element | Spec |
|---|---|
| Art zone | Full bleed, one real image or one atlas map. Subject sits right of centre, in the right two-thirds. |
| Episode badge | Top-left, 48 px from the edges. Rounded rectangle 190×96 px, fill INK `#2E2418` at 92%, 4 px GOLD `#A8823A` border. "EP 1" in Cinzel Bold, 64 px, `#E3C27A`. Always in the same place; only the number changes (EP 1 to EP 58). At 168×94 it renders about 25×13 px, so the number is read as a shape plus a digit, not as small text. |
| Headline | Cinzel Bold, all caps, `#F6EFDF` CREAM with a 6 px `#140C04` outer stroke and soft shadow. Left-aligned, bottom-left, two lines at most, cap height at least 110 px (at least 15 px at 168 px wide). |
| Year or question line | Optional. Cormorant Garamond Italic Medium, `#E3C27A`, 54 px, under the headline. Part of the 4-word budget, so it is only used where the budget allows. |
| Bottom-right | Kept clear of text (YouTube's duration stamp). |
| Scrim | Left-to-right gradient `#140C04` 0% to 70% alpha over the left 45% of the frame, as the film's caption scrim does, so the text is always on a dark ground. |
| Series name | Not on the thumbnail (it would be unreadable at 168 px). It belongs in the title and the video's title card. |

The badge, the scrim, the type and the left-text, right-art split are fixed. Each episode swaps only the art, the headline and the number.

## Concept A — Artifact-led: the single footprint (hypothesis: a real, human, physical object plus an honest question gets the highest CTR from new viewers)
- **Concept:** One child-sized footprint in pale lakebed mud, raked by low light, with the headline as a question. It is the same image that opens the film (cold open A), so thumbnail, first sentence and first picture match.
- **Focal point:** The toe-and-heel impression, placed at the right-third intersection.
- **Composition:** A-001 cropped tight on one print, with the surface running out of frame to the right. Badge top-left. Headline bottom-left in two lines. Optional parchment locator inset, bottom-centre-right: a 150×110 px atlas panel (M-01, Natural Earth) with a pin on New Mexico. It is dropped if it clutters the 168 px view.
- **Colors (hex) & contrast:** Mud and gypsum, graded to warm greys `#C9BBA0` and `#8A7A5E`, with the print's shadow side pushed to `#2E2418`. Scrim `#140C04`. Text `#F6EFDF` on dark scrim, about 14:1. Badge gold `#E3C27A` on ink, about 9:1. The print's depression is the darkest mid-tone in the right half, so it reads as a shape.
- **Text overlay (3 words) / font / placement:** `23,000 YEARS?` in Cinzel Bold, bottom-left, two lines ("23,000" large, "YEARS?" below). The question mark is mandatory: the age is grade C [C-022] and the script says "dated them to … about 23,000 and 21,000 years ago" with critics named [C-025][C-026]. Never "23,000 YEARS OLD". It doesn't repeat the title.
- **Emotion & curiosity gap:** Quiet awe and intimacy, a person who really stood there. The gap is "how can anyone know that?" It is paid off in the cold open (0:00–1:20, with the question "how do you date a footprint?") and in full in Ch 2 (8:34–12:10: seeds, pollen, lake mud, two groups, critics, "most specialists now accept the older age, but not all").
- **Paired title (proposal):** "The First Peoples: The Complete History of the United States, Part 1" or "Who Were the First Americans? The Complete Story, from the Ice Age to AD 800". The title promises the whole story; the thumbnail supplies the hook.
- **Mobile legibility (168×94):** Survives: the one dark print on pale ground, "23,000" (the biggest element), the "?" and the gold EP badge. Lost: the locator inset and the "YEARS?" line may blur, which is acceptable because "23,000?" still carries the idea.
- **Build notes:**
  - Source image: Asset **A-001** (NPS White Sands "Fossilized Footprints" / USGS Fact Sheet 2025-3046). Licence: NPS and USGS usually public domain, but some are credited to Bournemouth University, so **needs clearance per image**. Choose an image where a single print is clearly visible and the credit is federal. Fallback if clearance fails: A-002.
  - Crop: about 1:1.6 around one print, shot angle as supplied; no repainting, no added prints, no overlaid human figure or "reconstruction".
  - Colour grade only (contrast, warmth, vignette). Caption not needed on the thumbnail, but the credit goes into `sources.md` and the description.
  - Type: Cinzel Bold (OFL) for the headline and badge.
- **Image prompt:** None. Real photograph only (A-001).
- **Negative prompt / exclusions:** No AI images, no generated or drawn people, no human remains, no composite footprints, no "arrow" or glow effects on the print that imply a find the film doesn't show.

## Concept B — Map-led: the Ice Age continent (hypothesis: viewers who search "how did the first Americans get here" respond to a big-picture atlas image and a concrete number)
- **Concept:** The parchment atlas at the height of the last Ice Age: a pale wash of ice across the north, the coastline pushed out, Siberia and Alaska joined by a broad plain.
- **Focal point:** The joined Beringia plain at the top, with the ice margin below it.
- **Composition:** Map M-02 (M1), framed on Alaska–Beringia–northern North America. The camera sits left of the Bering Strait so the plain falls in the right-hand art zone and the scrim covers the empty Pacific. A small pin on New Mexico (M-01 position) is allowed as a gold dot; there is no route arrow, in line with Ch 2 and Ch 4 ("no route drawn").
- **Colors (hex) & contrast:** Atlas colors from the engine: LAND `#ECE1C6`, SEA `#C9D3CC`, a deeper sea tone `#2F5D74` (LAPIS) pulled up for contrast, ice wash `#F6EFDF`, borders and coast ink `#2E2418`, gold dot `#A8823A`. The map is graded darker than the film's atlas shot so cream text can sit on a deep LAPIS-to-ink left half. Text about 11:1 against `#1E3F50`.
- **Text overlay (4 words) / font / placement:** `SEA 400 FEET LOWER` in Cinzel Bold, bottom-left in two lines ("SEA 400" / "FEET LOWER"), or the 3-word alternative `ICE AGE AMERICA`. The number comes from [C-005][C-006]. The script says "about 400 feet lower" and the map labels it approximate. If the headline is used without "about", the thumbnail must not be a bare claim, so this version is tested only with the 3-word alternative if QC objects.
- **Emotion & curiosity gap:** Scale and strangeness: the same continent with a different shoreline. The gap is "how did people live and move here?" It is paid off in Ch 1 (5:22–7:49, the -400 ft coastline and Beringia), Ch 4 (the two routes), and L2's "how" answer (the coast favored, unproven [C-055]).
- **Paired title (proposal):** "The Complete History of the United States, Part 1: The First Peoples" (neutral, series-first), or "How Humans Reached America, and What They Built Before 800 AD".
- **Mobile legibility (168×94):** Survives: the blue-and-cream split, the pale ice mass, the badge and "400". Lost: coast detail, mountain symbols, place names. The concept relies on contrast between ice and sea, so ice wash must be bright enough.
- **Build notes:**
  - Source: Map **M-02 (M1)** from the studio atlas: Natural Earth coastlines and bathymetry (public domain; the layer is flagged "confirm layer is PD" in the Map list) with the hand-drawn ice overlay after Clark et al. 2009 (*Science* 325). Ice margins and the shoreline are labeled approximate; keep a tiny "approximate" in the corner only if it stays legible, otherwise state it in the video description and title card.
  - Crop: Alaska–Beringia–Canada at 16:9, no modern state lines, no borders (the Map list says none).
  - No people, no route arrows, no ships.
  - Type: Cinzel Bold; badge as the series layout.
- **Image prompt:** None. Render M-02 from the studio engine (no generative imagery).
- **Negative prompt / exclusions:** No AI art, no invented polity borders, no migration arrow (routes are unproven), no modern logos, no photographs mixed into the map.

## Concept C — Object-led: the Clovis point and the "not the first" claim (hypothesis: viewers who half-remember "Clovis first" click on a correction, and it strongly signals a history that goes deeper than the textbook)
- **Concept:** A single fluted Clovis point, lit from the side so the groove catches light, on a dark ground. The headline says the textbook idea is wrong.
- **Focal point:** The flute channel running up the face of the point.
- **Composition:** A-005 point photo, point centred right and tilted about 15 degrees so the flute catches light; dark ground; badge top-left; headline bottom-left.
- **Colors (hex) & contrast:** Stone `#8C7552` to `#D9CBB0` against INK `#2E2418` to `#140C04` background; the rim light is the brightest element. Text `#F6EFDF` on scrim, about 14:1. Gold `#E3C27A` accent on the badge only.
- **Text overlay (3 words) / font / placement:** `NOT THE FIRST` in Cinzel Bold, bottom-left, two lines ("NOT THE" / "FIRST"). No year in the overlay, to keep the budget. This is payable: the script states that "the idea that Clovis people were the first Americans is now abandoned" [C-179] (Ch 3, ~16:25), though "how much earlier people came is still argued". The thumbnail does not claim White Sands.
- **Emotion & curiosity gap:** Surprise and a little intellectual pride, "I was taught that." The gap is "then who was first, and how do we know?" It is paid off in Ch 3 (the sites from Idaho to Florida), the Ch 2 footprints and the Close.
- **Paired title (proposal):** "The Complete History of the United States, Part 1: Before Columbus, Before Clovis" is not recommended (it has a fixed claim). Preferred: "The First Peoples of America: The Whole Story to AD 800".
- **Mobile legibility (168×94):** Survives: the bright angular point on dark ground and the bold "NOT THE FIRST". Lost: the flute detail at small size, so the point's silhouette must be strong. This is the highest-contrast of the three.
- **Build notes:**
  - Source: Asset **A-005**. Commons "Clovis_Rummells_Maske.jpg" (Whittaker; Iowa Office of the State Archaeologist), or "Clovis spearpoints, Cleveland Museum of Natural History", or the USDA 2006 photo. Licence: CC BY-SA 2.0/3.0 (credit and share-alike required; the thumbnail is an adaptation, so confirm share-alike compatibility with the channel's use, or choose the PD-USGov-USDA image) **or** PD-USGov-USDA; **verify before use**.
  - Crop: tight on one point, background replaced with a plain dark fill only if the licence allows derivatives; otherwise crop on a dark original.
  - Fallback if clearance fails: the film's ink-and-wash drawing of a Clovis point (as in cold open C), which is an object drawing from the film itself.
  - Type: Cinzel Bold.
- **Image prompt:** None. Real photograph only.
- **Negative prompt / exclusions:** No AI image, no hand holding the point (no living people), no blood or hunting scene, no invented inscription.

## A/B test plan
Titles stay fixed across thumbnail variants except where a different title is the stated variable. Every YouTube A/B ("Test & compare") test runs on one title.

| Variant | Hypothesis | Start order | Success metric | Min. sample |
|---|---|---|---|---|
| A — Footprint, "23,000 YEARS?" | A real human trace and an honest question give the strongest curiosity and match the cold open | **1 (starter)** | CTR; guardrail average view duration (AVD) and the 30-second retention of the cold open must not fall below the channel's norm | At least 5,000 impressions per variant over at least 7 days, or the platform's "likely winner" threshold, whichever is later |
| B — Ice Age map, "SEA 400 FEET LOWER" | A concrete, map-led image attracts viewers who want the "how did they get here" explanation | 2 | CTR; guardrail: AVD in Ch 1 to Ch 4 | Same |
| C — Clovis point, "NOT THE FIRST" | A correction of a half-remembered story attracts history-literate viewers | 3 | CTR; guardrail: AVD and retention through Ch 3 (the payoff) | Same |

Rules for switching:
- Switch to another variant only after the minimum sample and only if its CTR is higher by at least 10% relative **and** its AVD is not more than 5% lower than the current one. A higher CTR with a falling AVD means the thumbnail is over-promising, so keep the current one.
- If variant C wins on CTR but AVD drops, the likely cause is that viewers expected the White Sands "who was first" answer; keep A.
- Record the result in `output/final-packages/usa-history-ep01-first-peoples/PIPELINE-STATUS.md` or the daily log.
- Publishing, uploading and running the YouTube test stay with the human owner.

**Recommended starter: A**, paired with a title that carries the whole-story promise. Reasons: it is the cold-open image (the viewer sees what the film opens on), the image is the most distinctive for a series that will have 58 episodes, and the question mark keeps the claim honest.

## Compliance check (no real faces, logos, fake evidence, unpaid promises)
- [x] Real art, real photos or the atlas only; no AI images; no drawn or reconstructed people; no human remains (footprints and a stone tool are traces, not remains); no gore.
- [x] No living people, no faces, no modern logos, no other channel's thumbnail style. The layout is original (left text, right art, gold EP badge).
- [x] Age claim: "23,000 YEARS?" keeps the question mark (C-022 is grade C and disputed). Concept B's "400 feet" matches the script's "about 400 feet" and the map is labeled approximate. Concept C matches [C-179] as stated in Ch 3.
- [x] Every promise is paid off in the film: footprints and dating (cold open, Ch 2), the lower sea and Beringia (Ch 1), Clovis-first abandoned (Ch 3).
- [x] Licences: A-001 and A-005 need clearance (flagged above); the map is built from public-domain Natural Earth data plus a hand-drawn overlay. Credits go into `sources.md` and the description.
- [x] Everything shown in the thumbnail is shown in the documentary (A-001 at 0:00 and in Ch 2, M-02 in Ch 1, A-005 in Ch 3 and Ch 4).
- [x] Text ≤ 4 words and not identical to the title.

## Open issues for the manager
1. The visual-prompts file does not exist, so the sourcing list is the storyboard Asset list. Photo selection and licence checks for A-001 and A-005 are still open.
2. "SEA 400 FEET LOWER" omits "about". If QC wants the hedge, use "ICE AGE AMERICA" instead (it is also a valid 3-word fallback).
3. The EP badge should be built once as a reusable template asset (INK fill, gold border, Cinzel "EP n"). The 58-episode numbering relies on the series plan being frozen (P-01 is not confirmed frozen). The badge does not state the total.
