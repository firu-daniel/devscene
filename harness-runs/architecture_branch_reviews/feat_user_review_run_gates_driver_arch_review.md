# Architecture review — feat_user_review_run_gates_driver

## Context

Branch `feat_user_review_run_gates_driver`, reviewed 2026-12-21 against `origin/dev`. The review covered 69 changed files across the `devscene-flow-host`, `cli`, `plugin` and `general` layers. 30 run-artifact files were excluded from the reviewed diff.

What was reviewed:

- **`devscene-flow-host`:** the new `records/round_parks.py`, `host/open_review_gates.py`, `host/review_gates_run.py` and `host/review_gates_exits.py`; the gate-key and entry parameters added to the Run gates functions, prompts, executor and parks; the new `REVIEW_RUN_GATES_PHASE` row with its `_ROW_RUNNERS` runner and `_resolved` check; and the suite, including the `core_agreement.py` `CORE_FOR_FLOW`/`_FUNCTION_TABLES` rows.
- **`cli`:** the `user_review_run_gates.graph.json` template with its `OUTER_LOOP_SCRIPTS` row, the watcher and the README text.
- **`plugin`:** the hand-off prose.
- **`general`:** the documentation, the `validate:graphscene-schema` listing and this repository's byte-identical script copies.

Headline: every new file sits in its correct layer. Imports point down only (`commands` → `host` → `records`), `records` never imports `graphscene`, and the flow host reaches GraphScene only through its public surface. Every item a new module, engine row or flow graph must bring with it is present. One Should Fix remains: the user-review exits module copies the task run's Run gates park assembly instead of importing it.

## Phase 2 Readiness — Ordered Fix List

1. [ ] **Finding 1** — Give the Run gates park assembly one owner instead of a copy per engine _(layer: devscene-flow-host)_

## Should Fix

### 1. Give the Run gates park assembly one owner instead of a copy per engine
→ [finding_1.md](feat_user_review_run_gates_driver_arch_review/finding_1.md)
