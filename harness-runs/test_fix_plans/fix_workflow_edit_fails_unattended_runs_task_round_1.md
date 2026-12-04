# Test Fix Plan: fix_workflow_edit_fails_unattended_runs — task round 1

## Context

- **Branch:** `fix_workflow_edit_fails_unattended_runs`
- **Log:** `harness-runs/test_run_logs/fix_workflow_edit_fails_unattended_runs/task_round_1.log`
- **Summary:** The typecheck gate passed; the test gate failed on exactly one leg, gate 6a (no machine paths), because two tracked research briefs under `docs/run-state-record-research/` name absolute home-directory checkout paths; every other gate passed or was skipped by design.

## Phase 2 Readiness — Ordered Fix List

This list is the **single source of truth** for the fix loop. Any `[ ]` markers elsewhere in this plan are informational only.

1. [ ] **Finding 1** — Remove absolute machine paths from the run-state-record research briefs. _(layer: general)_

## Must Fix

### 1. Remove absolute machine paths from the run-state-record research briefs

→ [finding_1.md](fix_workflow_edit_fails_unattended_runs_task_round_1/finding_1.md)

## Not fixable on this branch

None.

## Source failures

- **Gate `typecheck`** (`commands.typecheck`) — exited 0; no failure.
- **Gate `test`** (`commands.test`) — exited 1, from one failing leg:
  - `6a no machine paths` → **Finding 1**. Class: new this round (first round; no earlier logs).
