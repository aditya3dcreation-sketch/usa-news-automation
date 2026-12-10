# Untold Ledger — Production Workflow Contract

This is the stage-by-stage contract the `untold-manager` enforces for Untold Ledger's
**long-form history documentaries** (complete, chronological, 40–50 minutes, told with captioned
public-domain paintings, a parchment atlas with moving borders and ink-and-wash drawings). Each stage lists its
owner, inputs, output, template and **acceptance criteria**. A stage is `DONE` only when the
output file exists on disk and meets every criterion.

```
 1 Discover ──► 2 Score ──► [G1 topic choice] ──► 3 Research ──► 4 Verify ──► [G2]
                                                                    │
                         ┌──────────────────────────────────────────┘
                         ▼
          ┌── 5 Chapter architecture ──────┐
          │            ∥ parallel           ├──► 7 Hooks ──► 8 Script ──► 8b Claim audit [G3]
          └── 6 Audience analysis ─────────┘                                   │
                                                                               ▼
                                   ┌── 10 Visual prompts ──┐
               9 Storyboard ──────►├── 11 Thumbnails  ∥    ├──► 13 Retention audit [G4]
                                   └── 12 SEO metadata ────┘        │  (≤ 2 revision loops:
                                                                    │   writer → claim audit)
                                                                    ▼
                                   14 Final QC [G5] ──► 15 Package ──► 15A Preview render ──► [GP] ──► 15C Full render
                                                                                   │
                                                                                   ▼
                                                                      16 HUMAN APPROVAL [G6]
```

Slug rule: lowercase, hyphenated, ≤ 6 words (e.g. `rise-and-fall-of-carthage`). Per-topic files:
`output/<stage-dir>/<slug>/…`. Multi-part series add the part: `byzantium-part-1`.

**Gate G0 (every step 1–3): channel fit.** Only history documentaries on civilizations, empires,
kingdoms, rulers, wars, revolutions or historical events. Off-identity topics are refused.

---

### Series mode (Steps S1–S2, before Step 3 of each episode)
Used when the owner commissions a multi-episode history (e.g. the History of the United States).
- **S1 Series plan** — topic-researcher (Mode C) · `templates/series-plan.md` →
  `output/topic-research/<series-slug>/series-plan.md`. Accept: scope with cited periodization;
  consecutive episodes with exact start/end dates, no overlaps or gaps; per-episode arc,
  debates and next-episode teaser.
- **S2 Scope review** — topic-strategist reviews every episode (OK / SPLIT / MERGE).
- **Gate GS:** the owner approves the series plan. Then each episode runs Steps 3–16 with its
  own slug (`<series-slug>-epNN-<name>`), in order. Every episode's brief includes the series
  plan path, its boundaries, the previous episode's ending, and the next-episode teaser.
- Steps 1–2 are `SKIPPED — series episode` for each episode.

### Step 1 — Discover topics
- **Owner:** topic-researcher (Mode A) · **Template:** `templates/topic-discovery.md`
- **Output:** `output/topic-research/_discovery/<date>-discovery.md`
- **Accept when:** ≥ 12 history candidates considered (civilizations, empires, kingdoms, rulers,
  wars, revolutions, historical events); each kept candidate has a period, a 5–8 beat chronological
  arc that fits 40–50 min (or a multi-part split), ≥ 2 scholarly sources with URLs, visual
  availability and saturation noted; dropped candidates listed with reasons.

### Step 2 — Score and rank
- **Owner:** topic-strategist · **Template:** `templates/topic-scorecard.md`
- **Input:** Step 1 report · **Output:** `output/topic-research/_discovery/<date>-scorecard.md`
- **Accept when:** channel fit confirmed; every candidate scored on all 8 criteria with arithmetic
  shown; no invented volumes/CPMs; top 3 with scope and angle; kill list.
- **Gate G1:** owner picks the topic (or pre-selected / "auto-select" → manager takes rank 1).
  Manager creates `output/final-packages/<slug>/PIPELINE-STATUS.md`.

