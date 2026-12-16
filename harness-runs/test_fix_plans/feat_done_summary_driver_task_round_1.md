# Test Fix Plan: feat_done_summary_driver — task round 1

## Context

- **Branch:** `feat_done_summary_driver`
- **Test log:** `harness-runs/test_run_logs/feat_done_summary_driver/task_round_1.log`
- **Summary:** The typecheck gate passed; the test gate failed on one leg, 13j `devscene-flow-host tests`, where one pytest case, `test_a_row_with_no_graph_is_found`, still expects the ten-row task phase table although the branch added an eleventh row, `task_run_complete`.

## Phase 2 Readiness — Ordered Fix List

This list is the **single source of truth** for the fix loop. `[ ]` markers anywhere else in this plan or its per-finding files are informational only.

1. [ ] **Finding 1** — Add the `task_run_complete` row to the expected violations of `test_a_row_with_no_graph_is_found`. _(layer: devscene-flow-host)_

## Must Fix

### 1. `test_a_row_with_no_graph_is_found` omits the `tables.task[10]` `task_run_complete` violation
→ [finding_1.md](feat_done_summary_driver_task_round_1/finding_1.md)

## Not fixable on this branch

None.

## Source failures

- **Gate `typecheck`** (`commands.typecheck`) — exited 0; no failure.
- **Gate `test`** (`commands.test`) — exited 1:
  - Leg `13j devscene-flow-host tests` (`FAIL  13j devscene-flow-host tests (exit 1, 504 s)`), its one failing case `tests/test_core_agreement.py` → `test_a_row_with_no_graph_is_found` (`1 failed, 2489 passed`) → **Finding 1**. Class: new this round (round 1, no earlier log to compare against).
