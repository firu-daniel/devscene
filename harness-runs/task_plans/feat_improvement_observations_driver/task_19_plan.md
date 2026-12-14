### Task 19 — Add the observations row's runner and hold its graph to the agreement checks

**Goal:** Make one call run the observations row, and put its graph under the checks every shipped graph passes.

**Depends on:**

- Task 1, the graph `cli/templates/scripts/flows/task_improvement_observations.graph.json`, three function nodes `write`, `commit` and `tick`.
- Task 4, `plugin/instructions/improvement_observations_instructions.md`, the plugin document that states this step.
- Task 17, `host/observations_step.py` → `ObservationsFunctions`, `OBSERVATIONS_FUNCTIONS`, `TICK_OBSERVATIONS`.
- Task 18, `host/single_row.py` → `run_single_row(request, *, functions, executor, pause_phase, already_parked)`, `RowRequest`, `RowOutcome`.

**Where this task stops.** The phase table and its check gain the row in Task 20, which also updates the cases that count rows.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/observations_run.py` (new)
- `devscene-flow-host/tests/test_observations_run.py` (new)
- `devscene-flow-host/tests/core_agreement.py`
- `devscene-flow-host/tests/test_core_agreement.py`

**Work:**

- [ ] **The runner.** `run_observations_row(request: RowRequest) -> RowOutcome` passes `ObservationsFunctions`, the pause phase `D` and its already-parked text. Its executor is never built, because the graph dispatches nothing; one that is asked for is a `ValueError` naming the node.
- [ ] **The runner's tests**, over the real graph: a run that writes, commits and ends; a refused commit that goes to the tick; a refused tick that parks at `tick`, and its answer that re-runs the tick alone; a saved `Call` at `commit` that is continued.
- [ ] **The agreement tables.** `CORE_FOR_FLOW` gives the flow the observations module, and `_FUNCTION_TABLES` gives it `OBSERVATIONS_FUNCTIONS`. `_OWED_PARK` gains `TICK_OBSERVATIONS` with `landed_wrong`. The docstring names the graph, and says `commit_observations` owes no park for the same reason `commit_statistics` owes none.
- [ ] **The agreement cases.** The real graph gives no finding. A copy whose `tick` sends `landed_wrong` to a node gives exactly that finding.

**Verification:**

- `tests/test_observations_run.py` and `tests/test_core_agreement.py` pass.
