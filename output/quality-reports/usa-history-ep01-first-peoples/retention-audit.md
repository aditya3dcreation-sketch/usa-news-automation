---
slug: usa-history-ep01-first-peoples
stage: 13 — Retention Audit
agent: retention-editor
date: 2026-12-11
inputs: [CLAUDE.md, templates/retention-audit.md, .claude/skills/retention-psychology/SKILL.md, .claude/skills/untold-ledger-style/SKILL.md, output/scripts/usa-history-ep01-first-peoples/script-v2.md, output/scripts/usa-history-ep01-first-peoples/hooks.md, output/scripts/usa-history-ep01-first-peoples/audience-analysis.md, output/scripts/usa-history-ep01-first-peoples/story-architecture.md, output/storyboards/usa-history-ep01-first-peoples/storyboard.md, output/fact-checks/usa-history-ep01-first-peoples/script-claim-audit.md (N5–N7), output/fact-checks/usa-history-ep01-first-peoples/fact-check-report.md (rows C-143, C-144 only, for the Puerto Rico date check)]
status: FINAL
---
# Retention Audit — script-v2.md (The First Peoples, Ep 01)

## Verdict: READY AFTER MUST-FIX
**v3 revision required: YES.** It is a light revision: four MUST-FIX items (the deferred claim-audit items N5–N7, where N5 covers two lines) plus a trim and clarity package. No restructure is needed.

**Narration words:** 6,666 (validator count, per the claim audit, N7). My section-by-section hand count comes to about 6,700, which agrees. The script header's figure of ≈ 7,070 is wrong.
**Est. runtime:** narration alone is about 44:25 at 150 wpm and about 46:00 at 145 wpm. With cards, pauses and holds (about 1:35–2:20), the full film runs about **46:00–48:20**.
**Within 40–50 min without padding:** yes. The recommended trims below remove about 1:40 of repetition and bring the film to about **44:20–46:40**, inside or near the 45–48 target, with margin for the narrator's real pace.

### Runtime reconciliation (why the storyboard says 50:20)
- The storyboard's figure of about 50:20 was built "from the script's section ranges and v2 word counts (about 145 wpm)" (storyboard L16–18). The script header's ≈ 7,070 words at 145 wpm gives 48:45 of narration, and adding about 1:35 of holds gives 50:20. So the overrun most likely comes from the inflated header count, not from the script. This is my inference from the arithmetic; the storyboard does not show its word count.
- With the validator's 6,666 words, the same method gives about 45:58 + 1:35 ≈ **47:35** at 145 wpm, or about **46:00** at 150 wpm. If the Kokoro `am_michael` voice reads slower (about 140 wpm), the film would run about 49:10. That is still in band but tight. This is why I recommend the trims.
- **Recommendation:** apply the MUST-FIX and SHOULD-FIX items (about −100 s of narration). If the rendered narration (`words.json`) still comes in over 48:00, apply the CONSIDER cuts marked "render > 48:00" (up to about −65 s more), and the other CONSIDER cuts if needed.
- **Protected elements, untouched by every cut:** the cold open (L27–47), the series title card (L55), the series introduction (L63, about 127 words ≈ 51–53 s, inside the required 45–60 s), and the next-episode CTA (L603, "In the next episode: … Subscribe so you don't miss it.").

### Padding / rushed check
- **Padding:** there is no padded chapter. The excess is repetition at seams: the cold-open facts restated in Ch 2, the "few centuries" Clovis point made four times, recap paragraphs at the ends of Ch 4, Ch 8 and Ch 11, and the meta beats in the Introduction.
- **Rushed:** Ch 11 (about 2:10) is lean but complete for its scope. The Puerto Rico beat in Ch 8 is rushed in a way that hurts orientation (no date the viewer can hold; see Chronology). Nothing needs to be lengthened.

---

## Predicted retention curve
Times are re-estimated from section word counts at about 145 wpm plus holds. They supersede the v1 timestamps printed in the script.

