### Task 12 — Add the digest row to the task engine's phase table

**Goal:** Make the drive that resolves the improvement observations go on to the clarification digest, and hand off at the run's last entry.

**Depends on:**

- Task 1, the graph file `task_clarification_digest.graph.json`.
- Task 5, `CLARIFICATION_DIGEST_ENTRY` (`"Dc"`). A task ledger's Phase D entries are, in order, `Dd`, `Ds`, `Do`, `Dc`, `D`.
- Task 11, `host/clarification_digest_run.py` → `run_clarification_digest_row(RowRequest) -> RowOutcome(kind, consumed)`, and the flow's core and function table.

**Where this task stops.** The end-to-end drives of the digest are Task 13's. This task only keeps the existing end-to-end suite true.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/phases.py`
- `devscene-flow-host/src/devscene_flow_host/host/engine_run.py`
- `devscene-flow-host/src/devscene_flow_host/commands/run_driver.py`
- `devscene-flow-host/tests/test_phases.py`, `test_engine_run.py`, `test_core_agreement.py`
- `devscene-flow-host/tests/test_run_driver_command.py`, `test_run_driver_control.py`, `test_run_driver_walk.py`
- `devscene-flow-host/tests/observed_run.py`, `test_observations_drive.py`

**Work:**

- [ ] **The row.** `CLARIFICATION_DIGEST_PHASE = Phase("task_clarification_digest", (CLARIFICATION_DIGEST_ENTRY,), "[digest-drive] ")`, last in `PHASE_TABLES["task"]`. The docstring's list of ids with no row becomes `E`, `Dd` and `D`. `run_driver.py`'s docstring names the new prefix.
- [ ] **The runner and the resolved check.** `_ROW_RUNNERS` gains the flow, over `_single_row_request`. The row uses `_function_row_resolved` with `CLARIFICATION_DIGEST_ENTRY` and `call_is_open=True`, as the observations row does: its commit ticks `Dc` before the walk leaves the node. The module docstring's step 6 names the row wherever it names the observations row.
- [ ] **`test_engine_run.py`**, with the row's runner replaced by a fake as the observations cases do: three rows in one drive hand off at `D`; `Do` `[x]` and `Dc` open runs the digest row alone; `Dd` open runs none of the three; `Dc` `[x]` with a walk saved at `commit` runs the row, and with none does not; the runner is handed the request's fields.
- [ ] **The suites that pin the table.** `test_phases.py` has ten rows and `Dc` owned. `test_core_agreement.py` gains the graph wherever it maps the real graphs, and the finding for a row with no graph. The three `test_run_driver_*` suites add the flow to `_RUN_FLOWS`; their drives still hand off at `E`.
- [ ] **The observations drives.** `observed_run.py` adds the flow to `_RUN_FLOWS` and plants its ledger with `Dc` `[x]`, so these drives end where they did: the digest row runs nothing and each case's newest commits stay the same. Their hand-off is now `next: D`, in `test_observations_drive.py`'s constant and header.

**Verification:**

- Each `test_*.py` file this task edits passes.
- A case reads `[run-drive] hand-off: next D` after the statistics, observations and digest rows ran in one drive.
