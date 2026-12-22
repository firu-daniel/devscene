# Code Review: feat_user_review_digest_driver

## Context

**Branch:** `feat_user_review_digest_driver`
**Date:** 2026-12-22
**Reviewed:** the whole branch diff against `origin/dev`: the `user_review_clarification_digest` graph and its shipped-table row, the round's digest row on the run driver (its phase-table entry, runner, re-entry rule, unfinished paths, tick reopening and the shared digest functions' `entry` and `leave_clean`), the engine session's Override J and ledger prose, the documentation, and the tests that ship with them. 36 run-artifact files excluded from the reviewed diff.

One finding is left, in the documentation; no defect was found in the code. Four suites covering the change were run and pass: `test_review_digest_run.py` (16), `test_clarification_digest_step.py` (44), `test_user_review_digest_drive.py` (8) and `test_user_review_digest_interruptions.py` (20), and so does `test_core_agreement.py` (187). The other suites the branch edits were read, not run; the full bar is the Run gates phase's. The deterministic sweep exited 0 with no hit, so none became a finding. The new-export check found a caller outside its defining file for each new source symbol another module is meant to use (`run_review_digest_row`, `unfinished_digest_paths`, `REVIEW_DIGEST_FLOW`, `REVIEW_DIGEST_PHASE`, `REVIEW_DIGEST_ENTRY`). There were no per-unit review files to reconcile. `phases.parity` is `false`, so no reference implementation was compared.

- `cli`: clean on the shipped-table row and its suite's literal list, the model description against the schema, and the template READMEs.
- `plugin`: clean on minimal prose, single-owner citations, wire literals and the origins the two user-review forks exclude.
- `devscene-flow-host`: clean on layer imports, constant ownership, module docstrings, the function-node contract, commits made only through the wrapper, what a new graph and a new engine row must land with, and test headers and literals.

---

## Phase 2 Readiness — Ordered Fix List

1. [x] **Finding 1** — Name the statistics file and the clarification digest in `docs/watcher.md` step 1's list of files the working tree check leaves out _(layer: general)_

---

## Should Fix

### 1. `docs/watcher.md` step 1 leaves the statistics file and the clarification digest out of the files the working tree check skips
→ [finding_1.md](feat_user_review_digest_driver_code_review/finding_1.md)
