# Test Fix Plan: fix_run_analytics_driver_time — task round 2

## Context

- **Branch:** `fix_run_analytics_driver_time`
- **Log:** `harness-runs/test_run_logs/fix_run_analytics_driver_time/task_round_2.log`, with its timing sidecar `harness-runs/test_run_logs/fix_run_analytics_driver_time/task_round_2.full.tests.tsv`.
- **Earlier logs:** `harness-runs/test_run_logs/fix_run_analytics_driver_time/task_round_1.log`.
- **Summary:** the typecheck gate passed, and the test gate failed only at run-gates gate 4, where one file, `cli/test/gate12-sandbox-round-grade.test.mjs`, hit the runner's 1800000 ms file timeout (`# pass 4892`, `# fail 0`, `# cancelled 1`).

Every test file that failed in round 1 passed this round, both in the focused run and in the full suite. That includes the branch's own new suite, `cli/test/watcher-work-intervals.test.mjs`.

## Phase 2 Readiness — Ordered Fix List

This list is the **single source of truth** for the fix loop: its entries, in this order, are the units the loop walks. `[ ]` markers elsewhere in this plan are informational only.

1. [x] **Finding 1** — Bound the grade suite's driver calls so a hang fails one case, not the whole file. _(layer: cli)_

## Must Fix

### 1. Bound the grade suite's driver calls so a hang fails one case, not the whole file

→ [finding_1.md](fix_run_analytics_driver_time_task_round_2/finding_1.md)

## Not fixable on this branch

None.

## Source failures

**Gate `typecheck` (commands.typecheck)** — `exited 0`. No failures.

**Gate `test` (commands.test)** — `exited 1`:

| Failure | Maps to | Class |
|---|---|---|
| 65 `test/gate12-sandbox-round-grade.test.mjs` (file timeout) | Finding 1 | new this round (the file passed in round 1) |
| run-gates gate 4 `npm test` (exit 1), the aggregate of the row above | Finding 1 | persisting as a gate, with a different cause: none of round 1's failing files failed again |
