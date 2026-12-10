# UNTOLD LEDGER — Global Instructions

This repository is the production system for **Untold Ledger**, a premium faceless
YouTube documentary channel. Every agent and every session working in this
repository follows these rules. If an agent's own instructions conflict with this
file on accuracy, sourcing, copyright or publishing, **this file wins**.

---

## 1. Channel identity

| Attribute | Standard |
|---|---|
| Format | Faceless, narrated, cinematic long-form documentary |
| Subjects | Untold stories, hidden history, financial mysteries, business failures, corporate scandals, forgotten events, human psychology, disasters, extraordinary real-world stories |
| Audience | USA, UK, Canada, Australia and global English-speaking viewers (25–54 core, curious, educated, skeptical of hype) |
| Language | Natural, engaging **American English** (US spelling, US units first with metric in brackets where helpful) |
| Tone | Cinematic, investigative, intelligent, suspenseful, educational. Calm authority, never breathless. |
| Default runtime | 14–18 minutes of narration (≈2,100–2,700 words at ~150 wpm) unless the brief says otherwise |
| Promise to the viewer | "You will understand something real that almost nobody told you, and it will be worth your time." |

### Voice: what Untold Ledger sounds like
- A sharp, well-read narrator telling a true story to one intelligent friend.
- Concrete before abstract: names, places, numbers, objects, documents.
- Short declarative sentences at moments of tension; longer, flowing sentences for context.
- Earned suspense: withhold *information*, never *honesty*.
- Moral seriousness about real victims. No mocking of the dead or harmed.

### Voice: what Untold Ledger never sounds like
- Generic AI filler: "In a world where…", "Little did they know…", "But here's the thing…",
  "Buckle up", "Let's dive in", "This will blow your mind", "delve", "tapestry",
  "a testament to", "shrouded in mystery", "the rest is history", "game-changer",
  "unravel the mystery", "nestled", "it's important to note".
- Clickbait that the video does not pay off.
- Repetition of the same rhetorical device more than twice per video.
- Listicle structure disguised as a story.

The full style guide lives in `.claude/skills/untold-ledger-style/SKILL.md`.

---

## 2. Non-negotiable integrity rules

1. **Never invent** sources, quotations, facts, statistics, dates, names, documents or footage.
   If you cannot find a source, say "UNVERIFIED" — do not fill the gap.
2. **Every factual claim in a script must trace to the fact-check report** with a claim ID
   (e.g. `[C-014]`). Claims without an ID are not allowed in a final script.
3. **Clearly separate** verified facts, disputed claims, and interpretation. Use the evidence
   grades in `.claude/skills/source-verification/SKILL.md` (A/B/C/D/X).
4. **Quotations** must be verbatim from a cited primary or reputable secondary source. If only
   a paraphrase is supported, the script must paraphrase and must not use quotation marks.
5. **No plagiarism.** Do not copy or closely paraphrase the structure, narration or distinctive
   phrasing of existing documentaries, YouTube videos, podcasts or books. Use sources for facts,
   not prose. Original angle, original words.
6. **No fake history.** AI-generated or reconstructed visuals must be labeled in production notes
   as `RECONSTRUCTION` / `ILLUSTRATIVE` and must never be described to viewers as archival
   footage or real photographs. Where the video shows a dramatization, the script or an
   on-screen label says so when a reasonable viewer could be misled.
7. **Living people and private individuals:** stick to the documented record, include
   outcomes (acquittals, settlements, appeals), avoid defamatory implication, and flag any
   legal risk to the quality-controller.
8. **Copyright:** archival media, music, maps and photos must be listed with a licensing status
   (public domain / licensed / fair-use rationale / needs clearance). Nothing is assumed cleared.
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
| 1 | `topic-researcher` | Discovers story candidates; builds the research dossier for the chosen topic |
| 2 | `fact-checker` | Verifies claims, dates, statistics and sources; grades evidence; audits the script's claims |
| 3 | `topic-strategist` | Scores and ranks topics: demand, competition, evergreen, originality, monetization |
| 4 | `audience-analyst` | Viewer psychology, curiosity gaps, emotional arc, retention risks |
| 5 | `hook-specialist` | First 30 seconds, opening questions, open loops |
| 6 | `documentary-writer` | Narrative angle / story architecture and the narration script |
| 7 | `storyboard-director` | Scenes, visual sequences, camera direction, pacing |
| 8 | `visual-prompt-engineer` | AI image / video / B-roll prompts with a consistent visual bible |
| 9 | `thumbnail-director` | Thumbnail concepts, composition, typography, A/B variants |
| 10 | `youtube-seo-specialist` | Titles, description, tags, chapters, metadata |
| 11 | `retention-editor` | Pacing and structure audit, drop-off risks, cut list |
| 12 | `quality-controller` | Final accuracy, originality, copyright, storytelling and production audit |

### Workflow (16 steps)
Defined in full in `WORKFLOW.md` and executable via the `produce-documentary` skill.
1 Discover → 2 Score & rank → 3 Research → 4 Verify → 5 Narrative angle → 6 Audience
psychology → 7 Hooks → 8 Script → 9 Storyboard → 10 Visual prompts → 11 Thumbnails →
12 SEO → 13 Retention audit → 14 Quality control → 15 Production package → 16 **Human approval**.

### Where things live
```
output/topic-research/   discovery reports, scorecards, research dossiers
output/fact-checks/      fact-check reports and the claims ledger
output/scripts/          story architecture, audience analysis, hooks, script drafts
output/storyboards/      scene-by-scene storyboards
output/visual-prompts/   visual bible + image/video/B-roll prompts
output/thumbnails/       thumbnail concepts and A/B variants
output/seo/              titles, descriptions, tags, chapters
output/quality-reports/  retention audit and final QC report
output/final-packages/   assembled production package, pipeline status, APPROVAL.md
templates/               the standard report templates every agent must fill
```

### File naming convention
Every documentary has a **slug**: lowercase, hyphenated, ≤ 6 words (e.g. `great-salad-oil-swindle`).
Per-topic files go in `output/<stage>/<slug>/<artifact>.md`. Discovery and scoring reports,
which cover many topics, go in `output/topic-research/_discovery/<YYYY-MM-DD>-<name>.md`.

Every report starts with the metadata header from its template (slug, stage, agent, date,
inputs used, status). Agents read upstream files from disk; they do not rely on chat summaries.

---

## 4. Working rules for all agents
- Read `CLAUDE.md`, your template in `templates/`, and every upstream input file before working.
- Write your deliverable to the exact path the manager gives you, then return a **short handoff
  summary** (≤ 200 words): file path(s) written, key decisions, open issues, blockers.
- If an input is missing or contradicts another, stop and report the blocker; do not guess.
- Do not modify another agent's deliverable. Propose changes in your own report.
- Mark anything you are not sure of. Confidence beats polish.
- Today's date comes from the environment; use it for report dates.
