# Code Review: feat_done_summary_driver

## Context

**Branch:** `feat_done_summary_driver`
**Date:** 2026-12-16
**Reviewed:** the whole branch diff against `origin/dev`, 52 files. In `devscene-flow-host`: the `RUN_COMPLETE_ENTRY` constant and its flip, push and phase-table rows; `host/completion_check.py`; `host/run_complete_park.py` with its `run_complete_templates/incomplete_park.md`; `host/summary_script.py`; `host/run_complete_step.py`; `host/run_complete_run.py`; the `engine_run.py` runner and resolved check; the `Observations.put_back` fix and its use in `observations_step.py`; and their suites. In `cli`: the shipped `task_run_complete.graph.json` and its `OUTER_LOOP_SCRIPTS` row, the watcher's `PLANNING_DRIVER_REVIEW_ENTRIES` gaining `D`, and the `scriptDrivenPlanning` model wording. In `devscene-run-report`: the summary's outcome leaving `D` out. In `plugin`: the orchestration core's Phase D and `AUTONOMOUS_FLOW.md`. In `general`: the schema description, `package.json` → `validate:graphscene-schema`, `docs/config.md`, `docs/development.md`, `docs/flow-graph-walker.md` and `docs/watcher.md`. 37 run-artifact files excluded from the reviewed diff.

**Tests.** Every new module has its own suite, and each suite's header opens with the rule it enforces: `test_completion_check.py`, `test_summary_script.py`, `test_run_complete_step.py`, `test_run_complete_run.py` and `test_run_complete_drive.py`. The new graph has its `CORE_FOR_FLOW` row, its `_FUNCTION_TABLES` entry, its `_OWED_PARK` tick entry and its load in `test_core_agreement.py`. The new engine row has its `PHASE_TABLES` row, its `_ROW_RUNNERS` entry and its `_function_row_resolved` check. The graph is listed in `validate:graphscene-schema` (gate `3g`). This review ran no suite; whether the suites pass is the Run gates phase's to establish.

**Pass 0.** The sweep (`review-sweep.sh`) exited `0`, with 0 hits and so 0 findings from it. The new-exported-symbol caller check found a caller outside its defining module for every new function and class: `check_completion`, `completion_detail`, `incomplete_park`, `write_summary`, `RunCompleteFunctions`, `RUN_COMPLETE_FUNCTIONS`, `run_run_complete_row`, `RUN_COMPLETE_PHASE` and `Observations.put_back`. Parity: `phases.parity` is `false`, so no parity cross-check ran. Pass 2 had nothing to reconcile: the per-unit findings root `harness-runs/task_plan_point_reviews/feat_done_summary_driver_task_plan/` does not exist. The branch records no `**Assumption:**` line and its planning rounds record no incidental findings.

**Clean layers.**
- `cli`: the shipped-table row with `agentInvocable: false`, the watcher mirror and its header comment kept in step with `records/ledger.py`, the model description matching the schema's, and the byte-for-byte landing test extended.
- `plugin`: no adopter literal, `${CLAUDE_PLUGIN_ROOT}`-rooted citations, and the core's change kept to the driver-path paragraph.
- `devscene-run-report`: the `records` reader still decides no wording, the ledger id is imported from `devscene_flow_host.records.ledger`, and its own suite case was added.

---

## Phase 2 Readiness — Ordered Fix List

1. [x] **Finding 1** — State that the `D` tick's `ledger-flip` commit leaves a staged, never-committed summary uncommitted, in the run-complete docstring and its decision record _(layer: devscene-flow-host, general)_

---

## Should Fix

### 1. The run-complete step's docstring and its decision record say the `D` tick commit carries a summary left staged; the `ledger-flip` commit carries only the ledger
→ [finding_1.md](feat_done_summary_driver_code_review/finding_1.md)

---

## Out of scope / verified-OK (intentional divergences / call-outs)

`phases.parity` is `false`, so there is no reference implementation to diverge from and this section holds no item.
