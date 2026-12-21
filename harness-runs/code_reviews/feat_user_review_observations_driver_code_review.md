# Code Review: feat_user_review_observations_driver

## Context

**Branch:** `feat_user_review_observations_driver`
**Date:** 2026-12-21
**Reviewed:** the whole branch diff against `origin/dev`, 60 files. It covers the new `user_review_improvement_observations` graph and its `OUTER_LOOP_SCRIPTS` row (Tasks 1–2), the plugin's `R5o` skip and Done-summary rule (Tasks 3–5), and the flow host's `R5o` entry and round commit readers (Tasks 6–7). It also covers `Observations.add_closing` with its uncommitted-block drop (Task 8), `round_closing_observations.py` (Task 9), `ObservationsFunctions`' round mode (Task 10), `run_review_observations_row` with `uncommitted_call` (Task 11), and the phase-table row and agreement-check wiring (Tasks 12–13). Tasks 14–15 are the drive and interruption suites, and Tasks 16–19 are the documentation. 29 run-artifact files excluded from the reviewed diff.

**Tests:** this review ran no suite; running them is the Run gates phase's job. Every new `devscene-flow-host/tests/` file opens with its *"The rule this file exists to enforce"* header, and the new support module `review_observations_drive_run.py` opens with *"The rule this module exists to enforce"*. The new graph has everything a new flow graph must land with: its `CORE_FOR_FLOW` row and `_FUNCTION_TABLES` entry in `devscene-flow-host/tests/core_agreement.py`, its load in `test_core_agreement.py`, its listing in `package.json` → `validate:graphscene-schema`, and its `WALKER_FILES` row in `cli/test/outer-loop-scripts.test.mjs`. The new engine row has its `PHASE_TABLES` row, its `_ROW_RUNNERS` runner and its `_resolved` check. Each condition's round scoping was checked against how review files are named: per-item layer reviews take the next free `review_<n>.md` (`records/round_files.py` → `next_review_index`), so a later round's review in a shared item folder is a new path and counts as a round file.

**Pass 0 sweep:** `review-sweep.sh` exited `0` with 0 hits, so no finding came from it. **Half (b):** every new public name under `devscene-flow-host/src` (`round_closing_entries`, `round_closing_label`, `run_review_observations_row`, `uncommitted_call`, `commits_from`, `round_unit_commits`, `round_review_path`, `closing_entry`, `REVIEW_OBSERVATIONS_ENTRY`, `REVIEW_OBSERVATIONS_PHASE`, `REVIEW_OBSERVATIONS_FLOW`, `ROUND_LABEL_PREFIX`, `USER_REVIEW_FINDING_LABEL`, `DROPPED_LINE`, `NO_ROUND`) has a caller outside its defining file. **Parity:** `phases.parity` is `false`, so the parity check did not run. No task file records an `**Assumption:** ` line, and no planning round wrote an `## Incidental findings (not gating)` section. `per_task_findings_root` does not exist, so Pass 2 had nothing to reconcile.

- **`cli` — clean:** the new graph has its row in `OUTER_LOOP_SCRIPTS` with `agentInvocable: false`; `HarnessExecution.scriptDrivenPlanning`'s doc comment matches the schema's new `description`; and no sweep row hit `cli/src`.
- **`plugin` — clean:** the new text is all direct instruction: Override I's `R5o` skip, its D.2 counting steps, and the command's ledger check before retaining observations, copied from the task run's `Do` form. Citations stay `${CLAUDE_PLUGIN_ROOT}`-rooted, no `## Resolved values` token was added, and the new `Raised by:` origin was added in both lists that name these origins.

---

## Phase 2 Readiness — Ordered Fix List

1. [x] **Finding 2** — Name the round statistics and round observations rows in the README's resolved-check list _(layer: devscene-flow-host)_
2. [x] **Finding 1** — Say that a failed write lands the `R5o` tick in the observations commit, and only a refused commit reaches `tick` _(layer: devscene-flow-host, general)_

---

## Should Fix

### 1. Two documents say a failed write ticks `R5o` alone, but the graph sends it on to `commit`, which lands the tick under the observations subject
→ [finding_1.md](feat_user_review_observations_driver_code_review/finding_1.md)

### 2. The README's phase-table paragraph does not say how the round's observations row is resolved
→ [finding_2.md](feat_user_review_observations_driver_code_review/finding_2.md)

---

## Out of scope / verified-OK (intentional divergences / call-outs)

`phases.parity` is `false`: there is no reference implementation, so there is no divergence to call out.
