# Architecture review — feat_phase_d_statistics_driver

## Context

Branch `feat_phase_d_statistics_driver`, reviewed 2026-12-14 against `origin/dev`: 54 changed files across the `cli`, `plugin`, `devscene-flow-host` and `general` layers. 25 run-artifact files excluded from the reviewed diff. The layering holds. The new host modules sit in `host`, the new ledger id in `records/ledger.py`, the graph in `cli/templates/scripts/flows/`, and the Phase D rules in their owning plugin documents. Imports point down only, and GraphScene is reached through its public surface. The items a new graph, engine row and function node must bring are present: `OUTER_LOOP_SCRIPTS`, `PHASE_TABLES`, `_ROW_RUNNERS`, the resolved check, `CORE_FOR_FLOW`, `_FUNCTION_TABLES`, the `error` edges, the schema validation entry and the suites. There is no Must Fix. Both findings are Should Fix: `host/statistics_step.py` adds a second copy of something the `host` layer already has.

## Phase 2 Readiness — Ordered Fix List

1. [ ] **Finding 1** — Use one line-flattening helper in the flow host _(layer: devscene-flow-host)_
2. [ ] **Finding 2** — Share the ref-lock retry of an artifact commit _(layer: devscene-flow-host)_

## Should Fix

### 1. `_one_line` is a second, divergent helper under a name `observations.py` already uses

→ [finding_1.md](feat_phase_d_statistics_driver_arch_review/finding_1.md)

### 2. The ref-lock retry of an artifact commit is copied from `graph_change.py` instead of shared

→ [finding_2.md](feat_phase_d_statistics_driver_arch_review/finding_2.md)
