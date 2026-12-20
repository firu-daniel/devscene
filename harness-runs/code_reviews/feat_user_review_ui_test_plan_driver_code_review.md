# Code Review: feat_user_review_ui_test_plan_driver

## Context

**Branch:** `feat_user_review_ui_test_plan_driver`
**Date:** 2026-12-20
**Reviewed:** the whole diff `origin/dev...HEAD`, 65 files across the `cli`, `devscene-flow-host`, `plugin` and `general` layers. 31 run-artifact files excluded from the reviewed diff. The branch moves a headless user-review round's UI-test plan update (QA.0, ledger entry `RU`) from the engine session to the run driver. It adds:

- the graph `user_review_ui_test_plan`, and its byte-identical self-adopted copy;
- the `host` modules `ui_test_plan_dispatch.py`, `ui_test_plan_step.py`, `ui_test_plan_exits.py`, `ui_test_plan_run.py` and `open_ui_test_update.py`, with their park templates;
- the `records` reader `ui_test_plan_parks.py`;
- the user-review engine's third `PHASE_TABLES` row;
- the watcher's hand-off wording, the plugin's hand-off text, and the developer and adopter documentation.

Pass 2 had nothing to reconcile: the per-unit findings root `harness-runs/task_plan_point_reviews/feat_user_review_ui_test_plan_driver_task_plan/` does not exist.

**Headline conclusions.**

- **Tests.** Every new module ships its own suite. Whole drives are covered by `test_user_review_ui_test_plan_drive.py` and `test_user_review_ui_test_plan_interruptions.py`. The graph is held to the plugin core by `core_agreement.py`, including the new check 21 `update-tick`. The launch is covered by `cli/test/watcher-planning-driver.test.mjs`. This review ran no suite: whether they pass is Run gates' to establish.
- **Pass 0 (a).** `review-sweep.sh` exited 1 with 2 hits, both the `Machine path` class, in `devscene-flow-host/tests/test_ui_test_plan_exits.py`. Both are the fictional `/home/someone` path used as test data for the machine-path scrub, which that class's text exempts. 0 became findings.
- **Pass 0 (b).** Every new public callable has a caller in `devscene-flow-host/src` outside its defining file, so no feature is left unwired.
- **`devscene-flow-host` required companions.** Every row of `.claude/context/devscene-flow-host.md` → `## What accompanies a new unit here` that covers a unit in this diff was checked member by member. No row needed a finding:
  - **The new engine row.** Its `host/phases.py` → `PHASE_TABLES` row. Its `engine_run.py` → `_ROW_RUNNERS` runner, `UI_TEST_PLAN_PHASE.flow: _run_ui_test_plan_row`. Its resolved check in `_resolved`, which routes the row to `_function_row_resolved(..., UI_TEST_PLAN_ENTRY, call_is_open=True)`.
  - **The new flow graph.** Its `tests/core_agreement.py` → `CORE_FOR_FLOW` row, mapping `UI_TEST_PLAN_FLOW` to `plugin/instructions/user_review_fixes_instructions_core.md`. Its `_FUNCTION_TABLES` entry, `UI_TEST_PLAN_FLOW: UI_TEST_PLAN_FUNCTIONS`. Its load in `tests/test_core_agreement.py`, `user_review_ui_test_plan.graph.json`.
  - **The graph's three function nodes** (`commit_update`, `commit_questions`, `tick`):
    - Check 11 `function-bound`: each node's function, `commit_ui_test_update`, `commit_ui_test_questions` or `tick_ui_test_update`, is a key of `host/ui_test_plan_step.py` → `UI_TEST_PLAN_FUNCTIONS`, and each is declared in `vocabulary.functions`.
    - Check 12 `function-failure-resumes`: each node's `error` edge binds `<ask>` and resumes at the node itself.
    - Check 14 `function-park-resumes`: all three are commit functions. Each is in `tests/core_agreement.py` → `_OWED_PARK` as owing `LANDED_WRONG_OUTCOME` (`COMMIT_UI_TEST_UPDATE`, `COMMIT_UI_TEST_QUESTIONS`, `TICK_UI_TEST_UPDATE`), and each node's `landed_wrong` edge binds `<ask>` resuming at itself.
    - `core_agreement.py` runs `_function_bound_violations`, `_function_failure_violations` and `_function_park_violations` over every loaded graph, this one included.
  - **The three templates a `host` step renders.** `not_done.md`, `plan_changed.md` and `questions.md` sit under `host/ui_test_plan_templates/`. `host/ui_test_plan_exits.py` reads them through `importlib.resources` → `files("devscene_flow_host.host") / UI_TEST_PLAN_TEMPLATE_DIRECTORY / name`.
  - **The record reader `records/ui_test_plan_parks.py`.**
    - Its `UI_TEST_PLAN_PARK_LINE: Final` constant.
    - A docstring stating "No bash reader of this line exists".
    - `RecordError` cases: none are owed in `tests/test_ui_test_plan_parks.py`. The reader adds no unreadable shape of its own. It opens files only through `records/clarifications.py` → `read_answered_pairs`, `read_archived_pairs`, `read_open_questions` and `read_pair_text`, and those raise every `RecordError` it can propagate. Each of those shapes has an exact-message case in `tests/test_clarifications.py`: `test_a_question_that_is_not_utf8_raises`, `test_an_archived_question_that_is_not_utf8_raises`, `test_read_pair_text_on_a_missing_file_raises` and `test_read_pair_text_on_a_non_utf8_file_raises`. The suite's docstring names this under "Deliberately not covered".
  - **The six new modules under `devscene-flow-host/src/devscene_flow_host/`.** Each docstring states its rule (`The rule:`) and what it leaves out (`Deliberately not covered:`): `host/open_ui_test_update.py`, `host/ui_test_plan_dispatch.py`, `host/ui_test_plan_exits.py`, `host/ui_test_plan_run.py`, `host/ui_test_plan_step.py` and `records/ui_test_plan_parks.py`. Each sits in the `host` or `records` layer its work belongs to.
  - **The nine new test files.** Each opens with the docstring "The rule this file exists to enforce" that `.claude/context/conventions.md` → `## The testing bar` requires: `test_entry_ticks.py`, `test_open_ui_test_update.py`, `test_ui_test_plan_dispatch.py`, `test_ui_test_plan_exits.py`, `test_ui_test_plan_parks.py`, `test_ui_test_plan_run.py`, `test_ui_test_plan_step.py`, `test_user_review_ui_test_plan_drive.py` and `test_user_review_ui_test_plan_interruptions.py`.
  - **The test-support modules.** The new `tests/ui_test_plan_drive_run.py` and the edited `tests/fix_item_drive_run.py` both open with "The rule this module exists to enforce".
