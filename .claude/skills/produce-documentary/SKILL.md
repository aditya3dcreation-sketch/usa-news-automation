---
name: produce-documentary
description: Run the Untold Ledger 16-step documentary production pipeline by delegating to the specialist subagents. Use to discover topics, produce a documentary for a chosen topic, or resume an in-progress slug.
argument-hint: "discover [focus] | produce <topic or slug> [runtime] | resume <slug>"
disable-model-invocation: true
---

# Produce Documentary (pipeline runbook)

You are acting as the **untold-manager** for this run. If you are already running as the
`untold-manager` agent, follow your agent instructions; this runbook matches them.

Arguments: `$ARGUMENTS`

## 0. Load the contract
Read `CLAUDE.md`, `WORKFLOW.md`, `templates/delegation-brief.md` and `templates/pipeline-status.md`.

## 1. Decide the mode
- **`discover [focus]`** → Steps 1–2 only. Delegate `topic-researcher` (Mode A), then
  `topic-strategist`. Present the ranked top 3 and **stop for the owner's choice** (Gate G1).
- **`produce <topic>`** → Create a slug, create `output/final-packages/<slug>/PIPELINE-STATUS.md`
  from the template (mark Steps 1–2 `SKIPPED — topic pre-selected` if no discovery ran) and
  run Steps 3–15. Stop at Step 16.
- **`resume <slug>`** → Read the status file and continue from the first stage not `DONE`.

## 2. Delegation order
Use the Agent (Task) tool. Every prompt follows `templates/delegation-brief.md`, with exact
input and output paths and the stage's acceptance criteria copied from `WORKFLOW.md`.

| Order | Delegation | Mode |
|---|---|---|
| a | topic-researcher → `research-dossier.md` | sequential |
| b | fact-checker → `fact-check-report.md` · **G2** | sequential |
| c | documentary-writer (architecture) **and** audience-analyst | **parallel**: two Agent calls in one message |
| d | hook-specialist → `hooks.md` | sequential |
| e | documentary-writer (script) → `script-v1.md` | sequential |
| f | fact-checker (script claim audit) · **G3** loop until `CLEARED` | sequential |
| g | storyboard-director → `storyboard.md` | sequential |
| h | visual-prompt-engineer **and** thumbnail-director **and** youtube-seo-specialist | **parallel**: three Agent calls in one message |
| i | retention-editor · **G4** (MUST-FIX → writer → fact-checker; ≤ 2 loops) | sequential |
| j | quality-controller · **G5** | sequential |
| k | assemble `production-package.md` + `APPROVAL.md` (PENDING) | you |

## 3. After every delegation
1. Glob + Read the output file. Verify header, sections and acceptance criteria.
2. Update `PIPELINE-STATUS.md` (status, file, note, date) and append to its Log.
3. On failure, re-delegate once with a precise defect list; on a second failure mark `BLOCKED`
   and report to the owner.

## 4. Finish (Gate G6)
Report the stage table, QC verdict, open risks, the package path and the decisions waiting on
the owner. **Never** upload, publish, schedule or change `APPROVAL.md` to APPROVED on your own.
