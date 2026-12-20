# Architecture review — feat_user_review_ui_test_plan_driver

## Context

Branch `feat_user_review_ui_test_plan_driver`, reviewed 2026-12-20 against `origin/dev...HEAD`: 65 files across the `cli`, `devscene-flow-host`, `plugin` and `general` layers. They add the `user_review_ui_test_plan` graph and the UI-test plan row of the user-review engine to the run driver. 29 run-artifact files excluded from the reviewed diff.

**Conclusion:** the layering holds.
- **`records`:** the one new module, `ui_test_plan_parks.py`, reads clarification records and imports only `records`.
- **`host`:** the new modules (`ui_test_plan_dispatch.py`, `ui_test_plan_step.py`, `ui_test_plan_exits.py`, `ui_test_plan_run.py`, `open_ui_test_update.py`) import only `host`, `records` and `graphscene`'s root.
- **The host's own record:** `open_ui_test_update/` under `.flow_walker_state/` is written whole, under `RefusalStore`'s lock, with its directory a `Final`.
- **Park and prompt prose:** templates under `host/ui_test_plan_templates/`, read through `importlib.resources`.
- **Commits:** only through `commit_artifact` (`ui-test-plan`, `ledger-flip`).
- **The new engine row:** its `PHASE_TABLES` row, its `_ROW_RUNNERS` runner and its `_resolved` arm are all present.
- **The new graph:** it has its `CORE_FOR_FLOW` / `_FUNCTION_TABLES` entries and its load in `test_core_agreement.py`, and it is listed in `OUTER_LOOP_SCRIPTS`, the `outer-loop-scripts` file table and `validate:graphscene-schema`. The self-adopted `scripts/flows/` copy is byte-identical.

**One state-placement finding:** `EngineRequest.row_ran` is a third fact passed between phases in memory. The flow host's conventions document allows only two.

## Phase 2 Readiness — Ordered Fix List

1. [ ] **Finding 1** — Name `EngineRequest.row_ran` in the flow host's rule on facts that pass between phases in memory _(layer: general)_

## Must Fix

### 1. Name `EngineRequest.row_ran` in the flow host's rule on facts that pass between phases in memory
→ [finding_1.md](feat_user_review_ui_test_plan_driver_arch_review/finding_1.md)
