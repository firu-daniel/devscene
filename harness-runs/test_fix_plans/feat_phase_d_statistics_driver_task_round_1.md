# Test Fix Plan: feat_phase_d_statistics_driver — task round 1

## Context

**Branch:** `feat_phase_d_statistics_driver`
**Test log:** `harness-runs/test_run_logs/feat_phase_d_statistics_driver/task_round_1.log`
**Summary:** The typecheck gate passed; the test gate failed on leg `13j devscene-flow-host tests` alone (`2 failed, 1993 passed`), where two tests still expect `E` to be the only `[-]` entry of a ledger whose planted configuration leaves `phases.docs` unset, which now seeds `Dd` `[-]` too.

The log shows the detail of only one of the two failures, the one in `tests/test_setup_run.py`. The second is identified by reading the current tree, not by a log line; [finding_2.md](feat_phase_d_statistics_driver_task_round_1/finding_2.md) gives the evidence.

---

## Phase 2 Readiness — Ordered Fix List

**This list is the single source of truth for the fix loop.** `[ ]` markers elsewhere, including inside the per-finding files, are informational only.

1. [x] **Finding 1** — Turn `phases.docs` on in the remote-skipped `qa` case of `test_setup_run.py`. _(layer: devscene-flow-host)_
2. [x] **Finding 2** — Turn `phases.docs` on in the remote-skipped `qa` case of `test_setup_functions.py`. _(layer: devscene-flow-host)_

---

## Must Fix

### 1. `test_setup_run.py`'s remote-skipped `qa` case plants no `phases.docs`
→ [finding_1.md](feat_phase_d_statistics_driver_task_round_1/finding_1.md)

### 2. `test_setup_functions.py`'s remote-skipped `qa` case plants no `phases.docs`
→ [finding_2.md](feat_phase_d_statistics_driver_task_round_1/finding_2.md)

---

## Not fixable on this branch

None.

---

## Source failures

No earlier round exists, so both failures are *new this round*.

- **Gate `test`, leg `13j devscene-flow-host tests`** (`FAIL  13j devscene-flow-host tests (exit 1, 141 s)`, `2 failed, 1993 passed in 140.39s`):
  - `tests/test_setup_run.py` → `test_a_remote_skipped_qa_with_qa_on_seeds_e_only` — new this round → Finding 1.
  - The second failed test, which the log counts but does not name; identified from the tree as `tests/test_setup_functions.py` → `test_a_remote_skipped_qa_seeds_e_only` — new this round → Finding 2.
