---
slug: great-salad-oil-swindle
stage: 0 — Pipeline Status
agent: untold-manager
date: 2026-12-10
inputs: [CLAUDE.md, WORKFLOW.md, templates/pipeline-status.md, templates/delegation-brief.md]
status: DRAFT
---
# Pipeline Status — The Great Salad Oil Swindle (working title)

| Step | Stage | Agent | Status | File | Note | Date |
|---|---|---|---|---|---|---|
| 1 | Discover topics | topic-researcher | SKIPPED | — | Topic pre-selected by owner | 2026-12-10 |
| 2 | Score & rank | topic-strategist | SKIPPED | — | Topic pre-selected by owner | 2026-12-10 |
| G1 | Topic choice | owner / manager | DONE | — | Owner pre-selected: 1963 Great Salad Oil Swindle; runtime 14–16 min | 2026-12-10 |
| 3 | Research dossier | topic-researcher | DONE-WITH-WARNINGS | output/topic-research/great-salad-oil-swindle/research-dossier.md | All sections present; WebFetch blocked by proxy → every source snippet-only, no quote cleared, grades provisional | 2026-12-10 |
| 4 | Verify claims | fact-checker | DONE-WITH-WARNINGS | output/fact-checks/great-salad-oil-swindle/fact-check-report.md | VIABLE WITH CAVEATS; 79 claims A0/B33/C9/D34/X3; 0 sources opened (proxy 403 on 20 URLs/15 hosts) → every B is "B (snippet)", provisional | 2026-12-10 |
| G2 | Factual viability | owner / manager | BLOCKED — AWAITING OWNER | — | Core premise (C-001–C-004) graded only "B (snippet)" from unopened sources; the standard forbids citing unseen sources, so it is not a confirmed B. Owner sign-off or source access needed before Step 5 | 2026-12-10 |
| 5 | Narrative angle | documentary-writer | TODO | | | |
| 6 | Audience psychology | audience-analyst | TODO | | | |
| 7 | Hooks | hook-specialist | TODO | | | |
| 8 | Script | documentary-writer | TODO | | | |
| 8b | Script claim audit | fact-checker | TODO | | | |
| 9 | Storyboard | storyboard-director | TODO | | | |
| 10 | Visual prompts | visual-prompt-engineer | TODO | | | |
| 11 | Thumbnails | thumbnail-director | TODO | | | |
| 12 | SEO metadata | youtube-seo-specialist | TODO | | | |
| 13 | Retention audit (+ revision loop) | retention-editor | TODO | | | |
| 14 | Final QC | quality-controller | TODO | | | |
| 15 | Production package | untold-manager | TODO | | | |
| 16 | Human approval | OWNER | PENDING | | | |

Statuses: `TODO`, `IN PROGRESS`, `DONE`, `DONE-WITH-WARNINGS`, `REWORK`, `BLOCKED`, `SKIPPED`.

## Log
- 2026-12-10 — Pipeline Test B started. Topic pre-selected by owner (G1 satisfied). Steps 1–2 SKIPPED. Target runtime 14–16 min (≈2,100–2,400 words).
- 2026-12-10 — Step 3 delegated to topic-researcher (Mode B).
- 2026-12-10 — Step 3 returned. Manager verified file: all 11 template sections present. Researcher reports the proxy refused WebFetch on every host; all 30+ sources marked NOT OPENED. Not re-delegated (a network block is not a researcher defect). Accepted as DONE-WITH-WARNINGS; risk carried to Step 4 / G2.
- 2026-12-10 — Step 4 delegated to fact-checker (Mode A), told to attempt primary sources and grade strictly if fetch is still blocked.
- 2026-12-10 — Step 4 returned. Manager verified file: metadata header, verdict, counts, may/must-not/disputed lists, ledger C-001–C-079, quote verification, numbers, legal flags, unopened-sources list all present. Acceptance criterion "sources the checker opened" not met (0 opened): proxy policy denials (403) on every host, correctly not worked around per /root/.ccr/README.md. Not re-delegated (a network block is not a checker defect).
- 2026-12-10 — GATE G2 HELD. The verdict is not NOT VIABLE, but the core premise rests on provisional "B (snippet)" grades from sources no agent has opened, and no quote is cleared. Proceeding would build Steps 5–14 on unverified evidence, and Step 14 QC (≥ 5 independent spot-checks) would hit the same block. Pipeline paused pending owner decision. Steps 5–16 remain TODO.