| Segment | Time | Chapter | Orientation (who/where/when) | Open questions | Engagement (H/M/L) | Why |
|---|---|---|---|---|---|---|
| 1 | 0:00–1:20 | Cold open | White Sands, NM; 23,000–21,000 ya (debated) | L1 dating; L2 central | **H** | A concrete artifact, a number that surprises, and a visible crack in the date. A strong first sentence. |
| 2 | 1:20–2:25 | Title card + series intro | Series ribbon, first peoples → 2011 | L1, L2 | M | The housekeeping risk is mitigated: it opens on the premise and hands back to the footprints. |
| 3 | 2:25–3:55 | Intro (part 1) | Alaska / Florida / Puerto Rico; Pleistocene | L2 | M | The "no history before Europeans … isn't true" correction is a good jolt. "Pleistocene" is defined but never used again. |
| 4 | 3:55–5:30 | Intro (part 2) | — | L2 (restated via the textbook account) | **M→L** | Four meta beats in a row (traditions, dating conventions, the textbook account, a roadmap) with no human or place anchor. This is the first real leak point. The dating-convention paragraph and the roadmap's second sentence are cut candidates (R-05, R-06). |
| 5 | 5:30–7:15 | Ch 1 | Beringia, 26,000 ya; map-led | L1 (paused), L2 | H/M | Strong visual (the sea drops, the plain rises). The "land bridge was a land, not a causeway" myth correction is memorable. |
| 6 | 7:15–9:05 | Ch 1 | Ice wall; DNA; 20,000 ya | L2 + "come to that burial in Chapter 6" | M | Genetics jargon (founding population, Ancient Beringians). It is held together by one clear idea and a forward promise. The closer "Yet far to the south…" is a good re-hook. |
| 7 | 9:05–10:50 | Ch 2 | White Sands, 2021 | L1 payoff begins | H (dips M) | The payoff ("Here is how you date a footprint") is excellent, but L157 restates the cold open's 61 prints, eight layers, 16 people and teenagers almost verbatim (R-07). |
| 8 | 10:50–12:40 | Ch 2 | 2022 → 2023 → 2025 → 2026 | L1 closed honestly | **H** | A detective structure: objection, re-test, re-test, verdict. "No stone tools" is used well. A clean forward pull to Idaho–Florida. |
| 9 | 12:40–14:30 | Ch 3 | Idaho, Texas, Pennsylvania | "before Clovis?" | M | Campaign-fatigue risk: a site-after-site template ("In <place>, <researcher> … <date> … critics …"). There are 5 named researchers in about 2 minutes. |
| 10 | 14:30–16:10 | Ch 3 | Texas, Florida, Chile | same | M/H | Page-Ladson (a mastodon in a sinkhole, now 30 ft underwater) is the best concrete image in the chapter. |
| 11 | 16:10–17:40 | Ch 3 | Monte Verde 2026; Oregon; floor of the story | Clovis-first closed; "which way?" opened | **H** | A live 2026 quarrel with direct quotes. Paisley's "fossilized human feces" plus DNA doubt is a good surprise. The chapter ends on a strong question. |
| 12 | 17:40–19:10 | Ch 4 | Ice-free corridor, 15,000–12,600 ya | "which way?" | **H** | Question → test → answer (sediment DNA), plus the Willerslev quote. Clear stakes. |
| 13 | 19:10–20:35 | Ch 4 | Coast; Santa Rosa Island | resolved | M | Arlington Springs (watercraft) is good. L263 then re-explains the coast and corridor points just made (R-09). |
| 14 | 20:35–22:30 | Ch 5 | Blackwater Draw, NM; 1929–37; 2020 dating | Folsom tease (next chapter) | M | Origin of the name, the Whiteman letter and the Folsom forward tease. This is the start of the mid-film slump zone (about 40–60 %, ≈ 19–29 min). |
| 15 | 22:30–24:40 | Ch 5 | San Pedro Valley, AZ; White Sands trackway; Montana | extinction argument teed up | M→H | The San Pedro trio (Naco / Lehner / Murray Springs) is list-like. The carried-child trackway and the Anzick genome and reburial are the human peak of the middle third. "Few centuries" is said four times between L267 and L309 (R-10). |
| 16 | 24:40–26:30 | Ch 6 | Younger Dryas, 12,900 ya | overkill vs climate | M | A fair debate, kept short as the audience analysis asked (one number: 14 of 76). |
| 17 | 26:30–28:15 | Ch 6 | 1908–1927 Folsom → back to 13,000–11,000 ya → Alaska 11,500 ya | Folsom tease closed; Ch 1 burial promise closed | H → **M/L** | Folsom 1927 is a real turning-point scene, but L339 introduces 4 new names in one paragraph (R-12). The chapter then jumps back from 1927 to the Ice Age without a signpost (R-11) and ends on a tail of loose ends (Bering drowning, Holocene, Upward Sun River). |
| 18 | 28:15–30:05 | Ch 7 | Columbia River, 8,500 ya | — | H (interrupted) | The Kennewick / Ancient One story is a strong human anchor. Its setup (L365) is split from its payoff (L371) by a definitions paragraph (L367) (R-13). |
| 19 | 30:05–32:00 | Ch 7 | Florida, Missouri, Savannah River, Arctic | none of its own until L395 | **L/M** | **The softest stretch in the film (about 63–67 %).** It is a region-by-region sweep with no open question in play for about 2 minutes. Windover holds it. The Arctic Small Tool line has no stakes. The L395 closer (non-farmers about to build) is a good rescue. |
| 20 | 32:00–33:50 | Ch 8 | Watson Brake, LA, 3400 BC; Arizona; Puerto Rico | "do monuments need farming?" | M | The BC/AD switch is handled cleanly. Puerto Rico has no date the viewer can place (R-15). |
| 21 | 33:50–35:35 | Ch 8 | Poverty Point, 1700–1100 BC; Las Capas | L3 opened | **H** | Mound A in under 90 days is the chapter's climax, and the debate is named. The L3 hook is very strong, but the L439 recap just before it dilutes it (R-14). |
| 22 | 35:35–38:00 | Ch 9 | Moundsville WV, 250 BC; Ohio | Grave Creek 1838 tease; Serpent dating | M/H | A clear anchor. The two-camp Serpent Mound dispute works. The ending ("ceremonial heartland") is abstract but brief. |
| 23 | 38:00–40:20 | Ch 10 | Newark OH, first centuries AD | moon alignment | H/M | The moonrise payoff is the visual peak. The materials list is held up by the "trade or journeys?" debate. Decline by AD 400 is explained as debated. |
| 24 | 40:20–42:30 | Ch 11 | Mesa Verde, AD 550; Chaco; Illinois; Hawaii | — | **M/L** | A quiet chapter with a weak re-hook (the Ch 10 closer undersells it as "quieter changes"). The 12-claims-to-1 maize test is the one sharp beat. L529 duplicates what the Close says 6 minutes later (R-16). |
| 25 | 42:30–44:40 | Legacy | Virginia, early 1780s | L3 payoff | **H** | The signposted jump works, and a primary source (Jefferson) brings a new energy. |
| 26 | 44:40–46:10 | Legacy | 1820–1894 | L3 | **H** | Lost-race myth → Jackson 1830 → Grave Creek stone → Thomas 1894: real stakes, explained rather than preached. |
| 27 | 46:10–47:00 | Legacy | 1990–2023 | — | M | A date-dense list (1990, 2014, 2017, 2022, 2014, 2023). The reburial sentence repeats three stories already told. "Why does this matter" is answered in three points. |
| 28 | 47:00–48:30 | Close + CTA | back to AD 800 | L2 answered; Ep 02 loop opened | M/H | The central question is answered in two sentences. The CTA is specific (Cahokia, Chaco, the eve of 1492). |

