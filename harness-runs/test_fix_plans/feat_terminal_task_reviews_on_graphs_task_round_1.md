# Test Fix Plan: feat_terminal_task_reviews_on_graphs — task round 1

## Context

- **Branch:** `feat_terminal_task_reviews_on_graphs`
- **Test log:** `harness-runs/test_run_logs/feat_terminal_task_reviews_on_graphs/task_round_1.log`
- **Summary:** the typecheck gate passed; the test gate failed on one `devscene-flow-host` test, whose planted kill hit the driver while it was still writing its observations file.

## Phase 2 Readiness — Ordered Fix List

This list is the **single source of truth** for the fix loop; `[ ]` markers elsewhere are informational only.

1. [x] **Finding 1** — Make the headless cut wait for the ended sessions' rows. _(layer: devscene-flow-host)_

## Must Fix

### 1. Make the headless cut wait for the ended sessions' rows

→ [finding_1.md](feat_terminal_task_reviews_on_graphs_task_round_1/finding_1.md)

## Not fixable on this branch

None.

## Source failures

- Gate `test` (`commands.test`), leg 13j `devscene-flow-host tests`: `test_a_headless_drive_killed_at_an_agent_is_taken_up_by_a_session[task-plan-reviewer-1-wrote]` — Finding 1. Class: new this round (first round, no earlier log).
