# Test Fix Plan: feat_terminal_task_planning_on_graphs — task round 2

## Context

- **Branch:** `feat_terminal_task_planning_on_graphs`
- **Test log:** `harness-runs/test_run_logs/feat_terminal_task_planning_on_graphs/task_round_2.log`
- **Summary:** the typecheck gate passed; the test gate failed on the same `cli` test as round 1, case (n) of the sandboxed-gates launcher suite, because round 1's fix was never applied: its unit closed as already passing on one single-file run.

## Phase 2 Readiness — Ordered Fix List

This list is the **single source of truth** for the fix loop; `[ ]` markers elsewhere are informational only.

1. [ ] **Finding 1** — Add the missing placeholder-sweep wait to `launchClone`. _(layer: cli)_

## Must Fix

### 1. Add the missing placeholder-sweep wait to `launchClone`

→ [finding_1.md](feat_terminal_task_planning_on_graphs_task_round_2/finding_1.md)

## Not fixable on this branch

None.

## Source failures

- Gate `test` (`commands.test`), gate 4 `npm test`: `(n) a redirected XDG_STATE_HOME or HOME does not choose the clone's profile` — Finding 1. Class: persisting (it failed in round 1's full suite; in round 2 it passed the focused single-file run and failed the full suite).
