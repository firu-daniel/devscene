# Test Fix Plan: feat_terminal_task_reviews_on_graphs — task round 2

## Context

- **Branch:** `feat_terminal_task_reviews_on_graphs`
- **Test log:** `harness-runs/test_run_logs/feat_terminal_task_reviews_on_graphs/task_round_2.log`
- **Summary:** the typecheck gate passed; the test gate failed only at `4 npm test`, where one case of `cli/test/run-test-suite.test.mjs` found no `.commit` file after a finished clean run.

## Phase 2 Readiness — Ordered Fix List

This list is the **single source of truth** for the fix loop; `[ ]` markers elsewhere are informational only.

1. [ ] **Finding 1** — Retry a failed git call before leaving `.commit` unwritten. _(layer: cli, general)_

## Must Fix

### 1. Retry a failed git call before leaving `.commit` unwritten

→ [finding_1.md](feat_terminal_task_reviews_on_graphs_task_round_2/finding_1.md)

## Not fixable on this branch

None.

## Source failures

- Gate `test` (`commands.test`), leg `4 npm test`: ``not reused after HEAD moved: the run form starts a fresh run, whose `.commit` names the new HEAD`` — Finding 1. Class: new this round (leg 4 passed in round 1).
