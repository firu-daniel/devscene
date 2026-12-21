# Code Review: feat_user_review_statistics_driver

## Context

**Branch:** `feat_user_review_statistics_driver`
**Date:** 2026-12-21
**Reviewed:** the whole branch diff against `origin/dev`, 63 files in five segments.
- The `cli` layer: the `user_review_branch_statistics` graph and its `OUTER_LOOP_SCRIPTS` row, `hr_ledger_phases`' five round closing entries, the descriptions, and the watcher, progress and ledger-phase suites.
- The `plugin` layer: the canonical ledger document, the user-review core and autonomous fork, the observations and digest modules, the start command and `AUTONOMOUS_FLOW.md`.
- The `devscene-flow-host` layer: the `R5s` entry, the round ledger template, `StatisticsFunctions`' entry, artifact and `require_change`, `run_review_statistics_row` with its re-entry rule, `unfinished_statistics_paths`, the phase-table row and its runner, the agreement checks, and the drive and interruption suites.
- The `general` layer: `package.json`, the schema description, `schemas/README.md` and the `docs/` pages.

33 run-artifact files excluded from the reviewed diff.

**Tests.** Every new module and test file carries its rule header. The new graph has its `CORE_FOR_FLOW` row, its `_FUNCTION_TABLES` entry and its load in `test_core_agreement.py`. The new engine row has its `PHASE_TABLES` row, its `_ROW_RUNNERS` runner and its `_resolved` arm. No new test reads a tree, so no `treeGuards` entry is owed. Whether the suites pass is the Run gates phase's to establish. This review ran one gate script, `npm run validate:graphscene-schema`, which exited 2 (Finding 1).

**Pass 0.** The sweep (`review-sweep.sh`) exited 0 with no hits, so no finding came from it. The new-exported-symbol caller check found a caller outside its defining module for every new name: `run_review_statistics_row`, `unfinished_statistics_paths`, `REVIEW_STATISTICS_PHASE`, `REVIEW_STATISTICS_ENTRY`, `REVIEW_STATISTICS_FLOW`, `statistics_executor`, `STATISTICS_UPDATE_ARTIFACT` and `REWRITE_LINE`.

**Parity.** `phases.parity` is `false`, so nothing was checked for parity.

**Clean layer.** The `devscene-flow-host` layer, the one touched layer with no finding, came back clean against `.claude/context/devscene-flow-host.md`:
- imports point down, and `host/review_statistics_flow.py` imports nothing from the package;
- the new constants are `Final`s in their owning modules, and the ledger id `REVIEW_STATISTICS_ENTRY` is in `records/ledger.py`;
- every new module carries *"The rule:"* and *"Deliberately not covered"*;
- `commit_statistics` reaches the wrapper only through `--artifact statistics-update --flip R5s`, a kind `unit-commit-lib.sh` → `ucl_artifact` defines;
- `run_single_row`'s new `worked_in_this_drive` defaults to `first_exempt=True` for every task row, so a task run behaves as before;
- the new engine row's "what must land with it" items are present.

**Pass 2.** The per-unit findings root `harness-runs/task_plan_point_reviews/feat_user_review_statistics_driver_task_plan/` does not exist, so Pass 2 carried nothing over.

---

## Phase 2 Readiness — Ordered Fix List

1. [x] **Finding 1** — Restore the space before `-d` after the new graph in `validate:graphscene-schema` _(layer: general)_
2. [x] **Finding 3** — Drop the run-driver aside from Override D's trigger _(layer: plugin)_
3. [x] **Finding 2** — Drop the `R5o` restatement from Override G's resume rule _(layer: plugin)_
4. [x] **Finding 4** — Make the watcher's gates-passed round hand-off `next: R5o` _(layer: cli)_

---

## Must Fix

### 1. `validate:graphscene-schema` lost a space before `-d`, so gate 3's leg `3g` exits 2 and validates no graph
→ [finding_1.md](feat_user_review_statistics_driver_code_review/finding_1.md)

### 2. Override G's resume rule restates, for `R5o`, the case the clause before it already settles
→ [finding_2.md](feat_user_review_statistics_driver_code_review/finding_2.md)

### 3. Override D's trigger carries an aside about the run driver that changes nothing the session does
→ [finding_3.md](feat_user_review_statistics_driver_code_review/finding_3.md)

---

## Should Fix

### 4. The watcher suite still tests a round handed off at `next: R5`, which the driver can no longer produce
→ [finding_4.md](feat_user_review_statistics_driver_code_review/finding_4.md)

---

## Out of scope / verified-OK (intentional divergences / call-outs)

Empty: `phases.parity` is `false`.
