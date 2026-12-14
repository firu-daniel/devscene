### Task 18 — Extract the statistics row's walk into a shared single-row runner

**Goal:** Move what `run_statistics_row` does for any one-walk row into a module of its own, with no change in behaviour, so the observations row does not copy it.

**Depends on:** Task 11, after which `StatisticsOutcome` holds `kind` and `consumed` only.

**What is the row's own.** Of `host/statistics_run.py`, only four things belong to the statistics: its function host, its executor, its pause phase and its already-parked text. The rest is the entry decision over the saved walk, the signals and the counter, the run, and acting on the exit.

**Where this task stops.** No new row is added. `host/run_gates_run.py` and `host/setup_run.py` have their own entry rules and stay as they are.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/single_row.py` (new)
- `devscene-flow-host/src/devscene_flow_host/host/statistics_run.py`
- `devscene-flow-host/tests/test_single_row.py` (new)

**Work:**

- [ ] **The runner.** `run_single_row(request: RowRequest, *, functions: FunctionHost, executor: Callable[[NodeSessions], Executor], pause_phase: str, already_parked: str) -> RowOutcome`. `RowRequest` has `StatisticsRequest`'s fields and `RowOutcome` has `kind` and `consumed`. The body is `run_statistics_row`'s and `_act`'s, moved, and the docstring's rule on the entry, the run and the exits moves with it.
- [ ] **The statistics row.** `statistics_run.py` keeps its executor and its constants, and calls the runner. `StatisticsRequest` and `StatisticsOutcome` become names for the shared types, so `engine_run.py` and the statistics suites are not edited.
- [ ] **The test.** `tests/test_single_row.py` drives a small planted graph of function nodes, with an executor that fails if it is ever built: it ends `handed_off` with no session; a saved `Call` is continued; a failed function parks once, and is continued after its answer; a pause names the pending node under the given phase.

**Verification:**

- `tests/test_single_row.py` passes.
- Read off the diff: `StatisticsRequest`, `StatisticsOutcome` and `run_statistics_row` stay importable from `host/statistics_run.py`, the two types with the same fields, and neither `host/engine_run.py` nor a statistics suite is among the changed files.
- `host/statistics_run.py` no longer imports `start_run` or `continue_run`.
