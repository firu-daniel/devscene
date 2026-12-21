### Task 2 — Name the round's Run gates entry and gate key, and undo an uncommitted `RG` tick

**Goal:** Give the flow host the ledger entry `RG` as a constant it can tick, the round's gate key `review_<n>`, and an undo of an `RG` tick that sits on disk with no commit.

**Where this task stops.** It runs no gate and writes no park. Task 4 ticks `RG` through `flip_ledger_entry`, Task 7 keys a drive by `review_gate_key`, and Task 10 already calls `reopen_uncommitted_tick` before the graph-change gate on the user-review engine (`host/engine_run.py` → `_drive`). A task run's `G` and its gate key `task` stay as they are.

**Why the undo.** The flip writes `RG` `[x]` to the ledger, then commits it. A drive killed between the two leaves the tick on disk alone. The graph-change gate and the setup row commit the ledger as it is on disk, so the next launch would land the tick in the wrong commit. `reopen_uncommitted_tick` already undoes such a tick of `R3` and `RU` for this reason.

### Targets

- `devscene-flow-host/src/devscene_flow_host/records/ledger.py`
- `devscene-flow-host/src/devscene_flow_host/records/test_fix_plans.py`
- `devscene-flow-host/src/devscene_flow_host/host/commit_points.py`
- `devscene-flow-host/src/devscene_flow_host/host/fix_item_entry.py`
- `devscene-flow-host/tests/test_ledger.py`, `tests/test_test_fix_plans.py`, `tests/test_commit_points.py`, `tests/test_fix_item_entry.py`

**Work:**

- [ ] `ledger.py`: `USER_REVIEW_RUN_GATES_ENTRY: Final = "RG"`, beside `UI_TEST_PLAN_ENTRY`.
- [ ] `test_fix_plans.py`: `review_gate_key(number: int) -> str`, `review_<number>`, the user-review engine's `<gate_key>` from `plugin/instructions/user_review_fixes_instructions_core.md` → `## Setup` step 2. The module docstring names it beside `TASK_GATE_KEY`. A number below 1 is a `ValueError`.
- [ ] `commit_points.py`: `flip_ledger_entry` also takes `RG`. Its `ValueError` text names it after `RU`.
- [ ] `fix_item_entry.py`: `_RESOLVED_MARKS` and `reopen_uncommitted_tick` cover `RG` beside `R3` and `RU`, each still judged alone. Update the module docstring's line on it.
- [ ] The suites: in `test_ledger.py`, the test that reads the user-review template's `RU` line also asserts `USER_REVIEW_RUN_GATES_ENTRY == "RG"`, the id on that template's `RG.` line, beside `assert UI_TEST_PLAN_ENTRY == "RU"`; the module docstring's list of entry constants names `USER_REVIEW_RUN_GATES_ENTRY` as the user-review template's `RG` beside `UI_TEST_PLAN_ENTRY`; `review_gate_key(1)` is `review_1` and `review_11` for 11; `flip_ledger_entry` flips an open `RG` and answers `False` on a resolved one; `reopen_uncommitted_tick` rewrites an `RG` ticked on disk and open in `HEAD`, leaves one ticked in both, and leaves every other byte of the ledger as it was.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_fix_item_entry.py` passes, and so do `tests/test_ledger.py`, `tests/test_test_fix_plans.py` and `tests/test_commit_points.py`, each run the same way.
- `TASK_GATE_KEY` and every caller of it are unchanged.
