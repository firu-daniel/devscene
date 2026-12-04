# Test Fix Plan: feat_setup_ledger — task round 1

## Context

- **Branch:** `feat_setup_ledger`
- **Test log:** `harness-runs/test_run_logs/feat_setup_ledger/task_round_1.log`
- **Summary:** The typecheck gate passed, and the test gate failed on exactly one check — `run-gates` gate `6a no machine paths` — because two research briefs under `docs/run-state-record-research/` name absolute home-directory paths.

The log also reports `13d` (Python container tests) and `14d` (zizmor) as `SKIPPED`, and lists gates the script cannot run. These are neither failures nor passes and yield no finding.

## Phase 2 Readiness — Ordered Fix List

This list is the **single source of truth** for the fix loop: the loop walks only the entries below, top to bottom. `[ ]` markers anywhere else, including the sub-step bullets in the per-finding files, are informational only.

1. [ ] **Finding 1** — Replace the absolute checkout paths in the run-state-record research briefs. _(layer: general)_

## Must Fix

### 1. Replace the absolute checkout paths in the run-state-record research briefs

→ [finding_1.md](feat_setup_ledger_task_round_1/finding_1.md)

## Not fixable on this branch

None.

## Source failures

- **Gate `typecheck`** (`commands.typecheck`): exited 0, so no failure.
- **Gate `test`** (`commands.test`): exited 1. It names one failing check:
  - `6a no machine paths` → **Finding 1**. Class: round 1, so there is no earlier log to classify it against.
