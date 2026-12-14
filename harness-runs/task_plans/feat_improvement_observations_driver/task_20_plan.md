### Task 20 — Add the observations row to the task engine's phase table

**Goal:** Make the drive that resolves the statistics go on to the closing observations, and hand off at the clarification digest.

**Depends on:**

- Task 1, the graph file `task_improvement_observations.graph.json`.
- Task 13, `OBSERVATIONS_ENTRY` (`"Do"`). A task ledger's Phase D entries are, in order, `Dd`, `Ds`, `Do`, `Dc`, `D`.
- Task 19, `host/observations_run.py` → `run_observations_row(RowRequest) -> RowOutcome(kind, consumed)`, and the flow's core and function table.

**Where this task stops.** The end-to-end drives are Task 21's.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/phases.py`
- `devscene-flow-host/src/devscene_flow_host/host/engine_run.py`
- `devscene-flow-host/src/devscene_flow_host/commands/run_driver.py`
- `devscene-flow-host/tests/test_phases.py`, `test_engine_run.py`, `test_core_agreement.py`
- `devscene-flow-host/tests/test_run_driver_command.py`, `test_run_driver_control.py`, `test_run_driver_walk.py`

**Work:**

- [ ] **The row.** `OBSERVATIONS_PHASE = Phase("task_improvement_observations", (OBSERVATIONS_ENTRY,), "[obs-drive] ")`, last in `PHASE_TABLES["task"]`. The docstring's list of ids with no row becomes `E`, `Dd`, `Dc` and `D`. `run_driver.py`'s docstring names the new prefix.
- [ ] **The runner.** One adapter in `engine_run.py` builds the `RowRequest` for both single-walk rows, so the statistics row's field list is not copied. `_ROW_RUNNERS` gains the flow.
- [ ] **The resolved check.** The row uses `_function_row_resolved` with `OBSERVATIONS_ENTRY` and `call_is_open=True`, as the statistics row does: its commit ticks `Do` before the walk leaves the node. The module docstring's step 6 names both rows.
- [ ] **`test_engine_run.py`**, with the row's runner replaced by a fake as the statistics cases do: `Ds` `[x]` and `Do` open runs the row, and a fake that ticks `Do` leads to a hand-off at `Dc`; `Dd` open hands off at `Dd` with neither row run; `Do` `[x]` with a saved walk at `commit` runs the row, and with none does not. The statistics cases that handed off at `Do` gain the second row.
- [ ] **The suites that pin the table.** `test_phases.py` has nine rows and `Do` owned. `test_core_agreement.py` gains the graph in its real-graph mapping. The three `test_run_driver_*` suites add the flow to `_RUN_FLOWS`. Their drives still hand off at `E`.

**Verification:**

- The six edited test files pass.
- A case reads `[run-drive] hand-off: next Dc` after both rows ran in one drive.
