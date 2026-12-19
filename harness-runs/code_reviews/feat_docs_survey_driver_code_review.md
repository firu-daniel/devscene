# Code Review: feat_docs_survey_driver

## Context

**Branch:** `feat_docs_survey_driver`
**Date:** 2026-12-19
**Reviewed:** the whole branch diff against `origin/dev` — the `task_docs_survey` graph and the watcher's driver check (`cli`), the fixed no-survey list and the survey's dispatch block (`plugin`), the docs-survey row with its records, functions, dispatch and templates (`devscene-flow-host`), the move of the target-list reader (`devscene-run-report`), and the developer documents, schema text and self-adopted scripts (`general`).

28 run-artifact files excluded from the reviewed diff.

The review ran no suite: this is a reading of the diff, and the Run gates phase establishes whether the tests pass. The Pass 0 sweep printed no hit. Every new public function and class of the docs survey has a caller outside its defining file, except `docs_survey_template` (`host/docs_target_list.py`), which that module's own section builders call, so nothing is un-wired. The parity phase is off. No per-unit review folder exists for this branch, so nothing was carried over. The four recorded assumptions (Task 5, Task 8 and two in Task 9) are implemented as stated. The "Done when" points of the task prompt were traced through the graph, the functions and the whole-drive suite, and no unmet one was found.

- `cli`, clean: the graph's row in `OUTER_LOOP_SCRIPTS` with `agentInvocable: false`, the watcher's entry list mirrored from the flow host and held by its suite, and the model text matching the schema's.
- `devscene-flow-host`, clean: layer placement and import direction, the record readers' docstrings and `RecordError` use, templates as package data, the node contract and its park edges, the commit wrapper reached only through its owner, the engine row's table, runner and resolved check, and the agreement-check registrations.
- `general`, not clean: the root `package.json` script `validate:graphscene-schema` is broken by the docs-survey entry this branch adds to it, and exits 2 without validating a graph (Finding 3). Clean in this layer: the self-adopted graph and watcher byte-identical to the templates, and the paths and symbols the developer documents name.

---

## Phase 2 Readiness — Ordered Fix List

1. [x] **Finding 3** — Restore the missing space in the `validate:graphscene-schema` script _(layer: general)_
2. [x] **Finding 1** — Drop the survey sentence in `docs-writer.md` that repeats its dispatch _(layer: plugin)_
3. [ ] **Finding 2** — Restore the ledger header's spacing in the run-report test fixture _(layer: devscene-run-report)_

---

## Must Fix

### 3. `validate:graphscene-schema` is refused by its own validator and checks no graph
→ [finding_3.md](feat_docs_survey_driver_code_review/finding_3.md)

### 1. `docs-writer.md` repeats the instruction its survey dispatch already gives
→ [finding_1.md](feat_docs_survey_driver_code_review/finding_1.md)

---

## Nice to Have

### 2. The run-report suite's ledger fixture no longer matches the template it says it copies
→ [finding_2.md](feat_docs_survey_driver_code_review/finding_2.md)
