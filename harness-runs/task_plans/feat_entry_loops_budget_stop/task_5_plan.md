### Task 5 — Make `FileRunSignals` answer PAUSE and the time check per pending set

**Goal:** Bring the flow host's `RunSignals` implementation up to Task 3's protocol. `FileRunSignals.pause_requested(pending)` asks its `BoundaryRule` whether the set is a stopping point. At a stopping point it answers PAUSE (`<stateDir>/PAUSE` exists) first, then the time check (the set's seconds do not fit its `TimeBudget`). It remembers which of the two said yes, so the host can tell a time stop from a PAUSE. A row's run always sends its first set.

**Depends on:** Task 3 and Task 4.
- **Task 3** changed GraphScene's protocol to `pause_requested(self, pending: Sequence[Dispatch | Call]) -> bool`, and `clear_set` now hands each cleared pass's members to it, never for a pause-exempt set.
- **Task 4** produced `host/time_budget.py`: `TimeBudget` (`fits(seconds)`, `detail(seconds)`), `BoundaryRule` (`seconds(pending) -> float | None`) and `EverySet(max_concurrent)`.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/run_control.py`
- `devscene-flow-host/tests/test_run_control.py`
- `devscene-flow-host/tests/test_claude_executor.py` — its in-test signals class only

**Work:**

- [ ] `FileRunSignals.__init__(self, repo_root: Path, state_dir: str, *, budget: TimeBudget | None = None, boundary: BoundaryRule | None = None)`: a `None` boundary is `EverySet(MAX_CONCURRENT_DISPATCHES)`. The existing positional call `FileRunSignals(worktree, state_dir)` in `host/planning_run.py`, `host/setup_run.py` and `host/engine_run.py` keeps today's behaviour unchanged: every set a stopping point, no time check.
- [ ] `pause_requested(self, pending: Sequence[Dispatch | Call]) -> bool`, in this order:
  1. `seconds = boundary.seconds(pending)`; `None` is `False`, with nothing recorded.
  2. `<stateDir>/PAUSE` existing, re-read on every call as today: record `halted_by = "pause"` and answer `True`.
  3. A budget is given, this is not the first stopping point this object has answered, and `not budget.fits(seconds)`: record `halted_by = "budget"` and `time_stop = budget.detail(seconds)`, and answer `True`.
  4. Otherwise `False`.

  The first stopping point answered is consumed whatever the answer, so the first set of a row's run always goes out on time (the story index's first `Top risks:` entry). Expose `halted_by: HaltedBy | None`, with `HaltedBy: TypeAlias = Literal["pause", "budget"]`, and `time_stop: str | None` as read-only properties, both `None` until a `True` answer. `stop_requested` is unchanged.
- [ ] Module docstring: the rule's `FileRunSignals` bullet gains the order above, the first-stopping-point exemption and the two properties. *"Deliberately not covered"* gains: which sets a row treats as stopping points, which is the caller's `BoundaryRule`, and what a time stop does afterwards, which is the row's exit code.
- [ ] `tests/test_run_control.py` — cases with a planted `<stateDir>` under `tmp_path`, an in-test `BoundaryRule` and a `TimeBudget` over an in-test clock:
  - A rule answering `None` makes `pause_requested` `False` even with `PAUSE` present.
  - `PAUSE` present answers `True` with `halted_by == "pause"`.
  - A budget that does not fit answers `False` at the first stopping point and `True` at the second, with `halted_by == "budget"` and `time_stop` equal to the literal `TIME_STOP_DETAIL` rendering.
  - `PAUSE` wins over the budget.
  - No budget never stops on time.
- [ ] `tests/test_claude_executor.py`: its in-test signals class's `pause_requested` takes `pending`, and nothing else in that file changes.

**Verification:**

- **Deviations from plan:** `tests/test_claude_executor.py` also gains `Call` in its `from graphscene import (…)` list, which the new `pending: Sequence[Dispatch | Call]` annotation needs; nothing else in that file changed. `tests/test_run_control.py` carries one case beyond the five listed: a set the rule answers `None` for does not consume the first-stopping-point exemption.
- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_run_control.py` and `… test tests/test_claude_executor.py` pass.
- The whole-tree typecheck the unit runs (`commands.typecheck`) no longer reports the `RunSignals` mismatch the story index says lasts from Task 3 to this task.
