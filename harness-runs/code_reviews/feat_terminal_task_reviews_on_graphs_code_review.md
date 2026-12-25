# Code Review: feat_terminal_task_reviews_on_graphs

## Context

Branch `feat_terminal_task_reviews_on_graphs`, reviewed 2026-12-25 against `origin/dev`: the whole branch diff, 63 changed files in the `cli`, `plugin`, `devscene-flow-host` and `general` layers. 32 run-artifact files excluded from the reviewed diff. The four review rows of a typed task run go through the same loop, prompts and commit functions as a headless run, the user's files are judged per unit and per flow, and the ticks taken back are limited to the entries and indexes of `LOOP_ROWS`. There is no Must Fix. Three Should Fix findings remain: two about text that the change leaves or makes false in the flow host and `docs/`, and one about a figure in the fallback Done summary. Tests ship with every changed behaviour; this review ran no suite, so whether they pass is for the Run gates phase. The mechanical sweep had no hits. No per-unit review folder exists for this branch, so nothing was carried over. The parity phase is off.

Known and not raised as a finding: a headless run does not record the report of a reviewer's return that asks questions, and a typed run does. `test_terminal_reviews_agreement.py` asserts the difference. The task prompt allows a headless run no other change than the taken-back ticks, so the behaviour stays; Finding 1 corrects only the text that denies it.

- `cli`: clean. The shipped scripts carry their usage, header and `REPRO` text for the wider `--leave-out`, the self-adopted copies under `scripts/` match them, each new accepted form and refusal has a case against a throwaway fixture, and no script or location is a second source.

## Phase 2 Readiness — Ordered Fix List

1. [x] **Finding 2** — Say in the `devscene-run-reports` docstring that no flow's session calls it _(layer: devscene-flow-host)_
2. [x] **Finding 3** — Judge first-attempt convergence by the first check's result, not by the number of files _(layer: plugin)_
3. [ ] **Finding 1** — Stop saying that every re-routed reviewer return is recorded on every route _(layer: devscene-flow-host, general)_

## Should Fix

### 1. Stop saying that every re-routed reviewer return is recorded on every route

→ [finding_1.md](feat_terminal_task_reviews_on_graphs_code_review/finding_1.md)

### 2. Say in the `devscene-run-reports` docstring that no flow's session calls it

→ [finding_2.md](feat_terminal_task_reviews_on_graphs_code_review/finding_2.md)

### 3. Judge first-attempt convergence by the first check's result, not by the number of files

→ [finding_3.md](feat_terminal_task_reviews_on_graphs_code_review/finding_3.md)
