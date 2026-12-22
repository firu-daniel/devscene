### Task 13 — Add the round's observations row to the user-review phase table, and hold its graph to the agreement checks

**Goal:** Make the run driver walk a round's observations row after the round's statistics row, hand off at `R5c` once `R5o` is ticked, never repeat a resolved observations step, and hold the new graph to the checks every shipped graph passes.

**Depends on:**

- Task 1: the graph file `user_review_improvement_observations.graph.json`, whose three functions are the task graph's.
- Task 6: `records/ledger.py` → `REVIEW_OBSERVATIONS_ENTRY` (`"R5o"`). A round's closing entries are, in order, `R5d`, `R5s`, `R5o`, `R5c`, `R5`.
- Task 11: `host/review_observations_flow.py` → `REVIEW_OBSERVATIONS_FLOW` (`"user_review_improvement_observations"`), a leaf module importing nothing from `devscene_flow_host`; and `host/review_observations_run.py` → `run_review_observations_row(request: RowRequest, *, worked_in_this_drive: bool) -> RowOutcome`, its request built by `engine_run.py` → `_single_row_request`.
- Task 12, after which the round statistics drive harness plants `R5o` `[x]`, so its drives still hand off at `R5c` once this row exists.

**Where this task stops.** The end-to-end drives are Tasks 14 and 15. The setup row's tree check already leaves the observations file out, so `_left_by_an_earlier_drive` gains no paths for this row.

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

- [ ] **The row.** `REVIEW_OBSERVATIONS_PHASE: Final = Phase(REVIEW_OBSERVATIONS_FLOW, (REVIEW_OBSERVATIONS_ENTRY,), "[roundobs-drive] ")`, last in `PHASE_TABLES["user_review"]`, after `REVIEW_STATISTICS_PHASE`. `host/phases.py` imports the flow name from `host/review_observations_flow.py` and nothing from `host/review_observations_run.py`, which reaches `host/phases.py` back through `host/single_row.py` → `host/call_failures.py`. The prefix has no hyphen before `-drive`, because the watcher's log window colours only `[<letters>-drive]`. The docstring's list of ids with no row becomes the task engine's `E`, and the user-review engine's `R4`, `R5d`, `R5c` and `R5`. `commands/run_driver.py`'s docstring names `[roundobs-drive] ` for the round's observations row after `[roundstats-drive] `.
- [ ] **The runner and the resolved check**, in `engine_run.py`. `_run_review_observations_row` passes `worked_in_this_drive=request.row_ran` and returns the outcome's kind and consumed pairs with no `next_entry`, so a `handed_off` restarts the table and the hand-off entry is read from the committed ledger; it is registered in `_ROW_RUNNERS`. `_resolved` answers the row with `_function_row_resolved(…, REVIEW_OBSERVATIONS_ENTRY, call_is_open=True)`. The module docstring's step 6 names the row and `R5o` in its lists, and `EngineRequest`'s docstring names it among the rows `row_ran` is handed to.
- [ ] **The agreement tables.** In `tests/core_agreement.py`, `from devscene_flow_host.host.review_observations_flow import REVIEW_OBSERVATIONS_FLOW`; `CORE_FOR_FLOW` gives it `plugin/instructions/improvement_observations_instructions.md` and `_FUNCTION_TABLES` gives it `OBSERVATIONS_FUNCTIONS`, as for `task_improvement_observations`. The module docstring names the graph wherever it names that one. Check 14 needs no change: `_OWED_PARK` is keyed by function name.
- [ ] **`test_phases.py` and `test_core_agreement.py`.** The user-review table has six rows and their graph files; `R5o` is owned by the new row, while `R0`, `R4`, `R5d`, `R5c` and `R5` have none; the header says so. `_real_graphs()` gains the flow; the real graph gives no finding; a copy whose `tick` sends `landed_wrong` to a node gives exactly that finding; the row-with-no-graph case and the setup cases' graph mappings gain the graph as they gained the round statistics graph.
- [ ] **`test_engine_run.py` and `test_run_driver_command.py`.** With the row's runner replaced as the round statistics cases replace theirs: `R5s` `[x]` and `R5o` open, the row runs and a fake that ticks `R5o` leads to a hand-off at `R5c`; `R5o` `[x]` with no saved walk, it does not run; with a saved `Call` at `commit`, it runs; it is handed the request's agent CLI, plugin and session fields and `row_ran`. A round case whose drive now reaches the row has its runner replaced by a fake that ticks `R5o`, and expects the hand-off at `R5c`. The task-engine cases keep their expectations unedited. In `test_run_driver_command.py`, the finished round's digest flow list gains the flow after `user_review_branch_statistics`, and its expected log gains `[run-drive] phase user_review_improvement_observations: resolved` after the round statistics line.

**Verification:**

- `tests/test_phases.py`, `tests/test_engine_run.py`, `tests/test_core_agreement.py` and `tests/test_run_driver_command.py` each pass on their own, through `bash scripts/python-service.sh --package devscene-flow-host test tests/<file>.py`.
- `git grep -n "REVIEW_OBSERVATIONS_PHASE" -- devscene-flow-host/src` shows the definition, the table and `engine_run.py`'s uses.
- `git grep -n "review_observations_run" -- devscene-flow-host/src/devscene_flow_host/host/phases.py` prints nothing.
