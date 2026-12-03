# Test Fix Plan: feat_launch_preflight — task round 1

## Context

- **Branch:** `feat_launch_preflight`
- **Test log:** `harness-runs/test_run_logs/feat_launch_preflight/task_round_1.log`
- **Summary:** The typecheck gate passed and the test gate failed on exactly one of its 31 graded units, gate 6a (no machine paths), because three tracked research documents under `docs/studio-manager-edition-research/` name absolute sibling-checkout paths under the home directory.

## Phase 2 Readiness — Ordered Fix List

This list is the **single source of truth** for the fix loop: it is walked top to bottom and only these entries are iteration targets. Any `[ ]` marker elsewhere in this index or in a per-finding file is informational only.

1. [x] **Finding 1** — Remove machine paths from the studio-manager-edition research docs. _(layer: general)_

## Must Fix

### 1. Remove machine paths from the studio-manager-edition research docs

→ [finding_1.md](feat_launch_preflight_task_round_1/finding_1.md)

## Not fixable on this branch

None.

## Source failures

- **Gate `typecheck`** (`commands.typecheck`) — exited 0; no failure.
- **Gate `test`** (`commands.test`) — exited 1, `run-gates: 1 failed, 30 passed`:
  - `6a no machine paths` → **Finding 1**. Class: new this round (round 1; no earlier log to compare against).
- Not failures, and yielding no finding: `13d Python container tests` and `14d zizmor over the rendered workflows`, both reported `SKIPPED` by the gate script.