### Step 3 — Research the complete timeline
- **Owner:** topic-researcher (Mode B) · **Template:** `templates/research-dossier.md`
- **Output:** `output/topic-research/<slug>/research-dossier.md`
- **Accept when:** scope; complete chronology grouped by period; context; cast with dates;
  causes → events → consequences for each turning point; numbers with ancient claims vs. modern
  estimates; primary-source quotations with translation and passage; historiography and
  debates; legends vs. history; maps needed with atlas sources; visual leads with licence
  status; legacy; open questions; full source list dominated by scholarship and primary sources.

### Step 4 — Verify claims and sources
- **Owner:** fact-checker (Mode A) · **Template:** `templates/fact-check-report.md`
- **Input:** dossier · **Output:** `output/fact-checks/<slug>/fact-check-report.md`
- **Accept when:** claims ledger with IDs and A–X grades covering the whole timeline; sources
  the checker opened; chronology check; debates map; legends register; quote verification
  against named translations; numbers (claims vs. estimates); may-say / must-not-say; verdict.
- **Gate G2:** `NOT VIABLE` → stop. Core premise below grade B → owner sign-off needed.

### Step 5 — Chapter architecture  *(parallel with 6)*
- **Owner:** documentary-writer (Mode A) · **Template:** `templates/story-architecture.md`
- **Inputs:** dossier, fact-check · **Output:** `output/scripts/<slug>/story-architecture.md`
- **Accept when:** scope; one-sentence angle; central question and answer; strictly
  chronological plan of cold open + introduction + 8–12 chapters + legacy chapter totaling
  40–50 min / 6,000–7,500 words; causes, events, consequences and significance plus claim IDs
  per chapter; map/timeline anchors; debate placement; originality statement.

### Step 6 — Audience analysis  *(parallel with 5)*
- **Owner:** audience-analyst · **Template:** `templates/audience-analysis.md`
- **Inputs:** dossier, fact-check · **Output:** `output/scripts/<slug>/audience-analysis.md`
- **Accept when:** personas; popular beliefs vs. scholarship (with claim IDs); 8–12 ranked
  curiosity gaps mapped to chapters; clarity needs (names, places, dates, terms); emotional arc
  by chapter; human anchors; retention-risk forecast; sensitivity / do-not list.

### Step 7 — Design opening hooks
- **Owner:** hook-specialist · **Template:** `templates/hooks.md`
- **Inputs:** story architecture, audience analysis, fact-check · **Output:** `output/scripts/<slug>/hooks.md`
- **Accept when:** 4 cold opens using different frameworks, 120–160 words, claim IDs on facts,
  scored; recommendation; open-loop plan across 40–50 min; a re-hook line per chapter; alignment note.

### Step 8 — Write the documentary script
- **Owner:** documentary-writer (Mode B) · **Template:** `templates/script.md`
- **Inputs:** steps 4–7 · **Output:** `output/scripts/<slug>/script-v1.md`
- **Accept when:** a complete chronological narrative of **6,000–7,500 narration words**
  (40–50 min) with no padding; `CHAPTER N — Title (years)` headings with timestamps; every
  chapter anchors year/place and covers causes, events, consequences and significance; claim
  IDs on every factual sentence; debates and legends framed correctly; no invented dialogue;
  production notes in brackets; sources list; ends with a `## NEXT EPISODE & CALL TO ACTION`
  section (next-episode teaser + subscribe). Series episodes 2+ open with a ≤ 75-word "previously".

### Step 8b — Script claim audit  *(Gate G3)*
- **Owner:** fact-checker (Mode B) · **Template:** `templates/script-claim-audit.md`
- **Output:** `output/fact-checks/<slug>/script-claim-audit.md` (`-v2`, `-v3` for revisions)
- **Gate G3:** `CHANGES REQUIRED` → writer revises (`script-v2.md`) → re-audit. Must be
  `CLEARED` before Step 9.

### Step 9 — Storyboard and scene breakdown
- **Owner:** storyboard-director · **Template:** `templates/storyboard.md`
- **Input:** latest cleared script, dossier · **Output:** `output/storyboards/<slug>/storyboard.md`
- **Accept when:** every narration segment covered by a numbered scene (`C03-S014`); visual
  type on every scene (PAINTING / ARTIFACT / MAP / DRAWING / TIMELINE / STATEMENT / TITLE CARD);
  maps with region, year, borders and atlas source; paintings captioned with artist and year;
  name cards for people; asset list with licence status; pacing per chapter.