- **Behaviour.** No defect was found in any path the task prompt names:
  - the changed-plan commit with `--flip RU`, and the lone `ledger-flip` tick for nothing-to-add or `no_ui`, which keeps the Done summary's history rule truthful;
  - the record of the started update, the `redo` cap and the plan-changed park;
  - reopening an uncommitted `RU` tick;
  - the round-scoped parks, and which answers the writer gets;
  - the time check's first-dispatch exemption only when no row has run;
  - the `[-]` `RU` with `phases.qa` off.
- **Parity.** `phases.parity` is `false`; no reference implementation applies.
- **One `stale-rule` is returned, not filed as a finding.** `EngineRequest.row_ran` is a third in-memory fact. `.claude/context/devscene-flow-host.md` → `## Records, and which one is the truth` allows only two. The architecture review recorded the remedy, and the guard refused the edit.

**Layers with no finding.**

- **`cli`:** the new graph has its `OUTER_LOOP_SCRIPTS` row and its `outer-loop-scripts` file-table entry. The model's doc comment matches the schema description. No sweep class hit `cli/src`.
- **`plugin`:** every addition is an operative instruction, with no prose-volume excess. The new `user_review_ui_test_plan` origin is excluded from both forks' answer routing. Citations resolve.
- **`general`:** `validate:graphscene-schema` lists the graph. The schema, `docs/config.md` and the developer documents agree with the code. The self-adopted `scripts/` copies are byte-identical.

---

## Phase 2 Readiness — Ordered Fix List

1. [x] **Finding 3** — Restore the space after check 10's number in `core_agreement.py`'s docstring _(layer: devscene-flow-host)_
2. [x] **Finding 2** — Rename `ui_test_plan_step.py`'s `UI_TEST_PLAN_PHASE` to `NARRATION_PHASE` _(layer: devscene-flow-host)_
3. [ ] **Finding 1** — Name the in-memory facts, `row_ran` included, in the flow host README's run-driver paragraph _(layer: devscene-flow-host)_

---

## Should Fix

### 1. The flow host's README still says nothing passes between rows in memory, while the same README now documents `EngineRequest.row_ran`
→ [finding_1.md](feat_user_review_ui_test_plan_driver_code_review/finding_1.md)

---

## Nice to Have

### 2. `UI_TEST_PLAN_PHASE` names two different constants in the `host` layer
→ [finding_2.md](feat_user_review_ui_test_plan_driver_code_review/finding_2.md)

### 3. Check 10's entry in `core_agreement.py`'s docstring lost the space after its number
→ [finding_3.md](feat_user_review_ui_test_plan_driver_code_review/finding_3.md)

---

## Out of scope / verified-OK (intentional divergences / call-outs)

`phases.parity` is `false`, so this section is empty.
