# Architecture review — feat_user_review_statistics_driver

## Context

Branch `feat_user_review_statistics_driver`, reviewed 2026-12-21 against `origin/dev`, in implemented-solution mode (iteration 0). The diff has 62 files across the `cli`, `plugin`, `devscene-flow-host` and `general` layers. 31 run-artifact files excluded from the reviewed diff.

What the branch does: it gives a user-review round five closing ledger entries (`R5d`, `R5s`, `R5o`, `R5c`, `R5`). It adds the `user_review_branch_statistics` graph and its `OUTER_LOOP_SCRIPTS` row. It adds the round's statistics row to the flow host's user-review phase table. The new `host/review_statistics_run.py` runs that row, with `host/review_statistics_flow.py` holding its flow name. `StatisticsFunctions` now serves either engine's entry and artifact kind.

Headline: the layering holds.
- **Placement and imports:** every new module sits in the layer its work belongs to, and every import points down. Within `devscene-flow-host`, `host` imports only `host`, `records` and `graphscene`'s public surface; nothing new imports from outside the package boundary.
- **New engine row:** it comes with everything `.claude/context/devscene-flow-host.md` → `## What accompanies a new unit here` requires: its `PHASE_TABLES` row, its `_ROW_RUNNERS` runner and its step-6 resolved check.
- **New graph:** it has its `CORE_FOR_FLOW` row, its `_FUNCTION_TABLES` entry and its load in `tests/test_core_agreement.py`.
- **Constants and commits:** the new ledger id is a `Final` in `records/ledger.py`. The `statistics-update` artifact kind already exists in `cli/templates/scripts/lib/unit-commit-lib.sh` → `ucl_artifact`.

One Should Fix: the flow host's conventions document lists which rows receive the `row_ran` in-memory fact, and that list now leaves out the new row.

## Phase 2 Readiness — Ordered Fix List

1. [x] **Finding 1** — List the round statistics row as a `row_ran` recipient in the flow host's conventions document _(layer: general)_

## Should Fix

### 1. The flow host's in-memory-facts rule does not list the round statistics row as a `row_ran` recipient
→ [finding_1.md](feat_user_review_statistics_driver_arch_review/finding_1.md)
