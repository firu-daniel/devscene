# Test Fix Plan: feat_user_review_run_summary — task round 1

## Context

- **Branch:** `feat_user_review_run_summary`
- **Log:** `harness-runs/test_run_logs/feat_user_review_run_summary/task_round_1.log`
- **Earlier logs:** none

**Summary:** The typecheck gate passed; the test gate failed only at `13j devscene-flow-host tests`, where one parametrized case of `test_the_setup_row_is_handed_the_open_steps_paths` still expects no paths between `R5c` and `R5`, a window in which this branch now names the run summary file.

## Phase 2 Readiness — Ordered Fix List

This list is the **single source of truth** for the fix loop. Any `[ ]` markers elsewhere, in the per-finding files or anywhere else, are informational only.

1. [ ] **Finding 1** — Expect the run summary path once `R5c` is resolved and `R5` is open. _(layer: devscene-flow-host)_

## Must Fix

### 1. Expect the run summary path once `R5c` is resolved and `R5` is open
→ [finding_1.md](feat_user_review_run_summary_task_round_1/finding_1.md)

## Not fixable on this branch

None.

## Source failures

**Gate `typecheck`:** passed (`exited 0`). No failures.

**Gate `test`:** `exited 1`.

| Failing gate or test | Maps to | Class |
|---|---|---|
| `13j devscene-flow-host tests` (`1 failed, 4744 passed`): `test_the_setup_row_is_handed_the_open_steps_paths` in `tests/test_engine_run.py` | Finding 1 | new this round (no earlier log) |
