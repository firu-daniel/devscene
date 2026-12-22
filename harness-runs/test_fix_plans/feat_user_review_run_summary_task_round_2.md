# Test Fix Plan: feat_user_review_run_summary — task round 2

## Context

- **Branch:** `feat_user_review_run_summary`
- **Log:** `harness-runs/test_run_logs/feat_user_review_run_summary/task_round_2.log`
- **Earlier logs:** `harness-runs/test_run_logs/feat_user_review_run_summary/task_round_1.log`

**Summary:** The typecheck gate passed; the test gate failed only at `4 npm test`, where one case of `cli/test/run-test-suite.test.mjs` found no `.commit` file after a finished clean run, most likely an intermittent failure in code this branch does not change.

## Phase 2 Readiness — Ordered Fix List

This list is the **single source of truth** for the fix loop. Any `[ ]` markers elsewhere, in the per-finding files or anywhere else, are informational only.

1. [ ] **Finding 1** — Settle the missing `.commit` after a finished clean run. _(layer: cli)_

## Must Fix

### 1. Settle the missing `.commit` after a finished clean run
→ [finding_1.md](feat_user_review_run_summary_task_round_2/finding_1.md)

## Not fixable on this branch

None.

## Source failures

**Gate `typecheck`:** passed (`exited 0`). No failures.

**Gate `test`:** `exited 1`.

| Failing gate or test | Maps to | Class |
|---|---|---|
| `4 npm test` (`# pass 5179`, `# fail 1`): `not ok 2268`, ``a finished `pass` run is reused by both forms after a commit that touches only the state directory``, in `cli/test/run-test-suite.test.mjs` | Finding 1 | new this round (gate 4 passed in round 1) |

Round 1's one failure, in `13j devscene-flow-host tests`, did not recur: this round ran that gate first and it passed.
