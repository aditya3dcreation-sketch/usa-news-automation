# usa-news-automation

## Untold Ledger: Multi-Agent History Documentary Production System

This repository holds the Claude Code production system for **Untold Ledger**, a long-form
**history documentary** YouTube channel. Each documentary is a complete, chronological,
**40–50 minute** narrated history of a civilization, empire, kingdom, ruler, war, revolution or
historical event. It is made for viewers in the US, UK, Canada, Australia and the wider
English-speaking world.

**Visual identity:** the documentary look of the bundled `complete-history-studio` engine: real
public-domain paintings full screen with captions (artist and date), a parchment atlas where
real borders spread and shrink through time, ink-and-wash drawings of places and objects,
chapter cards, a house narrator and a generated epic score. No AI images; everything is free to use.

One orchestrator agent and 13 specialist agents take a documentary from *"what should we make?"*
to a **verified, storyboarded, SEO-ready production package and a rendered MP4** (after you
approve a 60–90 second preview). Then the system stops and waits for your approval. Nothing is ever published or uploaded by the system.

---

## Quick start

```bash
# 1. Open the repo in Claude Code with the orchestrator as the main agent
claude --agent untold-manager

# 2. Ask it what you want, for example:
#   "Discover 12 history documentary topics on ancient Mediterranean empires."
#   "Produce a documentary on the rise and fall of Carthage, 814-146 BC."
#   "Resume rise-and-fall-of-carthage."
```

You can also stay in a normal Claude Code session and use the skill:

```
/produce-documentary discover medieval kingdoms of Europe
/produce-documentary produce "The Mongol Empire, 1206-1368"
/produce-documentary resume mongol-empire
```

Headless / scripted runs:

```bash
claude -p --agent untold-manager --permission-mode acceptEdits \
  --allowedTools "WebSearch,WebFetch,Read,Write,Edit,Glob,Grep,Skill,Agent" \
  "Produce a documentary on <history topic>. Topic pre-selected; run steps 3-15 and stop at approval."
```

Check the system at any time:

```bash
python3 scripts/validate_system.py                       # configuration + channel identity
python3 scripts/validate_system.py --package <slug>      # a finished production run
```

> **Why `--agent untold-manager`?** In Claude Code, subagents cannot spawn other subagents.
> The orchestrator therefore runs as the *main* agent, and its delegation tool is restricted to
> exactly the 13 specialists: `Agent(...)`, which older versions called `Task`.

> **Web access:** research quality depends on the agents being able to open sources (WebFetch).
> If you run in a sandbox whose network policy blocks page fetches, the fact-checker will
> (correctly) refuse to verify from search snippets and the pipeline stops at Gate G2.

---

## The team

| Agent | What it does | Tools | Model |
|---|---|---|---|
| `untold-manager` | Orchestrates the pipeline, enforces gates, tracks status, assembles the package | Agent(13 specialists), Read, Write, Edit, Glob, Grep, Skill | opus |
| `topic-researcher` | Finds history topics; builds the complete-timeline research dossier | WebSearch, WebFetch, Read, Write, Edit, Glob, Grep | opus |
| `fact-checker` | Claims ledger with A–X grades, debates map, legends register; audits every script line | WebSearch, WebFetch, Read, Write, Edit, Glob, Grep | opus |
| `topic-strategist` | Scores topics on 8 weighted criteria, incl. scope fit for 40–50 min | WebSearch, WebFetch, Read, Write, Glob, Grep | sonnet |
| `audience-analyst` | Popular beliefs vs. scholarship, curiosity gaps, clarity needs, chapter-level retention risk | Read, Write, Glob, Grep, WebSearch | sonnet |
| `hook-specialist` | 4 cold opens, open-loop plan, a re-hook per chapter | Read, Write, Glob, Grep | opus |
| `documentary-writer` | Chronological chapter architecture; 6,000–7,500-word script; revisions | Read, Write, Edit, Glob, Grep | opus |
| `storyboard-director` | Shot list: paintings, atlas maps, drawings, cards; pacing | Read, Write, Edit, Glob, Grep | sonnet |
| `visual-prompt-engineer` | Visual sourcing: art list with captions and licences, map plan, drawing specs | Read, Write, Edit, Glob, Grep | sonnet |
| `thumbnail-director` | 3 thumbnail concepts from real art or the map + A/B plan | Read, Write, Glob, Grep | sonnet |
| `youtube-seo-specialist` | Titles, description, sources & image credits, chapters, tags | Read, Write, Glob, Grep, WebSearch | sonnet |
| `retention-editor` | 45-minute retention forecast, chronology clarity, filler, MUST-FIX list | Read, Write, Glob, Grep | opus |
| `quality-controller` | Independent final audit, PASS / FAIL | Read, Write, Glob, Grep, WebSearch, WebFetch | opus |
| `video-editor` | Edits and renders the film with the studio: voice, timings, art, maps, captions, score | Read, Write, Edit, Glob, Grep, Bash | sonnet |

