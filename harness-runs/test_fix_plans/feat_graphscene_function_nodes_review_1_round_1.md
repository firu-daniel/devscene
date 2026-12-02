# Test Fix Plan: feat_graphscene_function_nodes — review_1 round 1

## Context

- **Branch:** `feat_graphscene_function_nodes`
- **Test log:** `harness-runs/test_run_logs/feat_graphscene_function_nodes/review_1_round_1.log`
- **Summary:** The typecheck gate passed and the test gate failed on one leg only, gate 6a (no machine paths), because a committed architecture-review artifact carries an absolute path into the home directory.

## Phase 2 Readiness — Ordered Fix List

This list is the **single source of truth** for the fix loop: it is walked top-to-bottom and the first `[ ]` entry is the next unit of work. `[ ]` markers anywhere else, in this index or in the per-finding files, are informational only.

1. [ ] **Finding 1** — Replace the absolute plugin path in the architecture user-review review_0.md. _(layer: general)_

## Must Fix

### 1. Replace the absolute plugin path in the architecture user-review review_0.md

→ [finding_1.md](feat_graphscene_function_nodes_review_1_round_1/finding_1.md)

## Not fixable on this branch

None.

## Source failures

- **Gate `typecheck`** (`commands.typecheck`) — exited 0; no failure.
- **Gate `test`** (`commands.test`) — exited 1 (`run-gates: 1 failed, 30 passed`):
  - `6a no machine paths` → **Finding 1** — new this round (no earlier-round log was named).

The legs the log reports `SKIPPED` (13d, 14d) and the gates listed under `== gates this script cannot run` are neither failures nor passes and yield no finding.