**Mid-documentary slump (≈ 19–29 min):** it is adequately protected by Anzick (about 24:00) and Folsom 1927 (about 27:00). The real sag sits just after it: **the Ch 6 tail through the end of Ch 7 (≈ 27:30–32:00)**, plus a secondary dip in **Ch 11 (≈ 40:20–42:30)**. The fixes are R-11, R-13 and R-16, plus the CONSIDER items C-07, C-10 and C-12.

---

## Cold open check
- **Concrete historical image:** yes, in the first sentence (61 footprints in hardened lakeshore mud, White Sands, New Mexico) [C-024].
- **Stakes:** implicit by about 20–25 s ("the height of the last Ice Age"). Explicit at about 50 s ("If these dates hold, the human story of this land began long before the textbooks said").
- **Central question:** about 55 s. **Promise:** about 60 s ("we have to go back to the beginning"). The title card is at 1:20, inside the 1:30 target.
- **Honesty:** the date is framed as the team's, the critics are named in the same breath, and the "hairline crack" visual carries the open loop. **PASS. No changes.** The hook was G3-cleared verbatim; do not touch it in v3.
- **Series intro:** about 127 words (≈ 51–53 s). It is built on content, has the daily cadence last, and ends on the footprints. **PASS.**

## Chronological clarity issues
1. **Ch 6, L339 → L343: an unsignposted return from 1927 to the Ice Age.** The paragraph order is 12,800 ya → 1908/1926/1927 → "Meanwhile … 13,000–11,000 years ago" → 11,700 → 11,500. "Meanwhile" after a 1927 scene reads as 1927. Fix: R-11.
2. **Ch 8, L423, Puerto Rico has no date the viewer can place.** "Thousands of years before AD 800", "more than a thousand years earlier than scholars had thought" (earlier than what?), and burials "thousands of years old" give three vague spans in a chapter otherwise dated 3400–1100 BC. The ledger confirms no date (C-143 note: "c. 4000 BC" not confirmed), so none can be added. Fix: shorten the beat to its one claim and let the on-screen tag carry "date debated" (R-15).
3. **Ch 7, L365 → L367 → L371:** the human anchor is split by a periodization paragraph (R-13).
4. **Ch 3 opening, L195 vs L203:** the opening sentence describes a site on the Salmon River without naming it. Gault intervenes, then "The site in Idaho is Cooper's Ferry." This is a small delay in orientation (CONSIDER C-03).
5. **Name overload:**
   - **Ch 2–3:** 14 researchers named in about 8 minutes (Bennett, Bustos, Madsen, Oviatt, Holliday, Davis, Potter, Adovasio, Tankersley, Munson, Waters, Dillehay, Surovell, Jenkins). The audience analysis capped the whole film at about 10. Critics named because a claim is C-grade (Madsen, Oviatt, Potter, Tankersley, Munson, Surovell, Dillehay) must stay, because the G3 audit required those attributions (R12 and others). Names that do no attribution work can go: Bustos (R-07) and Jenkins (R-08).
   - **Ch 6, L339:** McJunkin, Figgins, Schwachheim and Brown are four new names in one paragraph, above the house limit of three (R-12).