### Steps 10, 11, 12 — run in parallel
- **10 Visual prompts** — visual-prompt-engineer · `templates/visual-prompts.md` →
  `output/visual-prompts/<slug>/visual-prompts.md`. Accept: documentary look summary; an art sourcing
  list (Wikimedia Commons search terms or file names, crops, caption with artist and date, licence)
  for every PAINTING / ARTIFACT scene; a map plan (box, year keys, state names, cities, arrows)
  for every MAP scene; a spec for every ink-and-wash DRAWING (places and objects only);
  period-accuracy flags; compliance check (no AI images, no people drawn).
- **11 Thumbnails** — thumbnail-director · `templates/thumbnail-concepts.md` →
  `output/thumbnails/<slug>/thumbnail-concepts.md`. Accept: 3 concepts built from a striking
  public-domain painting or the atlas map, hex colors, ≤ 4-word text, prompts, mobile legibility, A/B plan, compliance check.
- **12 SEO** — youtube-seo-specialist · `templates/seo-metadata.md` →
  `output/seo/<slug>/seo-metadata.md`. Accept: 8 titles (top 3); description with sources &
  further reading, image credits and the borders credit; one chapter per script chapter from 0:00;
  tags < 500 chars; upload checklist.
- After all three, the manager checks the title ↔ thumbnail ↔ hook alignment.

### Step 13 — Retention and storytelling audit  *(Gate G4)*
- Also checks the narration genuinely supports 40–50 minutes without padding.
- **Owner:** retention-editor · **Template:** `templates/retention-audit.md`
- **Inputs:** latest script, hooks, audience analysis, storyboard ·
  **Output:** `output/quality-reports/<slug>/retention-audit.md`
- **Gate G4:** any MUST-FIX → writer produces next script version with change log →
  fact-checker re-audits → (if narration changed materially) storyboard-director updates the
  affected scenes. Max 2 loops; remaining items escalate to the owner.

### Step 14 — Final quality control  *(Gate G5)*
- **Owner:** quality-controller · **Template:** `templates/qc-report.md`
- **Output:** `output/quality-reports/<slug>/qc-report.md`
- **Accept when:** every checklist item marked; ≥ 8 independent spot-checks; verdict.
- **Gate G5:** `FAIL` → return to the named stages.

### Step 15 — Prepare production package
- **Owner:** untold-manager · **Templates:** `templates/production-package.md`, `templates/approval.md`
- **Outputs:** `output/final-packages/<slug>/production-package.md`, `APPROVAL.md` (Status: PENDING)

### Step 15A — Edit and render the preview
- **Owner:** video-editor (runs `.claude/skills/complete-history-studio/`)
- **Inputs:** latest cleared script, storyboard, visual sourcing list, fact-check report, SEO
- **Output:** `output/renders/<slug>/` (`episode.py`, `script.txt`, `words.json`, `sources.md`,
  `render-report.md`, preview MP4)
- **Accept when:** narration identical to the approved script (claim IDs and headings removed
  only); house narrator voice; runtime estimate 40–50 min; 60–90 s preview showing the atlas with
  moving borders, captioned art, an ink-and-wash drawing and a chapter card; every art item has
  a free licence and credit; stills checked.
- **Gate GP:** the owner watches the preview. Notes go back to the video-editor (or the writer
  if words must change). Nothing more is rendered until the owner approves.

### Step 15C — Full render
- **Owner:** video-editor · **Output:** final MP4 (git-ignored), completed `upload.md` and
  `render-report.md`, MP4 path added to the production package.
- **Accept when:** runtime 40–50 min; -14 LUFS, voice leads; frames checked at every chapter card
  and map change; the episode ends with the next-episode teaser and subscribe line.

### Step 16 — Human approval  *(Gate G6)*
- **Owner:** the channel owner. The system stops here. No agent publishes, uploads or schedules.
