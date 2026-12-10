# usa-news-automation

## Untold Ledger: Multi-Agent Documentary Production System

This repository holds the Claude Code production system for **Untold Ledger**, a premium,
faceless YouTube documentary channel about untold stories, hidden history, financial mysteries,
corporate scandals, disasters and human psychology. Its audience is in the US, UK, Canada,
Australia and the wider English-speaking world.

One orchestrator agent and 12 specialist agents take a documentary from *"what should we make?"*
to a **verified, storyboarded, SEO-ready production package**. Then the system stops and waits
for your approval. Nothing is ever published or uploaded by the system.

---

## Quick start

```bash
# 1. Open the repo in Claude Code with the orchestrator as the main agent
claude --agent untold-manager

# 2. Ask it what you want, for example:
#   "Discover 12 topic ideas about forgotten corporate scandals."
#   "Produce a documentary on the 1963 Great Salad Oil Swindle. Auto-select is fine; 15 minutes."
#   "Resume great-salad-oil-swindle."
```

You can also stay in a normal Claude Code session and use the skill:

```
/produce-documentary discover forgotten financial frauds
/produce-documentary produce "The 1963 Great Salad Oil Swindle" 15 min
/produce-documentary resume great-salad-oil-swindle
```

Headless / scripted runs:

```bash
claude -p --agent untold-manager --permission-mode acceptEdits \
  --allowedTools "WebSearch,WebFetch,Read,Write,Edit,Glob,Grep,Skill,Agent" \
  "Produce a documentary on <topic>. Topic pre-selected; run steps 3-15 and stop at approval."
```

Check the system at any time:

```bash
python3 scripts/validate_system.py                       # configuration
python3 scripts/validate_system.py --package <slug>      # a finished production run
```

> **Why `--agent untold-manager`?** In Claude Code, subagents cannot spawn other subagents.
> The orchestrator therefore runs as the *main* agent, and its delegation tool is restricted to
> exactly the 12 specialists: `Agent(...)`, which older versions called `Task`.

---

## The team

| Agent | What it does | Tools | Model |
|---|---|---|---|
| `untold-manager` | Orchestrates the pipeline, enforces gates, tracks status, assembles the package | Agent(12 specialists), Read, Write, Edit, Glob, Grep, Skill | opus |
| `topic-researcher` | Discovers candidates; builds the sourced research dossier | WebSearch, WebFetch, Read, Write, Glob, Grep | opus |
| `fact-checker` | Claims ledger with A–X grades; audits every script line | WebSearch, WebFetch, Read, Write, Glob, Grep | opus |
| `topic-strategist` | Scores topics on 8 weighted criteria | WebSearch, WebFetch, Read, Write, Glob, Grep | sonnet |
| `audience-analyst` | Viewer psychology, curiosity gaps, emotional arc | Read, Write, Glob, Grep, WebSearch | sonnet |
| `hook-specialist` | 4 cold-open options, open-loop plan | Read, Write, Glob, Grep | opus |
| `documentary-writer` | Story architecture, narration script, revisions | Read, Write, Edit, Glob, Grep | opus |
| `storyboard-director` | Scene breakdown, shots, source-type labels, pacing | Read, Write, Glob, Grep | sonnet |
| `visual-prompt-engineer` | Visual bible + AI image/video/B-roll prompts | Read, Write, Glob, Grep | sonnet |
| `thumbnail-director` | 3 thumbnail concepts + A/B plan | Read, Write, Glob, Grep | sonnet |
| `youtube-seo-specialist` | Titles, description, tags, chapters, upload checklist | Read, Write, Glob, Grep, WebSearch | sonnet |
| `retention-editor` | Retention-curve forecast, MUST-FIX edit list | Read, Write, Glob, Grep | opus |
| `quality-controller` | Independent final audit, PASS / FAIL | Read, Write, Glob, Grep, WebSearch, WebFetch | opus |

No agent has `Bash`, and no agent has any upload or publishing capability. Only the agents that
must research have web access.

## The workflow

```
1 Discover → 2 Score → [G1 you pick] → 3 Research → 4 Verify [G2]
  → {5 Narrative angle ∥ 6 Audience} → 7 Hooks → 8 Script → 8b Claim audit [G3]
  → 9 Storyboard → {10 Visual prompts ∥ 11 Thumbnails ∥ 12 SEO}
  → 13 Retention audit [G4, ≤2 revision loops] → 14 Final QC [G5]
  → 15 Production package → 16 YOUR APPROVAL [G6]
```

`∥` = run in parallel (independent inputs). Everything else is sequential because each stage
reads the previous stage's file. The full contract, with every stage's acceptance criteria, is in
[`WORKFLOW.md`](WORKFLOW.md).

| Gate | Rule |
|---|---|
| G1 | You choose the topic (unless you pre-select or say "auto-select"). |
| G2 | A `NOT VIABLE` fact-check stops the run. |
| G3 | Every factual line in the script carries a claim ID from the ledger; the audit must be `CLEARED`. |
| G4 | Retention MUST-FIX items go back to the writer, then to a fresh claim audit. |
| G5 | QC must be `PASS` or `PASS WITH NOTES`. |
| G6 | You approve. The system never publishes. |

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
.claude/agents/           13 agent definitions
.claude/skills/           reusable skills:
  produce-documentary/      /produce-documentary pipeline runbook (user-invoked)
  untold-ledger-style/      voice, American English, banned AI-cliché list
  source-verification/      source hierarchy, A–X evidence grades, claim IDs
  topic-scoring/            8-criterion weighted rubric + kill criteria
  hook-frameworks/          8 opening frameworks, open loops, title/thumbnail alignment
  retention-psychology/     drop-off patterns, pacing targets, audit method
  visual-standards/         channel look, reconstruction rules, prompt + thumbnail rules
  qc-checklist/             final QC checklist and verdict rules
.claude/settings.json     denies agent access to .env / secrets / credential files
templates/                19 standardized report templates
scripts/validate_system.py  configuration + package validator
output/
  topic-research/  fact-checks/  scripts/  storyboards/  visual-prompts/
  thumbnails/  seo/  quality-reports/  final-packages/
```

## Approving a documentary
1. Open `output/final-packages/<slug>/production-package.md` and the QC report it links to.
2. Review the decisions listed under *Open risks & decisions for the owner*.
3. Edit `output/final-packages/<slug>/APPROVAL.md` yourself: set `Status: APPROVED` (or
   `CHANGES REQUESTED`) with your name, date and notes. You can also tell the manager in chat;
   it records your words but never approves on its own.
4. Produce and upload the video yourself, following the build checklist in the package.

## Integrity rules (summary)
No invented sources, quotes, facts or statistics · verified vs. disputed always distinguished ·
no plagiarism of existing documentaries · AI reconstructions labeled and never passed off as
archival footage · no real-person likenesses or fake documents in prompts · every asset has a
licence status · nothing published without your explicit approval · secrets stay in `.env`,
which is git-ignored and denied to agents. See [`CLAUDE.md`](CLAUDE.md).

## Customizing
- **Channel voice:** edit `.claude/skills/untold-ledger-style/SKILL.md`.
- **Runtime default:** `CLAUDE.md` → Channel identity table.
- **Scoring weights:** `.claude/skills/topic-scoring/SKILL.md`.
- **Models / tools per agent:** the agent's frontmatter in `.claude/agents/`. Run the validator after editing.
- **Make the manager the default agent for this repo:** add `"agent": "untold-manager"` to
  `.claude/settings.json`.
