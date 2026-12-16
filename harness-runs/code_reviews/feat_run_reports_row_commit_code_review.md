# Code Review: feat_run_reports_row_commit

## Context

**Branch:** `feat_run_reports_row_commit`
**Date:** 2026-12-16
**Reviewed:** the whole branch diff against `origin/dev` (11 files). Base used: `origin/dev`; this run copy has no local `dev`, so the review-sweep document was read from `origin/dev` too. The files fall into three segments:

1. **`devscene-flow-host` source.**
   - `host/run_reports.py`: the new `held_run_reports` and `commit_row_reports`.
   - `host/engine_run.py`: the new `_committing_reports` bracket around every setup row and table row.
   - `commands/run_driver.py`: docstring only.
2. **`devscene-flow-host` tests.**
   - New: `tests/test_run_reports_row_commit.py`.
   - Edited: `tests/test_engine_run.py`, `tests/test_run_reports.py`, `tests/test_run_reports_drive.py`, `tests/test_run_driver_walk.py`, and the support module `tests/observed_run.py`.
3. **The commit wrapper's STAGE SET comment.** It is changed in `cli/templates/scripts/commit-on-branch.sh` and in its byte-identical self-adopted copy, `scripts/commit-on-branch.sh` (both at blob `b2bf4a61`).

15 run-artifact files excluded from the reviewed diff.

**Headline conclusions:**

- **Pass 0 sweep.** `review-sweep.sh` exited `0` with 0 hits, so no finding came from it.
- **Caller check.** Both new public functions, `held_run_reports` and `commit_row_reports`, are called outside their defining module, from `host/engine_run.py` → `_committing_reports`.
- **Task prompt's *Done when*.**
  - Each reporting row commits the record before the next row starts. Shown by `test_run_reports_row_commit.py` → `test_each_reviewer_rows_record_commit_lands_before_the_next_row_starts`, and for the planning row by `test_run_driver_walk.py`'s commit lists.
  - A refused row commit is narrated, and the drive carries on (`test_engine_run.py`, `test_run_reports_row_commit.py`).
  - An unchanged row makes no commit. This is pinned at function level by `test_run_reports.py` → `test_an_unchanged_dirty_record_makes_no_wrapper_call`. The drive-level proof of it is weaker than the story claims: Finding 1.
- **Recorded assumption.** Task 5 records one: the blocker text is arbitrary. The diff implements it as stated, and it is test-only and reversible.
- **Leads and corpus.** The planning rounds recorded no incidental findings. No durable prose outside the diff still says the driver commits the record only at drive end. The research records under `docs/tracescene-research/` are dated captures, not operative text.
- **Tests.** Every accompanying test the touched layer documents require is present. Whether the tests pass is for the Run gates phase to establish: this review ran no suite.
- **Parity.** `phases.parity` is `false`, so no parity check ran.

**Clean layers.**

- `cli`: the template edit is a header comment. No `.sh` name was retyped in `cli/src`, and no generator changed, so no fixture case is owed.
- `general`: the self-adopted wrapper copy matches the template byte for byte.

---

## Phase 2 Readiness — Ordered Fix List

1. [ ] **Finding 1** — Add a drive case where a refused row commit leaves the record dirty and the next row leaves it unchanged _(layer: devscene-flow-host)_

---

## Nice to Have

### 1. The end-to-end "unchanged row" case passes whether the row commit compares with its snapshot or with `HEAD`
→ [finding_1.md](feat_run_reports_row_commit_code_review/finding_1.md)

---

## Out of scope / verified-OK (intentional divergences / call-outs)

`phases.parity` is `false`, so there is no reference implementation to diverge from and this section holds no item.
