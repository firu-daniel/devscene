# Test Fix Plan: feat_user_review_test_fix_loop_driver — task round 1

## Context

- **Branch:** `feat_user_review_test_fix_loop_driver`
- **Log:** `harness-runs/test_run_logs/feat_user_review_test_fix_loop_driver/task_round_1.log`
- **Summary:** The typecheck gate passed. The test gate failed on one sub-gate, `13j devscene-flow-host tests`, where 1 of 4493 tests failed: `test_an_end_with_rg_open_hands_off_at_rg` still walks the `fix` arm and expects it to end the walk, but Task 8 now routes that arm into the fix loop's `pick` node.

The log also has gate `6a no machine paths`, which is report-only and never fails the round, and `13d` and `14d`, which were SKIPPED. None of these is a failure, so none gets a finding.

## Phase 2 Readiness — Ordered Fix List

This list is the **single source of truth** for the fix loop. `[ ]` markers anywhere else, including the sub-step bullets in the per-finding files, are informational only.

1. [x] **Finding 1** — Walk the hand-off test to `gates_end` through `in_session`, not the rerouted `fix` arm. _(layer: devscene-flow-host)_

## Must Fix

### 1. Walk the hand-off test to `gates_end` through `in_session`, not the rerouted `fix` arm

→ [finding_1.md](feat_user_review_test_fix_loop_driver_task_round_1/finding_1.md)

## Not fixable on this branch

None.

## Source failures

- **Gate `typecheck`** (`commands.typecheck`): exited 0. No failures.
- **Gate `test`** (`commands.test`): exited 1.
  - `13j devscene-flow-host tests`: `tests/test_review_gates_exits.py::test_an_end_with_rg_open_hands_off_at_rg` fails with `AssertionError: Call(node='pick', function='pick_entry', …)`. Goes to **Finding 1**. Class: *new this round*. This is round 1, and no earlier log exists.