Only `video-editor` has `Bash` (to run the rendering studio, ffmpeg and the voice), and no agent
has any upload or publishing capability. Only the agents that
must research have web access. `Edit` is given only to agents whose long deliverables are
written in several passes.

## The workflow

```
[G0 channel fit: history only]
1 Discover → 2 Score → [G1 you pick] → 3 Research the complete timeline → 4 Verify [G2]
  → {5 Chapter architecture ∥ 6 Audience analysis} → 7 Hooks → 8 Script (6,000–7,500 words)
  → 8b Claim audit [G3] → 9 Storyboard → {10 Visual prompts ∥ 11 Thumbnails ∥ 12 SEO}
  → 13 Retention audit [G4, ≤2 revision loops] → 14 Final QC [G5]
  → 15 Production package → 15A Preview render → [GP you watch the preview]
  → 15C Full render → 16 YOUR APPROVAL [G6]
```

`∥` = run in parallel (independent inputs). Everything else is sequential because each stage
reads the previous stage's file. The full contract, with every stage's acceptance criteria, is in
[`WORKFLOW.md`](WORKFLOW.md).

| Gate | Rule |
|---|---|
| G0 | Only history documentaries (civilizations, empires, kingdoms, rulers, wars, revolutions, events). |
| G1 | You choose the topic (unless you pre-select or say "auto-select"). |
| G2 | A `NOT VIABLE` fact-check stops the run; a weak core premise needs your sign-off. |
| G3 | Every factual line carries a ledger claim ID; debates and legends framed correctly; 6,000–7,500 words, chronological; audit `CLEARED`. |
| G4 | Retention MUST-FIX items go back to the writer, then to a fresh claim audit. |
| G5 | QC must be `PASS` or `PASS WITH NOTES`. |
| GP | You watch the 60–90 s preview; the full film renders only after you approve it. |
| G6 | You approve. The system never publishes. |

## What a documentary looks like
- **Structure:** cold open (1–2 min) → introduction and context (3–5 min) → 8–12 chronological
  chapters (3–6 min each, every one covering causes → events → consequences → significance) →
  legacy and significance (3–5 min) → next-episode teaser and "subscribe so you don't miss it".
- **Facts vs. debates:** every factual sentence carries a claim ID graded **A** (established),
  **B** (supported), **C** (debated: interpretations named), **D** (legend: labeled as such) or
  **X** (myth: only when corrected).
- **Sources:** primary sources read critically plus academic scholarship. Ancient numbers are
  given alongside modern estimates. Quotes name the author and translation. No invented dialogue.

## How handoffs work
- Agents hand off **through files on disk**, not chat memory. Each delegation brief names the
  exact input paths and the output path ([`templates/delegation-brief.md`](templates/delegation-brief.md)).
- Every report starts with a metadata header (`slug`, `stage`, `agent`, `date`, `inputs`, `status`).
- **Claim IDs** (`C-001`…) are the spine: the fact-checker assigns them, then the architecture,
  hooks and script cite them, and the QC and the validator check that every cited ID exists in the ledger.
- The manager keeps `output/final-packages/<slug>/PIPELINE-STATUS.md` current after every stage.

## Where to find things

