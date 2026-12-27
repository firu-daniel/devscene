# Test Fix Plan: feat_terminal_review_round_docs_phase_on_graphs — task round 1

## Context

**Branch:** `feat_terminal_review_round_docs_phase_on_graphs`
**Test log:** `harness-runs/test_run_logs/feat_terminal_review_round_docs_phase_on_graphs/task_round_1.log`
**Summary:** The typecheck gate passed; the test gate failed on leg 13j alone, where the four parametrized cases of one `devscene-flow-host` test fail because its stand-in for `run_review_docs_row` does not accept the new `round_number` keyword.

---

## Phase 2 Readiness — Ordered Fix List

**This list is the single source of truth for the fix loop.** `[ ]` markers anywhere else are informational only.

1. [ ] **Finding 1** — Accept and forward `round_number` in the `signalled` stand-in of `test_user_review_docs_interruptions.py`. _(layer: devscene-flow-host)_

---

## Must Fix

### 1. The `signalled` stand-in for `run_review_docs_row` rejects `round_number`
→ [finding_1.md](feat_terminal_review_round_docs_phase_on_graphs_task_round_1/finding_1.md)

---

## Not fixable on this branch

None.

---

## Source failures

No earlier log was given, so every failure is classed as new this round.

- **Gate `test`, leg `13j devscene-flow-host tests`** (exit 1), new this round → Finding 1. Its four failures are the cases of one test function, failing at one assertion:
  - `tests/test_user_review_docs_interruptions.py::test_a_halt_before_the_answer_is_read[state/PAUSE-pause-with-documents]`, new this round → Finding 1
  - `tests/test_user_review_docs_interruptions.py::test_a_halt_before_the_answer_is_read[state/PAUSE-pause-without]`, new this round → Finding 1
  - `tests/test_user_review_docs_interruptions.py::test_a_halt_before_the_answer_is_read[state/STOP-stop-with-documents]`, new this round → Finding 1
  - `tests/test_user_review_docs_interruptions.py::test_a_halt_before_the_answer_is_read[state/STOP-stop-without]`, new this round → Finding 1
