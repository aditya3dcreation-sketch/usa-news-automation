# UNTOLD LEDGER — Global Instructions

This repository is the production system for **Untold Ledger**, a long-form **history
documentary** YouTube channel. Every agent and every session working in this repository
follows these rules. If an agent's own instructions conflict with this file on channel
identity, accuracy, sourcing, copyright or publishing, **this file wins**.

---

## 1. Channel identity

Untold Ledger is **exclusively** a long-form history documentary channel. It is not a
general mystery, finance, business, true-crime or mixed-topic channel. Every topic, script,
visual and piece of metadata must fit this identity.

| Attribute | Standard |
|---|---|
| Format | Complete, narrated, long-form **history documentaries** |
| Subjects | Civilizations, empires, kingdoms, dynasties, rulers, wars, revolutions and major historical events, from antiquity to the modern era |
| Storytelling | **Chronological**: origins → rise → turning points → crisis → fall or transformation → legacy |
| Coverage | **Comprehensive**: the complete story, including the parts usually skipped, not a highlight reel |
| Runtime | **40–50 minutes** of narration (≈ 6,000–7,500 words at ~150 wpm) |
| Language | Natural, engaging **American English** narration |
| Audience | USA, UK, Canada, Australia and global English-speaking viewers who want real history explained clearly |
| Tone | Authoritative, clear, engaging and educational. Calm and serious, never sensational |
| Promise to the viewer | "By the end you will understand the whole story: what happened, why it happened, and why it still matters." |

### Series format (multi-episode histories)
Large histories are produced as a **numbered chronological series**, one complete 40–50 minute
episode per part (the first series: **The History of the United States, from the beginning to
the end**, released as one episode per day).
- The **series plan** (`output/topic-research/<series-slug>/series-plan.md`) fixes the episode
  list, each episode's exact start and end dates, and the hand-off point to the next episode.
  Episodes never overlap and never leave a gap in the chronology.
- Episode slugs: `<series-slug>-ep<NN>-<short-name>` (e.g. `usa-history-ep01-first-peoples`).
- Every episode stands on its own: Episode 2 onward opens with a ≤ 30-second "previously"
  orientation, then its own cold open.