```
CLAUDE.md                 channel identity + global integrity rules (read by every agent)
WORKFLOW.md               the 16-step stage contract and acceptance criteria
.claude/agents/           14 agent definitions
.claude/skills/           reusable skills:
  produce-documentary/      /produce-documentary pipeline runbook (user-invoked)
  untold-ledger-style/      voice, chronology, BC/AD and naming conventions, banned AI-cliché list
  source-verification/      historical source hierarchy, A–X grades, dates, numbers, translations
  topic-scoring/            8-criterion weighted rubric + kill criteria
  hook-frameworks/          8 cold-open frameworks, open loops, chapter re-hooks
  retention-psychology/     45-minute pacing targets, drop-off patterns, audit method
  visual-standards/         documentary look, shot types, art sourcing, licensing, thumbnail rules
  complete-history-studio/  the editing + rendering engine (paintings, parchment atlas, voice, score)
  qc-checklist/             final QC checklist and verdict rules
.claude/settings.json     denies agent access to .env / secrets / credential files
templates/                19 standardized report templates
scripts/validate_system.py  configuration, channel-identity and package validator
output/
  topic-research/  fact-checks/  scripts/  storyboards/  visual-prompts/
  thumbnails/  seo/  quality-reports/  final-packages/  renders/
```

### Pre-pivot test artifacts
The system's first live tests ran before the channel was defined as history-only. Their outputs
are kept for reference but are **not** Untold Ledger productions and should not be resumed:
`output/topic-research/_discovery/2026-12-10-discovery.md`, `…/2026-12-10-scorecard.md`
(financial-fraud topics), and the `great-salad-oil-swindle` folders. See
[`output/PRE-PIVOT-TEST-RUNS.md`](output/PRE-PIVOT-TEST-RUNS.md).

## Approving a documentary
1. Open `output/final-packages/<slug>/production-package.md` and the QC report it links to.
2. Review the decisions listed under *Open risks & decisions for the owner*.
3. Edit `output/final-packages/<slug>/APPROVAL.md` yourself: set `Status: APPROVED` (or
   `CHANGES REQUESTED`) with your name, date and notes. You can also tell the manager in chat;
   it records your words but never approves on its own.
4. Upload the rendered MP4 yourself, with the title, description and credits from `upload.md`.

## Integrity rules (summary)
History only · complete and chronological · no invented dialogue, dates, quotes or events ·
established facts vs. debates vs. legends always distinguished · scholarship and primary sources
first · no plagiarism of existing documentaries · original visual style, never copying another
channel · no AI images, paintings captioned with artist and date · every asset has a
licence status · nothing published without your explicit approval · secrets stay in `.env`,
which is git-ignored and denied to agents. See [`CLAUDE.md`](CLAUDE.md).

## Customizing
- **Channel voice & date conventions (BC/AD):** `.claude/skills/untold-ledger-style/SKILL.md`.
- **Runtime:** `CLAUDE.md` (Channel identity) and the word limits in `scripts/validate_system.py`.
- **Visual look & palette:** `.claude/skills/visual-standards/SKILL.md`.
- **Scoring weights:** `.claude/skills/topic-scoring/SKILL.md`.
- **Models / tools per agent:** the agent's frontmatter in `.claude/agents/`. Run the validator after editing.
- **Make the manager the default agent for this repo:** add `"agent": "untold-manager"` to
  `.claude/settings.json`.

## Editing and rendering (complete-history-studio)
The owner supplied three studio skills. **Complete History Studio** is installed at
`.claude/skills/complete-history-studio/` and is the channel's editing engine, because its
serious painting-and-atlas documentary look fits a history channel. Two others were reviewed and
not installed: *Entire History Studio* (a comedic cartoon style, which conflicts with the calm,
serious tone in `CLAUDE.md`) and *Heist Dark History Studio* (heists and crime, outside the
channel's subject).

- One-time setup: `bash .claude/skills/complete-history-studio/setup.sh` (installs Python
  packages and ffmpeg, downloads the free voice model on first use, draws `selftest.png`).
  On Linux it may also need `apt-get install -y libegl1 libgl1`.
- The `video-editor` agent runs it at Steps 15A–15C, working in `output/renders/<slug>/`.
- Rendered MP4, WAV and downloaded media stay out of git (see `.gitignore`).
- `scripts/footage.py` (archive film) needs archive.org, which the cloud environment blocks;
  20th-century episodes use public-domain photos from Wikimedia Commons instead.
