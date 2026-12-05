### Task 6 — Stop the planning row before a set that does not fit the job's remaining time

**Goal:** Give the planning row the boundary time check. `run_planning` builds its `FileRunSignals` with a `TimeBudget` over the job's deadline. When the run halts because a set did not fit, `act_on_exit` stops it cleanly with the new stop kind `budget`. It makes the same partial commit and writes the same pause record a PAUSE does, so the watcher's pause arm classifies it. The phase, next-step line and observation it writes are its own.

**Depends on:** Task 4 and Task 5.
- **Task 4** produced `host/time_budget.py` → `read_deadline(environ) -> int | None` and `TimeBudget(deadline)`.
- **Task 5** made `FileRunSignals(repo_root, state_dir, *, budget=None, boundary=None)` answer `pause_requested(pending)`. Its `halted_by` is `"pause"` or `"budget"` after a `True` answer, and its `time_stop` is the rendered detail of a time stop.

GraphScene returns the same `Halt("pause", …)` for both, since Task 3 added no halt reason.

**What this task hands on.** `StopKind` gains `"budget"`. The run driver prints it as `stopped: budget` in **Task 7**; until then `commands/run_driver.py` → `STOP_WORDS` has no entry for it, so Task 7 must follow this task. The pause record written on a budget stop is what **Task 1's** watcher classifies, keyed on that stdout line. It is `write_pause`'s block, with `- phase: planning (job time limit)`, plus `PAUSE_ACK`.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/planning_run.py`
- `devscene-flow-host/src/devscene_flow_host/host/run_exits.py`
- `devscene-flow-host/src/devscene_flow_host/host/engine_run.py` — docstring only
- `devscene-flow-host/tests/test_run_exits.py`
- `devscene-flow-host/tests/test_planning_run.py`

**Work:**

- [ ] `host/planning_run.py`:
  - `run_planning` builds `FileRunSignals(worktree, state_dir, budget=TimeBudget(read_deadline(request.environ)))`. The boundary stays the default `EverySet`, so every set of the planning graph is a stopping point, as today.
  - `PlanningOutcome` gains `time_stop: str | None = None`, set to `signals.time_stop` exactly when the exit is a `Halt` whose reason is `"pause"` and `signals.halted_by == "budget"`.
  - The module docstring's rule gains one bullet stating both. The setup row (`host/setup_run.py`) is unchanged: no budget.
- [ ] `host/run_exits.py`:
  - `StopKind` gains `"budget"`.
  - In `_halt`, a `"pause"` halt whose outcome carries `time_stop` makes the same `_partial` commit a pause makes. It then calls `_pause(BUDGET_PHASE, BUDGET_NEXT_STEP.format(nodes=nodes, detail=outcome.time_stop))` and observes `FLOW_EFFICIENCY`, `BUDGET_PROBLEM`, `BUDGET_EVIDENCE.format(nodes=nodes, detail=…)` and `PAUSED_COST`, and returns `"budget"`.
  - New `Final`s: `BUDGET_PHASE = "planning (job time limit)"`, `BUDGET_NEXT_STEP = "dispatch {nodes}; {detail}"`, `BUDGET_PROBLEM = "The job's remaining time stopped script-driven planning before a set that did not fit"` and `BUDGET_EVIDENCE = "before dispatching {nodes}: {detail}"`.
  - The module docstring's `Halt("pause")` bullet names the budget variant.
- [ ] `host/engine_run.py` docstring: *"Deliberately not covered: Pins, the boundary time check and rows for later phases"* drops *"the boundary time check"*, which `run_planning` now applies through its signals.
- [ ] `tests/test_run_exits.py`: a `PlanningOutcome("run", exit=Halt("pause", …), time_stop="1001s needed, 1000s left before HARNESS_JOB_DEADLINE_EPOCH", pending_nodes=("plan_round",), …)` returns `"budget"`. Its pause record carries `- phase: planning (job time limit)` and `- next step: dispatch plan_round; 1001s needed, 1000s left before HARNESS_JOB_DEADLINE_EPOCH`, `PAUSE_ACK` exists, and one observation carries `BUDGET_PROBLEM`. Use the suite's existing planted wrapper for the partial commit. The same outcome without `time_stop` still returns `"pause"` with `- phase: planning`.
- [ ] `tests/test_planning_run.py`, in its existing fake-`claude` pattern:
  - A run whose `environ` carries `HARNESS_JOB_DEADLINE_EPOCH="1"`, a deadline long past, dispatches its first set, then halts before the second with `time_stop` set.
  - The same walk with the variable absent runs past that point.

  Set `PD_BACKOFF_SECS` to `0` where a retry could wait (`harness-runs/lessons.md` → *"read that backoff from a test-only environment override"*).

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_run_exits.py` and `… test tests/test_planning_run.py` pass.
- The deadline-past case dispatches exactly one set before the halt. That is the first-stopping-point exemption the story index's first `Top risks:` entry relies on.