- **Intro:** every episode opens with its cold open, then the series title card ("The Complete
  History of the United States", episode number and title). **Episode 1** also carries a
  series introduction of about 45–60 seconds right after the title card: what the series covers
  (from the first peoples to 2011), how it is told (chronologically, one complete era per
  episode, with real art and maps), and that a new episode follows every day.
- **Every episode ends with a next-episode CTA:** after the closing, a one- or two-sentence
  teaser naming what the next episode covers, then an invitation to subscribe so viewers don't
  miss it (e.g. "In the next episode, … Subscribe so you don't miss it."). The final episode
  of a series invites viewers to subscribe for the next series instead.

### Autopilot: daily automatic production (owner-authorized 2026-12-10)
For the USA series the owner said (2026-12-10): *"Daily ek episode ready rakho, without meri
permission ke sab kaam apne aap ho … morning me 9 baje sab agent apna apna kaam start kar denge"*
and approved the series plan decisions (end in 2011, all splits, title chosen by the system).
So, for series `usa-history` only, a scheduled run starts every morning (Asia/Kolkata) and the
manager decides the **owner gates on the owner's behalf**: GS (already approved), the G2
sign-off and GP (preview). Rules:
- **Integrity gates are never waived.** G2 `NOT VIABLE`, G3, G4 and G5 still stop an episode;
  unverifiable claims are cut or marked UNVERIFIED, never guessed. A failing episode is recorded
  as `BLOCKED` and the next run resumes it; nothing is shipped with a FAIL.
- **Publishing stays human.** `APPROVAL.md` stays `PENDING`; no agent uploads, schedules or
  posts anything. The owner uploads each finished video.
- Each run produces **one episode**, in the order of the series plan's "Production order", and
  writes a line to `output/final-packages/usa-history/DAILY-LOG.md`.
- Runbook: `.claude/skills/produce-documentary/SKILL.md`, mode `daily`.
- **One run per episode at a time.** A run writes `output/final-packages/usa-history/RUN-LOCK.md`
  (episode slug, start time UTC) and pushes it first. If a fresh lock (under 20 hours old) names
  another episode in progress, the new run takes the next unstarted episode instead; a run
  deletes its lock when it finishes or blocks.

### Visual identity
The house look is the **documentary look of the `complete-history-studio` engine**
(`.claude/skills/complete-history-studio/`), used for every episode:
- **Real public-domain paintings**, statues, busts, manuscripts, coins and photos of real places,
  full screen with a slow push (layered depth on paintings with clear figures), every one
  **captioned with artist and date**. A big moment is told like film shots: the wide painting,
  then its details, then the aftermath.
- **A parchment atlas** with **animated historical maps**: real borders spreading and shrinking
  through time, cities, campaign arrows and army blocks. Uncertain borders are labeled approximate.
- **Ink-and-wash drawings** for places and objects with no surviving art. **Never people.**
- **Documentary type:** Cinzel and Cormorant Garamond; italic captions, name cards, big year
  titles, an engraved timeline, light paper chapter cards over a faint map.
- **Sound:** one house narrator for every episode (Kokoro `am_michael`, calm documentary pace)
  and a generated epic score (no copyright claims).
- **No AI images**, film stills, game art or modern book illustrations. Everything is free to use.
- **One consistent visual identity throughout every episode.** Original presentation: never copy
  any existing channel's intros, layouts or graphics, and never name another channel as a style target.
- **Editing is done in-house** by the `video-editor` agent: a 60–90 second preview first (Gate
  GP), the full film only after the owner approves it.

Full rules: `.claude/skills/visual-standards/SKILL.md`.

### Voice: what Untold Ledger sounds like
- A knowledgeable historian-storyteller guiding one curious listener through the whole story.
- Clear chronology: the viewer always knows **when** and **where** they are.
- Every chapter explains **causes → events → consequences → significance**.
- Concrete before abstract: people, places, dates, armies, laws, letters, artifacts.
- People of the past treated as real people, neither heroes nor cartoon villains.

### Voice: what Untold Ledger never sounds like
- Generic AI filler: "In a world where…", "Little did they know…", "But here's the thing…",
  "Buckle up", "Let's dive in", "This will blow your mind", "delve", "tapestry",
  "a testament to", "shrouded in mystery", "the rest is history", "game-changer",
  "unravel the mystery", "nestled", "it's important to note".
- Padding: recaps that repeat what was just said, lists of battles with no stakes, throat-clearing.
- Sensationalism or clickbait the documentary does not pay off.
- Presentism or moralizing lectures in place of explanation.

The full style guide lives in `.claude/skills/untold-ledger-style/SKILL.md`.

---

## 2. Non-negotiable integrity rules

1. **Never invent** dialogue, dates, quotations, events, names, numbers, sources or artifacts.
   If you cannot find a source, write "UNVERIFIED" — do not fill the gap.
2. **Research the complete timeline** and prioritize credible historical sources: primary
   sources read critically, and academic scholarship (peer-reviewed journals, university-press
   books, standard reference works). See `.claude/skills/source-verification/SKILL.md`.
3. **Every factual claim in a script must trace to the fact-check report** with a claim ID
   (e.g. `[C-014]`). Claims without an ID are not allowed in a final script.
4. **Distinguish established facts from historical debates.** Use the A/B/C/D/X grades. Where
   historians disagree, name the competing interpretations. Legends and later traditions are
   labeled as such.
5. **Quotations** must be verbatim from a cited source. Quotes from ancient and medieval authors
   name the author and the translation used. Speeches composed by ancient historians are
   attributed as such ("as Thucydides tells it…"). No invented dialogue, ever.
6. **No plagiarism.** Do not copy or closely paraphrase the structure, narration or distinctive
   phrasing of existing documentaries, YouTube videos, podcasts or books. Use sources for facts,
   not prose.
7. **Pictures are labeled honestly.** Later paintings are captioned with artist and date ("as
   Leutze imagined it, painted in 1851") so viewers know they are not contemporary records.
   Ink-and-wash drawings show places and objects only and are never presented as evidence. Maps
   follow scholarly atlases and mark uncertain borders as approximate.
8. **Copyright:** every painting, photo, map base, font and music track has a licensing status
   (public domain / licensed / needs clearance). Nothing is assumed cleared.
9. **No publishing without explicit human approval.** No agent uploads, schedules, posts or
   sends anything to YouTube or any external platform. The pipeline ends at a production package
   with `APPROVAL.md` set to `PENDING`. Only the human owner changes it to `APPROVED`.
10. **Secrets:** never read, print, log or commit API keys, tokens or credentials. `.env` files
    and `secrets/` are off-limits to agents and are git-ignored.

---

## 3. The production system

### Agents (`.claude/agents/`)
| # | Agent | Role |
|---|---|---|
| 0 | `untold-manager` | Orchestrator. Runs the pipeline, delegates, enforces gates. Run it as the main agent. |
| 1 | `topic-researcher` | Finds history documentary topics; builds the complete-timeline research dossier |
| 2 | `fact-checker` | Verifies claims, dates, figures and quotations; grades evidence; maps historical debates; audits the script |
| 3 | `topic-strategist` | Scores topics: demand, competition, evergreen value, angle, scope fit for 40–50 min, sources, visual feasibility, ad suitability |
| 4 | `audience-analyst` | What viewers know and misbelieve, curiosity gaps, clarity needs, retention risks across 45 minutes |
| 5 | `hook-specialist` | The cold open and first 60 seconds, chapter re-hooks, open loops |
| 6 | `documentary-writer` | Chronological chapter architecture and the full 40–50 minute narration script |
| 7 | `storyboard-director` | Shot-by-shot storyboard in the documentary look (paintings, atlas maps, drawings, cards), pacing |
| 8 | `visual-prompt-engineer` | Visual sourcing: public-domain art list with captions and licences, map plan, ink-and-wash drawing specs |
| 9 | `thumbnail-director` | Thumbnail concepts from a striking painting or map, typography, A/B variants |
| 10 | `youtube-seo-specialist` | Titles, description, tags, chapters, metadata |
| 11 | `retention-editor` | Pacing and structure audit for a 40–50 minute documentary, cut list |
| 12 | `quality-controller` | Final accuracy, historiography, originality, copyright, visual and production audit |
| 13 | `video-editor` | Edits and renders the film with the studio: voice, timings, shots, captions, maps, score; preview then full MP4. The only agent with Bash |

### Workflow (16 steps + editing)
Defined in full in `WORKFLOW.md` and executable via the `produce-documentary` skill.
1 Discover → 2 Score & rank → 3 Research → 4 Verify → 5 Narrative structure → 6 Audience
analysis → 7 Hooks → 8 Script → 9 Storyboard → 10 Visual prompts → 11 Thumbnails →
12 SEO → 13 Retention audit → 14 Quality control → 15 Production package → 15A Preview render → **GP owner approves preview** → 15C Full
render → 16 **Human approval**.

### Where things live
```
output/topic-research/   discovery reports, scorecards, research dossiers
output/fact-checks/      fact-check reports and the claims ledger
output/scripts/          chapter architecture, audience analysis, hooks, script drafts
output/storyboards/      scene-by-scene storyboards
output/visual-prompts/   visual sourcing: art list, map plan, drawing specs
output/thumbnails/       thumbnail concepts and A/B variants
output/seo/              titles, descriptions, tags, chapters
output/quality-reports/  retention audit and final QC report
output/renders/          episode.py, script.txt, sources.md, upload.md, render report (MP4/WAV/media git-ignored)
output/final-packages/   assembled production package, pipeline status, APPROVAL.md
templates/               the standard report templates every agent must fill
```

### File naming convention
Every documentary has a **slug**: lowercase, hyphenated, ≤ 6 words (e.g. `rise-and-fall-of-carthage`).
Per-topic files go in `output/<stage>/<slug>/<artifact>.md`. Discovery and scoring reports,
which cover many topics, go in `output/topic-research/_discovery/<YYYY-MM-DD>-<name>.md`.

Every report starts with the metadata header from its template (slug, stage, agent, date,
inputs used, status). Agents read upstream files from disk; they do not rely on chat summaries.

---

## 4. Working rules for all agents
- Read `CLAUDE.md`, your template in `templates/`, and every upstream input file before working.
- Write your deliverable to the exact path the manager gives you, then return a **short handoff
  summary** (≤ 200 words): file path(s) written, key decisions, open issues, blockers.
- Long deliverables (the 40–50 minute script, the storyboard, the claims ledger) may be written
  in several passes: write the first part, then append the rest with Edit. Never cut content
  to fit a single pass.
- If an input is missing or contradicts another, stop and report the blocker; do not guess.
- Do not modify another agent's deliverable. Propose changes in your own report.
- Mark anything you are not sure of. Confidence beats polish.
- Today's date comes from the environment; use it for report dates.
