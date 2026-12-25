# Test Fix Plan: feat_terminal_task_planning_on_graphs — task round 1

## Context

- **Branch:** `feat_terminal_task_planning_on_graphs`
- **Test log:** `harness-runs/test_run_logs/feat_terminal_task_planning_on_graphs/task_round_1.log`
- **Summary:** the typecheck gate passed; the test gate failed on one `cli` test, case (n) of the sandboxed-gates launcher suite, whose second launch was predicted before the first launch's placeholders were swept.

## Phase 2 Readiness — Ordered Fix List

This list is the **single source of truth** for the fix loop; `[ ]` markers elsewhere are informational only.

1. [ ] **Finding 1** — Make `launchClone` wait for the placeholder sweep. _(layer: cli)_

## Must Fix

### 1. Make `launchClone` wait for the placeholder sweep

→ [finding_1.md](feat_terminal_task_planning_on_graphs_task_round_1/finding_1.md)

## Not fixable on this branch

None.

## Source failures

- Gate `test` (`commands.test`), gate 4 `npm test`: `(n) a redirected XDG_STATE_HOME or HOME does not choose the clone's profile` — Finding 1. Class: new this round (first round, no earlier log).