6. **Two "floors" for the arrival date:** Ch 3 (L233) says "by a little over 14,000 years ago" (four states, including Oregon), while the Close (L595) says "by at least 14,500 years ago" (Idaho and Florida). Both are audited, tagged and correct for their site sets, but a viewer may hear a contradiction. CONSIDER only (C-11). Do not rewrite audited text without the fact-checker.
7. **Year/place anchors at chapter starts:** every chapter has one (Ch 1 26,000 ya Bering; Ch 2 23,000 ya White Sands; Ch 3 16,500–15,300 ya Idaho; Ch 4 15,000 ya corridor; Ch 5 13,000 ya Blackwater Draw; Ch 6 12,900 ya Northern Hemisphere; Ch 7 8,500 ya Columbia River; Ch 8 5,400 ya / 3400 BC Watson Brake; Ch 9 250 BC Moundsville; Ch 10 first centuries AD Newark; Ch 11 AD 550 Mesa Verde; Legacy 1780s Virginia). **PASS.** The Legacy flash-forward is signposted ("Let's leave AD 800 for a moment") and returns ("So, back to the riverbanks of AD 800"). **PASS.**

## Causes → events → consequences → significance gaps
| Chapter | Gap | Severity | Fix (no new facts) |
|---|---|---|---|
| Ch 7 Settling In | Events without consequences: Windover, Stallings pottery and the Arctic Small Tool tradition are each stated, and only L393 draws the meaning. The cause (post-glacial climate) is carried only by the Ch 6 closer. | Medium | Reorder per R-13. CONSIDER C-07 (cut the Arctic line) and C-12 (open the plants beat on the domestication significance). |
| Ch 8 First Monuments | Why non-farmers built mounds is only half-explained (communal/ritual, L431). Acceptable: the evidence does not settle it and the debate is named. | Low | None. |
| Ch 9 Adena | The shift to monuments centered on the dead is stated, not explained. "The Ohio Valley was becoming a ceremonial heartland" (L465) is an untagged abstraction (N3, left as transitional). | Low | None required. |
| Ch 11 Bow and Maize | The bow's spread is an event with no stated consequence. Significance is asserted ("the tools … of the next age were in place"), and the Close then says it again. | Medium | R-16 (cut the duplicate L529). The writer may check whether C-163/C-164/C-165 in the ledger already record a consequence of the bow and use it only if it is there. Do not add one otherwise. |
| Legacy | Explained, not asserted: the myth → its political use (Jackson, removal) → correction (Thomas 1894) → present practice (NAGPRA, UNESCO). | — | PASS. |

