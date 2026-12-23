# Code Review: feat_docs_catalog_setup_driver

## Context

**Branch:** `feat_docs_catalog_setup_driver`
**Date:** 2026-12-23
**Reviewed:** the whole branch diff against `origin/dev`, 41 files: the `docs_catalog_setup` graph, the `docs` engine in the flow host, the watcher's launch and classification of a driven docs catalog run, the docs command's skip, and the documentation. 30 run-artifact files excluded from the reviewed diff.

The start does what the task prompt asks. A missing checklist is a fault naming the file. The screen covers the checklist at every launch and ends without a ledger. Only the screen, or a failed step of the driver's own, parks the run. The hand-off is always `next: checklist`, and the checklist alone decides whether the run is finished. The changed branches in `engine_run.py`, `run_driver.py` and the watcher leave the `task` and `user_review` paths as they were. The one finding is a sentence in `docs/watcher.md`.

**Checks run.** `tests/test_docs_catalog_setup_drive.py` (9 passed), `tests/test_docs_catalog_setup_interruptions.py` (12 passed), the flow host's lint, and `npm run validate:graphscene-schema` (every graph valid, the new one included). Not run in this review: the type check, the other flow host suites and `cli/test/watcher-planning-driver.test.mjs`, which were read only; the Run gates phase runs them.

**Sweep.** The Pass 0 sweep exited `0` with no hits, so none became a finding. The new exported symbols (`DOCS_ENGINE`, `NEXT_CHECKLIST`, `DOCS_CATALOG_SETUP_PHASE`, `CHECK_DOCS_CHECKLIST`, `DOCS_CHECKLIST`, `NO_CHECKLIST`) were checked for use while reading the diff; `NEXT_CHECKLIST`, `DOCS_CATALOG_SETUP_PHASE`, `DOCS_CHECKLIST` and `NO_CHECKLIST` are used only in their defining modules, where the running code reaches them. Parity is off. There are no per-unit review files, so nothing was carried over.

- **`cli`, clean:** the graph's row in `OUTER_LOOP_SCRIPTS` and its test entry, the model comment's agreement with the schema, the watcher's literal held to the command by a test, fixtures outside the checkout.
- **`plugin`, clean:** minimal prose, the literal carried byte for byte, repo-relative and `<scripts_dir>` citations, no change to a return or dispatch field.
- **`devscene-flow-host`, clean:** import direction and boundary, one owner per constant, module docstring rules, `RecordError` for the missing record, no commit subject written by the host, the new graph's agreement rows and function table, test headers and literal expected values.

---

## Phase 2 Readiness — Ordered Fix List

1. [ ] **Finding 1** — Except a docs catalog run from the retry sentence about the observations file _(layer: general)_

---

## Should Fix

### 1. The watcher document says every retry is written to the observations file, which a docs catalog run does not keep
→ [finding_1.md](feat_docs_catalog_setup_driver_code_review/finding_1.md)
