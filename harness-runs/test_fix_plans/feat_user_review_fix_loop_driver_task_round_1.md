# Test Fix Plan: feat_user_review_fix_loop_driver — task round 1

## Context

**Branch:** `feat_user_review_fix_loop_driver`
**Test log:** `harness-runs/test_run_logs/feat_user_review_fix_loop_driver/task_round_1.log`
**Summary:** The typecheck gate passed; the test gate failed on leg `13j devscene-flow-host tests` alone (`2 failed, 4053 passed`), where two tests of `devscene-flow-host/tests/test_run_gates_agreement.py` compare the routes of every flow in `LOOP_FLOWS` with a literal that lacks the `user_review_fixes` flow this branch added.

The log prints only the end of that leg's output, so it names one of the two failing tests. The other was identified from the source: `test_already_passing_closes_a_finding_here_and_escalates_in_every_loop_flow` builds its routes from the same six-flow `LOOP_FLOWS` and compares them with a five-flow literal, so it cannot pass on this tree.

## Phase 2 Readiness — Ordered Fix List

**This list is the single source of truth for the fix loop.** The loop walks the `[ ]` entries below top to bottom; `[ ]` markers anywhere else are informational only.

1. [x] **Finding 1** — Add `user_review_fixes` to the `already_passing` routes the agreement test expects. _(layer: devscene-flow-host)_
2. [ ] **Finding 2** — Add `user_review_fixes` to the `park_point_landed` routes the agreement test expects. _(layer: devscene-flow-host)_

## Must Fix

### 1. The `already_passing` agreement test omits the `user_review_fixes` flow
→ [finding_1.md](feat_user_review_fix_loop_driver_task_round_1/finding_1.md)

### 2. The `park_point_landed` agreement test omits the `user_review_fixes` flow
→ [finding_2.md](feat_user_review_fix_loop_driver_task_round_1/finding_2.md)

## Not fixable on this branch

None.

## Source failures

Gate `test` (`commands.test`), `exited 1`, leg `FAIL  13j devscene-flow-host tests (exit 1, 1523 s)`:

- `test_already_passing_closes_a_finding_here_and_escalates_in_every_loop_flow` (counted in `2 failed`, not named by the log; identified from the source) → Finding 1. New this round (no earlier log).
- `test_a_landed_park_point_advances_in_every_loop_flow_and_here` → Finding 2. New this round (no earlier log).
