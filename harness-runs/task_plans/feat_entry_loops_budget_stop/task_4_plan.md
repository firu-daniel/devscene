### Task 4 — Add `host/time_budget.py`: the job deadline, the node estimates and the boundary rule

**Goal:** Give the flow host one module that owns what a time check is made of. That is the job's deadline, read from `HARNESS_JOB_DEADLINE_EPOCH`; the seconds a dispatch and a call are estimated to need; `TimeBudget`, which says whether a number of seconds still fits; and the `BoundaryRule` protocol, which decides which pending sets are stopping points and what each needs. `EverySet` is that protocol's default for the planning and setup rows.

**Where this layer stops.** This module reads the environment mapping it is handed, and nothing else: no file, no index, no signal. `FileRunSignals` consumes it in **Task 5**. The loop row's own rule, `UnitBoundary`, is **Task 10's**, built on the protocol defined here.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/time_budget.py` (new)
- `devscene-flow-host/tests/test_time_budget.py` (new)

**Work:**

- [ ] `host/time_budget.py` — module docstring with *"The rule:"* and *"Deliberately not covered"*, per `.claude/context/devscene-flow-host.md` → `## Shared code and constants`. `Final` constants:
  - `DEADLINE_ENV = "HARNESS_JOB_DEADLINE_EPOCH"`. Its writer is `cli/templates/github/workflows/devscene-run.yml`, which sets it to the job's start plus the step timeout on hosted and self-hosted runners alike.
  - `DISPATCH_SECONDS = 960.0`: the measured 95th percentile, 15.5 minutes, rounded up to the whole minute. The docstring cites that workflow's *THE SELF-PAUSE POINT, MEASURED* comment for the figure.
  - `CALL_SECONDS = 60.0`, which the docstring names an allowance, not a measurement.
  - `TIME_STOP_DETAIL = "{needed}s needed, {left}s left before {variable}"`.
- [ ] `read_deadline(environ: Mapping[str, str]) -> int | None`: the value of `DEADLINE_ENV` when it is a non-empty run of ASCII decimal digits, else `None`, which means no deadline. `class TimeBudget`, with `__init__(self, deadline: int | None, *, clock: Callable[[], float] = time.time)`:
  - `fits(seconds: float) -> bool` is `True` with no deadline, else `clock() + seconds <= deadline`.
  - `detail(seconds: float) -> str` renders `TIME_STOP_DETAIL`: `needed` is `seconds` rounded up to an `int`, `left` is `max(0, deadline - clock())` rounded down, and `variable` is `DEADLINE_ENV`. With no deadline it raises `ValueError`, since it is never asked then.
- [ ] `set_seconds(pending: Sequence[Dispatch | Call], max_concurrent: int) -> float`: with `d` the `Dispatch` members, `ceil(d / max_concurrent) * DISPATCH_SECONDS`, plus `CALL_SECONDS` when any member is a `Call`; `0.0` for an empty sequence. `class BoundaryRule(Protocol)` with `seconds(self, pending: Sequence[Dispatch | Call]) -> float | None`: `None` means *not a stopping point — PAUSE and the time check wait*, and a number is what the set, or the unit it starts, needs. `class EverySet` implements it, with `__init__(self, max_concurrent: int)`, and `seconds` returns `set_seconds(pending, max_concurrent)` for every set. `Dispatch` and `Call` come from `graphscene`'s public surface (`.claude/context/devscene-flow-host.md` → `## What it may depend on`).
- [ ] `tests/test_time_budget.py`, opening on the rule it enforces. Every expected value is a literal written from this file's rules, never taken from the module's output.
  - `read_deadline`: unset, `""`, `"12a"`, `" 12"` and `"-5"` are `None`, and `"1790000000"` is `1790000000`.
  - `TimeBudget`, with an in-test clock returning `1000.0` and a deadline of `2000`: `fits(1000.0)` is `True`, `fits(1000.5)` is `False`, `TimeBudget(None).fits(10**9)` is `True`, and `detail(1000.5)` is `"1001s needed, 1000s left before HARNESS_JOB_DEADLINE_EPOCH"`.
  - `set_seconds`, with `max_concurrent` 5: one dispatch is 960; six dispatches are 1920; one call alone is 60; a dispatch and a call are 1020; nothing is 0.
  - `EverySet(5).seconds(...)` equals `set_seconds` for the same set.

  Members are built from `graphscene`'s `Dispatch` and `Call` constructors.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_time_budget.py` passes.
- The module reads no file and imports nothing from `devscene_flow_host.host.run_control`, which imports this module in Task 5, so the two never form a cycle.

- **Deviations from plan:** Evidence downgrade on the whole-tree typecheck. `bash scripts/typecheck.sh` (the configured `commands.typecheck`, run as written from the repository root) ended `FAIL: typecheck (exit 1)` on its `devscene-flow-host typecheck` leg with `Found 9 errors in 4 files (checked 135 source files)`. Every failure lies outside this unit's change: `tests/test_run_control.py:42,44,48,51`, `tests/test_claude_executor.py:583`, `src/devscene_flow_host/host/planning_run.py:291,305` and `src/devscene_flow_host/host/setup_run.py:269,283`. In each, `FileRunSignals` or a test `Signals` still declares `pause_requested(self)` against GraphScene's `RunSignals.pause_requested(self, pending: Sequence[Dispatch | Call])`, which Task 3 (commit `686909a1`) changed and Task 5 brings `FileRunSignals` to. No error names `host/time_budget.py` or `tests/test_time_budget.py`, and every other leg passed, including `devscene-flow-host lint`. The Run gates phase's whole-tree typecheck run verifies this. `tests/test_time_budget.py` (16 passed) and the tree guards `tests/test_boundary.py` and `tests/test_layers.py` (16 passed) were run through `bash scripts/python-service.sh --package devscene-flow-host test …`.
