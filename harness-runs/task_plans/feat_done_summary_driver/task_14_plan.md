### Task 14 — Add the run-complete row to the task engine's phase table

**Goal:** Make the run driver walk the run-complete row as the task engine's eleventh and last row, owning `D`. Once the clarification digest is resolved, a drive then runs the completion check, writes and commits the summary with `D` ticked, and, with no entry left open, hands off `done`. In the same commit, update every existing expectation this change falsifies.

**Depends on:**
- **Task 1**: `records/ledger.py` → `RUN_COMPLETE_ENTRY` (`"D"`).
- **Task 11**: `host/run_complete_run.py` → `async run_run_complete_row(request: RowRequest) -> RowOutcome`. Its `kind` and `consumed` are `host/single_row.py` → `run_single_row`'s: `handed_off` when the walk reached its end with `D` ticked, `park` on a failed check, and the stop kinds `run_single_row` maps a halt to.
- **Task 12**: `tests/core_agreement.py` → `CORE_FOR_FLOW` and `_FUNCTION_TABLES` carry `task_run_complete`, and `tests/test_core_agreement.py` already hands check 15 the run-complete graph, so check 15 accepts the row and that suite needs no edit here.
- **Task 13**: `tests/observed_run.py` derives its graph-hash flows from `SETUP_TABLES["task"] + PHASE_TABLES["task"]` and plants `D` `[x]` by default, so its suites see this row as resolved and need no edit here.

**Story-wide facts this task acts on.**
- The row's entry is resolved like the statistics, observations and digest rows' (`host/engine_run.py` → `_function_row_resolved` with `call_is_open=True`): `D` resolved and no saved `Call` or function-node park keeps it unresolved.
- Engine step 7 already hands off at an earlier open entry no row owns. So while `Dd` is open (docs on), or `E` (QA on), the drive hands off there and never runs this row. *"A repository with docs on still hands off at the docs entry"* holds with no change to that rule.
- With `D` ticked, engine step 9 finds no open entry and hands off `NEXT_DONE` (`"done"`). The watcher already launches no engine session on `done`.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/phases.py`
- `devscene-flow-host/src/devscene_flow_host/host/engine_run.py`
- `devscene-flow-host/src/devscene_flow_host/commands/run_driver.py`: the module docstring only.
- `devscene-flow-host/tests/test_phases.py`
- `devscene-flow-host/tests/test_run_driver_command.py`, `tests/test_run_driver_control.py` and `tests/test_run_driver_walk.py`: their hand-written graph-hash flow lists.

**Work:**

- [ ] `phases.py`: add `RUN_COMPLETE_PHASE: Final = Phase("task_run_complete", (RUN_COMPLETE_ENTRY,), "[complete-drive] ")` after `CLARIFICATION_DIGEST_PHASE`, and append it last to `PHASE_TABLES["task"]`. In the docstring's *"Deliberately not covered"*, change *"the task engine's `E`, `Dd` and `D`"* to *"the task engine's `E` and `Dd`"*.
- [ ] `engine_run.py`:
  - Add `RUN_COMPLETE_PHASE.flow: _run_run_complete_row` to `_ROW_RUNNERS`, with `_run_run_complete_row` shaped like `_run_clarification_digest_row` over `_single_row_request`.
  - Add the row to `_resolved` with `RUN_COMPLETE_ENTRY` and `call_is_open=True`.
  - In the docstring's step 6, name the run-complete row and `D` beside the Run gates, statistics, observations and clarification-digest rows and their entries, in each of its sentences that lists them.
- [ ] `run_driver.py` docstring: add `[complete-drive] ` for the run-complete row to the list of row narration prefixes, after `[digest-drive] `. No code change.
- [ ] `tests/test_phases.py`: extend every expectation that lists the task table's rows, its flows or its graph files with `Phase("task_run_complete", ("D",), "[complete-drive] ")`, the flow `task_run_complete` and `<flows>/task_run_complete.graph.json`, last, as literals. Extend any ownership case so `D` is owned by that row.
- [ ] The three `test_run_driver_*.py` suites: add `"task_run_complete"` after `"task_clarification_digest"` in each hand-written flow tuple their planted `- graph-hash:` is computed over. Change no other expectation: those drives hand off at `E` before the row is reached. If one now fails for another reason, the cause is this task's change, so fix it in `phases.py` or `engine_run.py`, never by loosening the suite.

This task does **not** add engine-suite cases for the row (**Task 15's**) or the end-to-end drive suite (**Task 16's**).

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_phases.py` passes, and so do the three `tests/test_run_driver_command.py`, `tests/test_run_driver_control.py` and `tests/test_run_driver_walk.py` runs, each through the same command.
- `bash scripts/typecheck.sh`, run whole-tree, reports no failure in a file this task changed.
- `grep -n "task_run_complete" devscene-flow-host/src/devscene_flow_host/host/phases.py` prints the new row's line.
