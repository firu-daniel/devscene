# Code Review: feat_terminal_task_interactive_test_fixes_on_graphs

## Context

**Branch:** `feat_terminal_task_interactive_test_fixes_on_graphs`. **Date:** 2026-12-29. **Reviewed:** the whole branch diff against `origin/dev`, 81 files: the new graph and its shipping, the flow host's row for the fixes of a failed round of interactive tests, its suites, the plugin's instructions and the documentation. 32 run-artifact files excluded from the reviewed diff. The branch does what the prompt asks: one series of calls goes from a failed round through its fixes to the next round and on to the gates, and the orchestration fork is gone. One state of the user's own changes ends the call with a fault where the other fixes ask (Finding 1, reproduced with a probe). Three texts still describe the earlier state (Findings 2 to 4). The required tests are present; this review ran no suite, which is the Run gates phase's. The mechanical sweep gave no hit, and every new exported symbol has a caller outside its file. `phases.parity` is `false`. No per-unit review folder exists for this branch, so nothing was carried over.

- `cli`, no finding: the graph has its row in `OUTER_LOOP_SCRIPTS`, its entry in the shipped-files suite and in the schema validation of the root `package.json`, and is byte-identical to this repository's copy under `scripts/flows/`; no second list of shipped scripts was added; the corpus suites no longer read the deleted fork.

## Phase 2 Readiness — Ordered Fix List

1. [ ] **Finding 4** — Correct the comment on who commits the QA fixes _(layer: devscene-flow-host)_
2. [ ] **Finding 3** — Correct the counts of instruction files in the whiteboard document _(layer: plugin)_
3. [ ] **Finding 2** — Remove the task run's session from the ledger protocol's resume rule _(layer: plugin)_
4. [ ] **Finding 1** — Ask about a round's list that was ticked whole and also edited _(layer: devscene-flow-host, general)_

## Must Fix

### 1. A round's list the user ticked whole and also edited ends the call with exit 2 instead of a question
→ [finding_1.md](feat_terminal_task_interactive_test_fixes_on_graphs_code_review/finding_1.md)

## Should Fix

### 2. The ledger protocol still says a task run's session resumes at the fixes the flow host hands it
→ [finding_2.md](feat_terminal_task_interactive_test_fixes_on_graphs_code_review/finding_2.md)

### 3. The whiteboard document still counts the deleted instruction file
→ [finding_3.md](feat_terminal_task_interactive_test_fixes_on_graphs_code_review/finding_3.md)

### 4. A comment in `unit_commits.py` still says only a session commits the QA fixes
→ [finding_4.md](feat_terminal_task_interactive_test_fixes_on_graphs_code_review/finding_4.md)