## Open loops & chapter re-hooks
| Loop / re-hook | Opened | Closed | Status |
|---|---|---|---|
| L1 How do you date a footprint, and can it be trusted? | Cold open L47 | Ch 2 L159–179; echoed in Legacy L577 | Closed honestly as an open debate ✓ |
| L2 Who, when, how, what did they build? (central) | Cold open L47; Intro L93–97 | When: Ch 3 L233. How: Ch 4 L255. Who: Ch 5 L303/L307, Ch 7 L371. What: Ch 8–10. Answer: Close L595 | Closed ✓ |
| L3 Why would later Americans deny that Native people built the mounds? | Ch 8 L439 | Legacy L549–567 | Closed ✓ |
| "We will come to that burial in Chapter 6" | Ch 1 L133 | Ch 6 L347 | Closed ✓ |
| Folsom find "in the next chapter" | Ch 5 L285 | Ch 6 L339 | Closed ✓ |
| "That argument will matter in the next chapter" (coastal route) | Ch 3 L203 | Ch 4 L247–255 | Closed ✓ |
| Grave Creek 1838 "We will come back to that" | Ch 9 L457 | Legacy L559 | Closed ✓ |
| Monte Verde age | Ch 3 L221 | Ch 3 L225 ("open question"); Legacy L577 | Honestly left open ✓ |
| Serpent Mound builder/date | Ch 9 L461 | Ch 9 L461–463 (disputed; "belongs to the next episode's story" if the later date is right) | Honestly left open ✓ |
| Ep 02 (Cahokia, Chaco, eve of 1492) | Close L591; CTA L603 | Next episode | Forward loop, correctly unpaid ✓ |

**Re-hooks (chapter openers and closers):** they are strong at Ch 1→2, 2→3, 3→4, 4→5, 5→6, 7→8, 8→9, 9→10 and 11→Legacy. They are weak in two places:
- **Ch 10→11:** "two quieter changes" undersells the chapter, and the Ch 11 opener (Mesa Verde settlement) gives no reason to watch until the bow line 15 s later (CONSIDER C-10).
- **Ch 6→7:** the closer is serviceable, but the Ch 7 opener's hook is interrupted by definitions (R-13).

No chapter ends on a question except Ch 3, which is appropriate there.

## AI-voice / style flags (quoted lines)
- **Banned phrases (CLAUDE.md §1 and the style guide): none found.** I searched for every listed phrase plus "remarkable/incredible/fascinating". "remarkable" (L329) reports the critics' argument, which is acceptable. "journeys" (L487) is literal travel, which is allowed.
- **Paragraph-opening template, Ch 2–3:** "In 2023 a team led by…" (L167), "In 2025 a team that included…" / "In 2026 another study…" (L171), "In Pennsylvania, James Adovasio…" (L207), "In March 2026, a team led by…" (L225), "In Oregon, at Paisley Caves… In 2008… In 2020…" (L229). There are not three identical openers in consecutive sentences, but the repeated "In <year/place>, <researcher> reported <date>" shape is what makes Ch 3 feel like a list. Covered by C-03 and, if needed, C-04 (vary or remove one or two openers using the existing words).
- **Triple hedge on one figure, Ch 5:** "according to one leading study" (L287), "by that leading estimate" (L307), "By that estimate" (L309). These are required hedges, but three in 70 seconds draw attention. R-10 keeps the first and cuts the restatements.
- **Rhetorical question-then-answer device:** used six times ("So how do you date a footprint?" L47; "Where does that leave the question?" L179; "which way did they come?" L235; "How long did Clovis last?" L287; "How long did it take?" L431; "Why does this history of rediscovery matter?" L577). It is never stacked beyond two, which is within the rule. CONSIDER C-13 (make L577 a statement).
- **Vague abstractions:** "This is the firm floor of the story." (L233, acceptable, it orients). "The Ohio Valley was becoming a ceremonial heartland." (L465). "The age itself had not yet begun." (L529, cut by R-16).
- **Meta narration:** "Its plans of earthworks are among the maps in this film." (L563, CONSIDER C-09).

## Ending check
- **Central question:** paid at L595 (descended from a population in or near Beringia; in places as far apart as Idaho and Florida by at least 14,500 years ago, perhaps much earlier; their descendants domesticated plants, made pottery and raised monuments). ✓
- **Title ("The First Peoples") and thumbnail ("23,000 YEARS?"):** the thumbnail's question is paid in Ch 2 and re-acknowledged at L577 and L595 ("perhaps much earlier") without overclaiming. ✓
- **Legacy explained, not asserted:** ✓ (see the table above).
- **CTA:** present and specific, and it matches the required pattern. ✓
- Optional: a visual callback to the White Sands print under L595 would close the film on its opening image. This is a storyboard note, not a narration change (C-14).

---

## Edit list
Priorities follow the retention-psychology skill. Seconds are narration only, at about 150 wpm (2.5 words/s); card or hold savings are noted separately. **No item adds a factual claim. Every replacement keeps its existing claim IDs.** Items that delete tagged sentences need only a diff check by the fact-checker (no new claims to verify).

