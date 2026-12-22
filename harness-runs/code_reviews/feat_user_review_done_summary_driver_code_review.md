# Code Review: feat_user_review_done_summary_driver

## Context

**Branch:** `feat_user_review_done_summary_driver`
**Date:** 2026-12-22
**Reviewed:** the whole branch diff against `origin/dev`: 73 changed files in the `cli`, `plugin`, `devscene-flow-host`, `devscene-run-report` and `general` layers. 33 run-artifact files excluded from the reviewed diff.

By reading, the driver finishes a round as the task prompt asks: the completion check, the section and the `R5` tick in one commit, the re-entry rule after a stop, the end-of-run checks on either engine, and the watcher's `paused` / `unfinished` reading of a round whose checks are still owed. The task run keeps its defaults. Two defects are left, both in the `general` layer: the schema gate's command line is broken (Finding 1), and one document promises more than the end-of-run step does (Finding 2).

**Tests:** every new module and behaviour has its suite. No test suite, lint or typecheck was run in this review; whether they pass is the Run gates phase's to establish. `npm run validate:graphscene-schema` was run and fails (Finding 1); the new graph validates when it is named correctly.

**Pass 0 sweep:** `review-sweep.sh` exited 0 with no hits, so none became findings. Every new exported symbol has a caller outside its own file.

**Parity:** `phases.parity` is `false`, so no parity check ran. The per-unit findings folder does not exist, so there was nothing to reconcile. The planning rounds recorded no incidental findings, and the task plans record no assumption.

Layers with no finding:

- `cli`: the graph's `OUTER_LOOP_SCRIPTS` row and its `WALKER_FILES` test entry, the watcher's classification and its cases, the model's description against the schema's, and the shipped READMEs came back clean.
- `plugin`: the two added `user_review_run_complete` origins, minimal prose, citations and the flow document's statement of when an engine session still starts came back clean.
- `devscene-flow-host`: import direction, the phase-table row with its runner and resolved check, the `CORE_FOR_FLOW` and `_FUNCTION_TABLES` rows, park prose kept as templates, scripts and the commit wrapper taken from the main checkout, docstring rules and test headers came back clean.
- `devscene-run-report`: only docstrings changed, and they name the run driver correctly as a writer and committer of a round's section.

---

## Phase 2 Readiness — Ordered Fix List

1. [x] **Finding 1** — Restore the missing space in the `validate:graphscene-schema` command line _(layer: general)_
2. [ ] **Finding 2** — State which uncommitted edits the end-of-run step does not commit in `docs/watcher.md` _(layer: general)_

---

## Must Fix

### 1. `validate:graphscene-schema` fails: a space is missing before the `-d` that follows the new graph
→ [finding_1.md](feat_user_review_done_summary_driver_code_review/finding_1.md)

---

## Should Fix

### 2. `docs/watcher.md` says every uncommitted edit is committed with the end-of-run fixes, but a workflow edit is discarded
→ [finding_2.md](feat_user_review_done_summary_driver_code_review/finding_2.md)
