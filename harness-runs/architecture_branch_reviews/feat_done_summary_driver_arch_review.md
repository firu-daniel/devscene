# Architecture review — feat_done_summary_driver

## Context

Branch `feat_done_summary_driver`, reviewed 2026-12-16, implemented-solution mode (insertion point 2, iteration 0), diff base `origin/dev`. Reviewed: the 52 changed files of `git diff origin/dev...HEAD`, outside the run artifacts, grouped into five segments. (1) `devscene-flow-host` source: the new `host` modules `completion_check.py`, `summary_script.py`, `run_complete_park.py`, `run_complete_step.py` and `run_complete_run.py`, the `run_complete_templates/incomplete_park.md` template, `RUN_COMPLETE_ENTRY` in `records/ledger.py`, and the edits to `engine_run.py`, `phases.py`, `call_failures.py`, `commit_points.py`, `entry_ticks.py`, `observations.py`, `observations_step.py` and `commands/run_driver.py`. (2) The `devscene-flow-host` suite, including `core_agreement.py` and the new test files. (3) `devscene-run-report`: `records/task_run_phases.py` and the `commands/run_summary.py` docstring. (4) `cli`: the `task_run_complete.graph.json` flow, its `OUTER_LOOP_SCRIPTS` row, the watcher's `PLANNING_DRIVER_REVIEW_ENTRIES` mirror, and the `model.ts` doc comment. (5) The `plugin` and `general` prose: the orchestration core, `AUTONOMOUS_FLOW.md`, the `docs/` pages, the schema description and the root `package.json` validate list. 36 run-artifact files excluded from the reviewed diff.

Headline: **no architecture finding.** Every new module sits in the `host` internal layer, and its imports point only down to `records`, across to other `host` modules, or to `graphscene`'s public surface. `run_complete_park.py` imports nothing from `host`, so `call_failures.py` takes it without a cycle. The flow host reaches the run summary only as a process: it runs the main checkout's `run-summary.sh` and never imports `devscene_run_report`. `devscene-run-report` still imports only `devscene_flow_host.records` (`RUN_COMPLETE_ENTRY` from `records/ledger.py`). The park prose ships as a `<area>_templates/` file read through `importlib.resources`.

Every item the conventions documents require to accompany the new units is present:
- **The new engine row** (`.claude/context/devscene-flow-host.md` → `## What accompanies a new unit here`) has its `PHASE_TABLES` row, its `_ROW_RUNNERS` entry and its `_function_row_resolved` check.
- **The new flow graph** has its `CORE_FOR_FLOW` row, its `_FUNCTION_TABLES` entry and its load in `test_core_agreement.py`. Every function node has an `error` edge to `<ask>` resuming at itself, and `tick`'s `landed_wrong` edge is in `_OWED_PARK`.
- **The shipped graph** (`.claude/context/cli.md`; `.claude/context/conventions.md` → `## What accompanies a new unit of each kind`) has its shipped-table row and its `validate:graphscene-schema` leg.
- **Every new module and test file** opens with its rule docstring and a header that states what it leaves out.

## Phase 2 Readiness — Ordered Fix List

No findings.
