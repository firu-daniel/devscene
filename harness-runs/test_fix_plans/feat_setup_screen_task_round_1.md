# Test Fix Plan: feat_setup_screen — task round 1

## Context

- **Branch:** `feat_setup_screen`
- **Log:** `harness-runs/test_run_logs/feat_setup_screen/task_round_1.log`
- **Summary:** The typecheck gate passed and the test gate failed on one sub-gate only — `6a no machine paths` — because the tracked research brief `docs/studio-manager-edition-research/_linear_brief.md` names two checkouts by absolute home-directory path.

The `SKIPPED` sub-gates `13d` (container tests, not opted in) and `14d` (zizmor not available) and the gates the script lists as unable to run are neither failures nor passes and yield no finding.

## Phase 2 Readiness — Ordered Fix List

This list is the **single source of truth** for the fix loop: it is walked top to bottom, and the first `[ ]` entry is the next unit. Any `[ ]` marker elsewhere in this plan or its per-finding files is informational only.

1. [x] **Finding 1** — Replace the absolute home-directory paths in the Linear research brief with sibling-relative ones. _(layer: general)_

## Must Fix

### 1. Replace the absolute home-directory paths in the Linear research brief with sibling-relative ones

→ [finding_1.md](feat_setup_screen_task_round_1/finding_1.md)

## Not fixable on this branch

None.

## Source failures

- **Gate `typecheck`** (`commands.typecheck`) — exited 0; no failure.
- **Gate `test`** (`commands.test`) — exited 1:
  - `6a no machine paths` (gate 6 — self-containment) → **Finding 1**. Class: first round — no earlier log to compare against.