| ID | Priority | Location | Problem | Fix | ± seconds |
|---|---|---|---|---|---|
| R-01 | **MUST-FIX** | Ch 3, L233 (claim audit N5) | The Texas date ("as much as 15,500") comes from C-037, which is missing, so the sentence does not trace fully. | Change the tag string to: "…Florida, Texas, Oregon and Idaho. **[C-033][C-036][C-037][C-038][C-041]**" Wording unchanged. | 0 |
| R-02 | **MUST-FIX** | Ch 3, L235 (N5) | Same omission. | "…which way did they come? **[C-033][C-036][C-037][C-038][C-053]**" Wording unchanged. | 0 |
| R-03 | **MUST-FIX** | Ch 2, L153 (N6) | "them" has no antecedent: the previous sentence is about seeds, pollen and mud. | "Here, layer upon layer of lakebed mud preserved **the footprints**. [C-024]" | +0.5 |
| R-04 | **MUST-FIX** | Script header, L12, and all section timestamps (N7) | The header states ≈ 7,070 words and ≈ 48:45 / 49:35. The validator count is 6,666. The overstated figure fed the storyboard's 50:20 and this audit's trim brief. The v1 section timestamps (L21–599) are also stale. | Replace L12 with the **recounted v3 figures** after the cuts below, in this form: "**Narration word count:** <n> (validator count) · **Est. runtime:** ≈ <n/150> of narration at 150 wpm (≈ <n/145> at 145 wpm); about 1:35–2:20 more with cards, pauses and music holds. Section timestamps are estimates; the video-editor re-times from `words.json`." For v2 as it stands, the values are 6,666 words / ≈ 44:25 / ≈ 46:00 / ≈ 46:00–48:20 with holds. Either recompute the section timestamps or label them "approximate (v1)". | 0 |
| R-05 | SHOULD-FIX | Intro, L89 (the paragraph beginning "Dates in this film come in two forms.") | A meta beat in the first leak zone (3:55–5:30). The on-screen card at L87 already says this, and L409 makes the switch explicitly and well ("In the calendar this film uses from here on…"). | Cut the narration paragraph; keep the on-screen text card at L87 as a 4 s hold. | −15 |
| R-06 | SHOULD-FIX | Intro, L97, second sentence ("We will follow them from the ice … around AD 800.") | A roadmap list that repeats the series intro ("first arrivals to around AD 800") while the L95 timeline graphic shows the chapter ticks. | Keep the first sentence (it restates L2). Cut the second. L99 ("To see where it begins…") follows cleanly. | −19 |
| R-07 | SHOULD-FIX | Ch 2, L157 | Restates the cold open almost verbatim (61 prints, eight layers, 16 people, teenagers and children) about 9 minutes later, at the moment the payoff should start. It also adds a non-essential name. | Replace the three sentences with: "**These are the prints from the opening. In 2021 a team that included the researcher Bennett reported them and dated them to between about 23,000 and 21,000 years ago. [C-024][C-022]**" (drops Bustos and the restated counts; IDs kept). | −10 |
| R-08 | SHOULD-FIX | Ch 3, L229 | A name that does no attribution work (one of 14 researchers in two chapters). | Cut ", excavated by Dennis Jenkins," → "In Oregon, at Paisley Caves, the evidence is more personal: fossilized human feces." | −2 |
| R-09 | SHOULD-FIX | Ch 4, L263 | A recap paragraph. The coast-favored and drowned-shoreline point was just made at L255, and the corridor-timing point at L247. | Merge to: "**So the coastal route is favored, and its earliest camps are probably drowned: the shore they may have followed now lies beneath an ocean that has risen about 400 feet since the height of the Ice Age. [C-005][C-055] The old corridor-and-Clovis model failed for a different reason: by the time the corridor could support travelers, people were already south of the ice. [C-053][C-179]**" (cuts "That is one reason the first Americans are so hard to find" and the one-word "timing."; the R18 middle sentence is kept). | −6 |
| R-10 | SHOULD-FIX | Ch 5, L307 first sentence and L309 first sentence | "Few centuries" is said for the fourth time in about 4 minutes (L267, L287, L307, L309), each time with a hedge. | (a) Cut "Within a few centuries, by that leading estimate, one technology spread across much of the continent. [C-059][C-060]" and start L307 at "**One child's genome joined the deep past to the present…** [C-064]" (drop the leading "And"). (b) Cut "By that estimate, Clovis lasted only a few centuries." and start L309: "**The end of Clovis coincides with the end of the mammoths and mastodons, and that coincidence feeds a long-running argument in American archaeology. [C-059][C-061][C-075]**" The hedge stays at L287. | −10 |
| R-11 | SHOULD-FIX | Ch 6, L343 | "Meanwhile" follows a 1927 scene, so the jump back to 13,000–11,000 years ago is not signposted. | Begin L343: "**Back in the Ice Age, rising seas drowned the land bridge**, sometime between about 13,000 and 11,000 years ago…" (replaces "Meanwhile,"). Timeline: slide the ribbon back from 1927 on this line. | +1 |
| R-12 | SHOULD-FIX | Ch 6, L339 | Four new names in one paragraph (McJunkin, Figgins, Schwachheim, Brown). | Cut ", under its director Jesse Figgins," → "From 1926 the Denver museum excavated the site. [C-082]". Cut ", among them the paleontologist Barnum Brown," → "…and leading scientists came to see it for themselves. [C-083]" McJunkin and Schwachheim stay (the distinction between who noticed the bones and who found the point matters, per C-184). | −4 |
| R-13 | SHOULD-FIX | Ch 7, L365 / L367 / L371 | The human anchor is set up (L365) and then interrupted by a periods-and-atlatl definition (L367) before its payoff (L371). | Reorder to L365 → L371 → L367 → Windover (L377). No wording change. L367 then bridges from one man to "the long age that followed". | 0 |
| R-14 | SHOULD-FIX | Ch 8, L415 third sentence; L439 first two sentences | The point is made three times: "Watson Brake shows that farming … was not required" / "first monumental earthworks were built by people who did not farm" / "Poverty Point breaks the old rule that farming comes first". The L439 recap also delays the L3 hook. | Cut "North America's first monumental earthworks were built by people who did not farm. [C-107]" (L415; C-107 stays on the previous sentence). Cut "So across these centuries … all appear. [C-104][C-114][C-160] Poverty Point breaks the old rule that farming comes first. [C-107][C-186]" so L439 opens directly on the R28 sentence ("Nearly three thousand years after…"). | −16 |
| R-15 | SHOULD-FIX | Ch 8, L423 third sentence (Ortiz) | Orientation: a third undatable span ("thousands of years old, though published dates for them differ") in a chapter dated 3400–1100 BC. The ledger confirms no date (C-143/C-144), so the fix is to shorten, not to date. | Cut "The oldest known human burials on the island, at the Ortiz site in Cabo Rojo, … differ. [C-144]". Keep the two C-143 sentences and the "date debated" tag on the Puerto Rico inset. Storyboard: drop the Cabo Rojo pin. | −11 |
| R-16 | SHOULD-FIX | Ch 11, L529 | Duplicates the Close (L591), which re-states the bow, pithouse villages and minor maize six minutes later after the Legacy jump. "The age itself had not yet begun" is vague. | Cut L529. L531 ("Those villages, mounds and earthworks would stand for centuries…") becomes the chapter's closer and bridge. | −11 |
| C-01 | CONSIDER | Intro, L77 last sentence | "Pleistocene" is defined but never used again. Ch 6 L343 restates the 11,700 date via C-002 and names the Holocene. | Cut "Much of the early story takes place in the Pleistocene … 11,700 years ago. [C-001]". | −9 |
| C-02 | CONSIDER | Ch 2, L163 | Journal names slow the objection beat (storyboard trim note 2). | "…Among them were Madsen and colleagues, and Oviatt and colleagues. [C-025]" (critics stay named; journals dropped). | −5 |
| C-03 | CONSIDER | Ch 3, L195 / L203 | The opening site is described but not named for about 40 s. | L195: "…at **Cooper's Ferry**, on the lower Salmon River in Idaho, people began returning…" [C-033]. L203: "The site in Idaho is Cooper's Ferry. In 2019…" → "**There, in 2019,** Loren Davis and colleagues reported…" | −1 |
| C-04 | CONSIDER (render > 48:00) | Ch 3, L207 (Meadowcroft) | The seventh site in one chapter, debated, and it adds three names. | Cut the whole paragraph [C-046][C-047] and its map pin. The critics must not be cut while the site stays (R12 requires them), so it is all or nothing. | −20 |
| C-05 | CONSIDER (render > 48:00) | Ch 3, L225 | Second rebuttal quote; Dillehay's rebuttal already balances Surovell. | Cut "Michael Waters, the excavator of the Friedkin site, called the new study 'egregiously poor geological work,' in the same report. [C-050][Q-07]". Keep Surovell's reply. | −8 (+ about 5 s card) |
| C-06 | CONSIDER (render > 48:00) | Ch 5, L291 (Lehner sentence) | The San Pedro trio reads as a list (storyboard trim note 3). | Cut "At the Lehner site, excavated in 1955 and 1956, … two hearths. [C-069]". | −11 |
| C-07 | CONSIDER (render > 48:00) | Ch 7, L389 | Arctic Small Tool tradition: no stakes and no human anchor, in the softest stretch. Alaska is already covered (Ch 1, Ch 6). | Cut L389 and the matching M7 arrow. | −14 |
| C-08 | CONSIDER | Ch 7, L371 | "He was found on July 28, 1996, on the riverbank at Kennewick, Washington." repeats L365 ("found in 1996") in a paragraph with four other dates. | Cut that sentence ([C-088] stays on L365). | −5 |
| C-09 | CONSIDER | Legacy, L563 | Meta line. | Cut "Its plans of earthworks are among the maps in this film." | −4 |
| C-10 | CONSIDER | Ch 10 closer L497 / Ch 11 opener L509 | A weak re-hook. | Opener: "Around AD 550, the first Ancestral Puebloans settled at Mesa Verde, living in villages of pithouses, **in the centuries when the bow was replacing the spear-thrower. [C-168][C-164]**" (the hooks.md wording; both tagged facts already in Ch 11). The writer then trims the duplicate idea from L511 using its existing words. | 0 |
| C-11 | CONSIDER | Ch 3 L233 vs Close L595 | Two different "floors" (a little over 14,000 / at least 14,500). Both are correct for their site sets. | No narration change without the fact-checker. Optionally make the Close's map caption list "Idaho · Florida" so the screen shows why the figure differs. | 0 |
| C-12 | CONSIDER | Ch 7 | No open question carries 30:00–32:00. | Without new facts, move L393's second sentence ("…one of the few places on Earth where people domesticated plants on their own. [C-110]") up to open the plants beat (before L381) as the stakes. Keep L393's first sentence as the wrap. | 0 |
| C-13 | CONSIDER | Legacy, L577 | The sixth question-then-answer device. | "**This history of rediscovery matters for three reasons.** First, …" | 0 |
| C-14 | CONSIDER | Close, under L595 (storyboard) | No visual callback to the opening image. | Video-editor/storyboard: dissolve to the White Sands print photograph on "perhaps much earlier". | 0 |
| C-15 | CONSIDER (render > 48:00) | Legacy, L573 | Repeats three reburials already told (Ch 4, 5, 7) inside a six-date list. | Cut "The Anzick child was reburied in 2014, … each time with Native nations taking part. [C-066][C-093][C-056][C-190]". | −12 |

