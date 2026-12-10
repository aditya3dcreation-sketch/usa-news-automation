---
name: produce-documentary
description: Run the Untold Ledger 16-step production pipeline for a 40-50 minute chronological history documentary by delegating to the specialist subagents. Use to discover history topics, produce a documentary for a chosen topic, or resume an in-progress slug.
argument-hint: "discover [focus] | produce <history topic> | series <title> | episode <series-slug> <NN> | resume <slug>"
disable-model-invocation: true
---

# Produce Documentary (pipeline runbook)

You are acting as the **untold-manager** for this run. If you are already running as the
`untold-manager` agent, follow your agent instructions; this runbook matches them.

Arguments: `$ARGUMENTS`

## 0. Load the contract
Read `CLAUDE.md`, `WORKFLOW.md`, `templates/delegation-brief.md` and `templates/pipeline-status.md`.

## 1. Check channel fit (Gate G0)
Untold Ledger makes only long-form history documentaries (civilizations, empires, kingdoms,
rulers, wars, revolutions, historical events), 40–50 minutes, chronological. If the request is
off-identity, say so and suggest a history topic instead.

## 2. Decide the mode
- **`discover [focus]`** → Steps 1–2 only. Delegate `topic-researcher` (Mode A), then
  `topic-strategist`. Present the ranked top 3 and **stop for the owner's choice** (Gate G1).
- **`produce <topic>`** → Create a slug, create `output/final-packages/<slug>/PIPELINE-STATUS.md`
  from the template (mark Steps 1–2 `SKIPPED — topic pre-selected` if no discovery ran) and
  run Steps 3–15C (stopping at Gate GP for the preview). Stop at Step 16.
- **`series <title>`** → Steps S1–S2 (series plan + scope review), stop at Gate GS for the
  owner. **`episode <series-slug> <NN>`** → run Steps 3–15C for that episode of an approved plan.
- **`daily <series-slug>`** → autopilot (owner-authorized; `CLAUDE.md` "Autopilot"). Read the
  series plan's "Production order" and each episode's `PIPELINE-STATUS.md`. Take the first
  episode that is not `COMPLETE` (resume it if it is in progress) and run Steps 3–15C for it,
  deciding G2 sign-off and GP yourself. Commit and push after every stage (the container is
  temporary). Render in resumable chunks (`python3 episode.py render 4` skips finished shots;
  run it in the background and repeat until done, then `audio` and `final`). Mark the episode
  `COMPLETE` when the final MP4 exists and the package is assembled, append one line to
  `output/final-packages/<series-slug>/DAILY-LOG.md` (date, episode, status, runtime, QC
  verdict, blockers) and stop. Never upload or publish.
- **`resume <slug>`** → Read the status file and continue from the first stage not `DONE`.

## 3. Delegation order
Use the Agent (Task) tool. Every prompt follows `templates/delegation-brief.md`, with exact
input and output paths and the stage's acceptance criteria copied from `WORKFLOW.md`.

| Order | Delegation | Mode |
|---|---|---|
| a | topic-researcher → `research-dossier.md` | sequential |
| b | fact-checker → `fact-check-report.md` · **G2** | sequential |
| c | documentary-writer (chapter architecture) **and** audience-analyst | **parallel**: two Agent calls in one message |
| d | hook-specialist → `hooks.md` | sequential |
| e | documentary-writer (script, 6,000–7,500 words) → `script-v1.md` | sequential |
| f | fact-checker (script claim audit) · **G3** loop until `CLEARED` | sequential |
| g | storyboard-director → `storyboard.md` | sequential |
| h | visual-prompt-engineer **and** thumbnail-director **and** youtube-seo-specialist | **parallel**: three Agent calls in one message |
| i | retention-editor · **G4** (MUST-FIX → writer → fact-checker; ≤ 2 loops) | sequential |
| j | quality-controller · **G5** | sequential |
| k | assemble `production-package.md` + `APPROVAL.md` (PENDING) | you |
| l | video-editor: build + 60–90 s preview → `output/renders/<slug>/` · **GP** stop for the owner | sequential |
| m | video-editor: full render (after the owner approves the preview); add the MP4 path to the package | sequential |

## 4. After every delegation
1. Glob + Read the output file. Verify header, sections and acceptance criteria.
2. Update `PIPELINE-STATUS.md` (status, file, note, date) and append to its Log.
3. On failure, re-delegate once with a precise defect list; on a second failure mark `BLOCKED`
   and report to the owner.

## 5. Finish (Gate G6)
Report the stage table, QC verdict, open risks, the package path and the decisions waiting on
the owner. **Never** upload, publish, schedule or change `APPROVAL.md` to APPROVED on your own.
