# Code Review: fix_gates_park_round_naming

## Context

**Branch:** `fix_gates_park_round_naming`
**Date:** 2026-12-13
**Reviewed:** the whole branch diff against `origin/dev` — `_gates_park` and the module docstring in `devscene-flow-host/src/devscene_flow_host/host/run_gates_run.py`, and the driven cases in `devscene-flow-host/tests/test_run_gates_drive.py` (Task 1). 6 run-artifact files excluded from the reviewed diff.

The fix does what the task prompt asks. The park takes the derived round when the tree still reads the committed index as pending an answer, and the round before it otherwise; the round is still read from the tree, so a drive resumed at `unfixable_push` names the same one. All four `Done when` points have a test that drives the shipped graph. `tests/test_run_gates_drive.py` was run for this review and passed (18 tests), as did the package's lint and typecheck; the full suite is the Run gates phase's. That the two pending-route cases fail against the old `resolved.number - 1` was confirmed by reading, not by running the old code. The Pass 0 sweep returned no hits, and the branch adds no new exported symbol. There were no per-unit review files, so nothing was carried over. Parity is off. One finding is left: a sibling docstring that still states the assumption this branch corrects.

---

## Phase 2 Readiness — Ordered Fix List

1. [x] **Finding 1** — Correct the `commit_test_fix_plan` docstring's claim that a committed non-answer plan always reads complete _(layer: devscene-flow-host)_

---

## Must Fix

None.

---

## Should Fix

### 1. The `commit_test_fix_plan` docstring still says a committed non-answer plan always reads complete
→ [finding_1.md](fix_gates_park_round_naming_code_review/finding_1.md)

---

## Nice to Have

None.

---

## Out of scope / verified-OK (intentional divergences / call-outs)

None: `phases.parity` is `false`.