### Runtime totals
| Package | Narration change | Projected film runtime (145 wpm / 150 wpm, incl. about 1:35–2:20 holds) |
|---|---|---|
| v2 as is | — | ≈ 47:35–48:20 / ≈ 46:00–46:45 |
| MUST-FIX + SHOULD-FIX (R-01–R-16) | ≈ −100 s (≈ −240 words → about 6,425 words) | **≈ 45:55–46:40 / ≈ 44:20–45:05** |
| + the "render > 48:00" CONSIDER cuts (C-04–C-07, C-15) | ≈ −65 s more (plus about 5 s of card) | ≈ 44:50–45:35 / ≈ 43:15–44:00 |
| + all other CONSIDER cuts (C-01, C-02, C-03, C-08, C-09) | ≈ −24 s more | ≈ 44:25–45:10 / ≈ 42:50–43:35 |

Word count after the recommended package stays above 6,000 (≈ 6,425). Required elements are untouched (cold open, title card, series intro ≈ 51–53 s, next-episode CTA).

### Notes for the writer and downstream agents
- v3 should change only the items above. The hook text, the series intro, the CTA and every audited replacement sentence not named here stay verbatim.
- Storyboard adjustments after v3: drop the Cabo Rojo pin (R-15); drop the Meadowcroft pin if C-04 is used; and drop the Arctic arrow if C-07 is used. Keep the L87 dating card as a 4 s hold (R-05).
- The fact-checker should run a diff check on v3. No new claims are introduced. If the corresponding cuts are taken, C-001 (C-01), C-046 and C-047 (C-04), C-069 (C-06) and C-144 (R-15) leave the narration and should move to "Not used".
