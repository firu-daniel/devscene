# Architecture review — feat_driver_test_fix_plan

## Context

Branch `feat_driver_test_fix_plan`, reviewed 2026-12-11 against `origin/dev...HEAD`. The diff moves Phase G's G.2–G.3 onto the run driver. It covers 31 files across `cli` (the `task_run_gates` graph template and one test), `devscene-flow-host` (the new `host/gates_dispatch.py`, `host/gates_parks.py` and `host/gates_templates/`, plus `host/gate_rounds.py`, `host/run_gates.py`, `host/run_gates_run.py`, `host/engine_run.py`, `records/gate_lane.py`, `records/test_fix_plans.py` and their suites), `plugin` (the core's G.2 split, `AUTONOMOUS_FLOW.md`, `architecture-reviewer.md`) and `general` (`docs/flow-graph-walker.md`, `docs/watcher.md`). 24 run-artifact files excluded from the reviewed diff.

Headline: the layering holds. Imports point down (`host` over `records`); `graphscene` is reached only through its public surface; `records` imports neither `host` nor `graphscene`. The new function node `commit_test_fix_plan` has its function-table row and its `error` edge to a self-resuming interrupt, and the new path readers sit in `records` with `Final` directory constants. Every new module and test file carries its docstring rule. One placement defect remains: `host/gate_rounds.py` reads the clarification record's file-name shape itself rather than through the `records` module that owns it. One Should Fix records park prose that is still joined in code rather than held in the new package-data templates.

## Phase 2 Readiness — Ordered Fix List

1. [x] **Finding 1** — Move the answer-pair derivation out of `host/gate_rounds.py` into `records/review_park.py` _(layer: devscene-flow-host)_
2. [ ] **Finding 2** — Move the fixed park prose of `host/gates_parks.py` into its `gates_templates/` files _(layer: devscene-flow-host)_

## Must Fix

### 1. Move the answer-pair derivation out of `host/gate_rounds.py` into `records/review_park.py`
→ [finding_1.md](feat_driver_test_fix_plan_arch_review/finding_1.md)

## Should Fix

### 2. Move the fixed park prose of `host/gates_parks.py` into its `gates_templates/` files
→ [finding_2.md](feat_driver_test_fix_plan_arch_review/finding_2.md)
