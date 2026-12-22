### Task 11 — Add the round's completion row to the user-review phase table, and hold its graph to the agreement checks

**Goal:** Make the run driver walk a round's completion row after its digest row and hand off `done` once `R5` is ticked, never repeat a resolved step, and hold the new graph to the checks every shipped graph passes.

**Depends on:**

- Task 1: the graph file `user_review_run_complete.graph.json`, whose four functions are the task graph's.
- Task 9: `host/review_complete_flow.py` → `REVIEW_COMPLETE_FLOW` (`"user_review_run_complete"`), a leaf module; and `host/review_complete_run.py` → `run_review_complete_row(request: RowRequest, *, worked_in_this_drive: bool) -> RowOutcome`.
- Task 10, after which the statistics, observations and digest harnesses plant `R5` `[x]`.

**What already holds.** `run_engine` reopens an `R5` tick that only the disk holds (`reopen_uncommitted_tick`), and `check_tree` leaves the run summary out while `HEAD` has `R5c` resolved and `R5` open (`unfinished_summary_paths`). An open `R4` or `R5d`, which no row owns, is handed to the engine session before this row is reached.

**Where this task stops.** The end-of-run checks after a round are Task 12's; whole drives are Tasks 13 to 15's.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/phases.py`
- `devscene-flow-host/src/devscene_flow_host/host/engine_run.py`
- `devscene-flow-host/src/devscene_flow_host/commands/run_driver.py`
- `devscene-flow-host/tests/core_agreement.py`
- `devscene-flow-host/tests/test_phases.py`
- `devscene-flow-host/tests/test_engine_run.py`
- `devscene-flow-host/tests/test_core_agreement.py`
- `devscene-flow-host/tests/test_run_driver_command.py`

**Work:**

- [ ] **The row.** `REVIEW_COMPLETE_PHASE: Final = Phase(REVIEW_COMPLETE_FLOW, (ROUND_COMPLETE_ENTRY,), "[roundcomplete-drive] ")`, last in `PHASE_TABLES["user_review"]`. `host/phases.py` imports the flow name from `host/review_complete_flow.py`, never from `host/review_complete_run.py`, which reaches `host/phases.py` back. The prefix has no hyphen before `-drive`, because the watcher's log window colours only `[<letters>-drive]`. The docstring's list of ids with no row becomes the task engine's `E`, and the user-review engine's `R4` and `R5d`. `commands/run_driver.py`'s docstring names the prefix after `[rounddigest-drive] `.
- [ ] **`engine_run.py`.** `_run_review_complete_row` passes `worked_in_this_drive=request.row_ran`, returns the kind and the consumed pairs with no `next_entry`, and is registered in `_ROW_RUNNERS`. `_resolved` answers the row with `_function_row_resolved(…, ROUND_COMPLETE_ENTRY, call_is_open=True)`. The module docstring's step 6 and `EngineRequest`'s docstring name the row and `R5` beside the digest's; in the `held` paragraph and `EngineOutcome`'s docstring, the round's completion check joins the rows whose unused answers a park holds.
- [ ] **The agreement checks.** In `tests/core_agreement.py`, `CORE_FOR_FLOW` gives `REVIEW_COMPLETE_FLOW` `plugin/instructions/user_review_fixes_instructions_autonomous.md`, whose Overrides G and M state the round's completion as `RUN_COMPLETE_FLOW`'s core states the task run's, and `_FUNCTION_TABLES` gives it `RUN_COMPLETE_FUNCTIONS`, its docstring naming the graph. In `test_core_agreement.py`, the graph joins `_real_graphs()` and each explicit graph mapping; the real graph gives no finding; a copy whose `tick` sends `landed_wrong` to `complete_end` gives exactly the `function-park-resumes` finding; the row-with-no-graph case gains `tables.user_review[7]`.
- [ ] **`test_phases.py` and `test_run_driver_command.py`.** The table has eight rows and their graph files, `R5` is owned by the new row, and `R0`, `R4` and `R5d` have none. The finished round's flow list and expected log gain the flow after `user_review_clarification_digest`.
- [ ] **`test_engine_run.py`**, with the row's runner replaced as the round digest cases replace theirs. `R5c` `[x]` and `R5` open: the row runs, told no row ran, and a fake ticking `R5` hands off `done`; after the digest row in the same drive it is told one ran. `R5` `[x]` with no saved walk: it does not run. With a walk saved at `commit`, as a call or as its park, it runs. With `R5d` open it does not run and the drive hands off at `R5d`. It is handed the request's fields. A park of the row holds an answered pair the drive did not consume. Each round case whose drive now reaches the row gets its fake and expects `done`; the task-engine cases keep their expectations.

**Verification:**

- `tests/test_phases.py`, `tests/test_engine_run.py`, `tests/test_core_agreement.py` and `tests/test_run_driver_command.py` each pass on their own, through `bash scripts/python-service.sh --package devscene-flow-host test tests/<file>.py`.
- `git grep -n "REVIEW_COMPLETE_PHASE" -- devscene-flow-host/src` shows the definition, the table and `engine_run.py`'s uses.
- `git grep -n "review_complete_run" -- devscene-flow-host/src/devscene_flow_host/host/phases.py` prints nothing.
