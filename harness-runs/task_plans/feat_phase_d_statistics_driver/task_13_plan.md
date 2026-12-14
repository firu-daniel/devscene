### Task 13 — Add the statistics row to the task engine's phase table

**Goal:** Make the run driver walk the statistics row after the Run gates row, hand off at the first Phase D entry it does not own, and never repeat a resolved step.

**Depends on:**

- Task 1, the graph file `task_branch_statistics.graph.json`.
- Task 7, `STATISTICS_ENTRY` (`"Ds"`). A task ledger's Phase D entries are, in order, `Dd`, `Ds`, `Do`, `Dc`, `D`.
- Task 11, `host/statistics_run.py`: `run_statistics_row(StatisticsRequest) -> StatisticsOutcome(kind, consumed, session_rows)`. The request's fields are the engine request's of the same names plus `state_dir`, `graph` and `narrate`.
- Task 12, which gave the flow its core and function table.

**Where this task stops.** The end-to-end drives are Task 14's.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/phases.py`
- `devscene-flow-host/src/devscene_flow_host/host/engine_run.py`
- `devscene-flow-host/src/devscene_flow_host/commands/run_driver.py`
- `devscene-flow-host/tests/test_phases.py`
- `devscene-flow-host/tests/test_engine_run.py`
- `devscene-flow-host/tests/test_core_agreement.py`
- `devscene-flow-host/tests/test_run_driver_command.py`
- `devscene-flow-host/tests/test_run_driver_control.py`
- `devscene-flow-host/tests/test_run_driver_walk.py`

**Work:**

- [ ] **The row.** `STATISTICS_PHASE = Phase("task_branch_statistics", (STATISTICS_ENTRY,), "[stats-drive] ")`, last in `PHASE_TABLES["task"]`. The docstring's list of ids with no row becomes `E`, `Dd`, `Do`, `Dc` and `D`. `commands/run_driver.py`'s docstring names the new prefix.
- [ ] **The runner.** `_run_statistics_row` in `engine_run.py`, registered in `_ROW_RUNNERS`, returning the outcome's kind, consumed pairs and session rows, with no `next_entry`. A `handed_off` restarts the table as for every other row, so the hand-off entry is read from the committed ledger.
- [ ] **The resolved check.** Generalise `_run_gates_resolved` to take the entry, and use it for both rows. The statistics row is resolved only when `Ds` is resolved and its saved walk is not at a function node, whether a parked interrupt or an unfinished `Call`. An unfinished commit or tick is then re-run, which finds the commit landed and dispatches nothing. The Run gates row's answer must not change: keep its test on interrupts only. The module docstring's steps 6 and 7 state both, and that `Dd` open before `Ds` is handed off by the existing unowned-entry rule.
- [ ] **`test_engine_run.py`**, with the row's runner replaced as the Run gates cases replace theirs:
  - `G` `[x]`, `Dd` `[-]`, `Ds` open: the row runs, and a fake that ticks `Ds` leads to a hand-off at `Do`;
  - `Dd` open: hand-off at `Dd`, the runner never called;
  - `Dd` `[x]`: the row runs;
  - `Ds` `[x]` with a saved walk at `commit`: the row runs; with no saved walk: it does not;
  - the runner is handed the request's agent CLI, plugin and session fields.
- [ ] **The suites that pin the table.** `test_phases.py`: eight rows, their graph files, and `Ds` owned by the new row while `Dd`, `Do`, `Dc` and `D` have none. `test_core_agreement.py`: `_real_graphs()` and the missing-graph and setup-row cases gain the flow. The three `test_run_driver_*` suites: `_RUN_FLOWS` gains the flow after `task_run_gates`, and every planted ledger gains the five Phase D lines. Their drives still hand off at `E`, which precedes the row.

**Verification:**

- Each of the six edited test files passes on its own.
- The Run gates cases in `test_engine_run.py` pass with their expectations unedited, apart from the one that names the hand-off after `G` if its planted ledger gains Phase D lines.
