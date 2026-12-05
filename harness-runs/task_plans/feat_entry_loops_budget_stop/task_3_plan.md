### Task 3 — Hand `RunSignals.pause_requested` the set about to go out

**Goal:** Change GraphScene's `RunSignals` protocol so the host is told what it is pausing before: `pause_requested(pending)` receives the members of the pass `clear_set` is clearing. The host can then decide that a set is not a stopping point, or that it does not fit the time left, and GraphScene stays provider- and flow-neutral. This is the research's by-party decision, `docs/run-phases-graph-research/README.md` → *"graphscene: `pause_requested(pending)`"*. GraphScene gains no new halt reason: what the host means by its answer is the host's.

**The contract this task produces, consumed by Task 5:**

```python
class RunSignals(Protocol):
    def stop_requested(self) -> bool: ...
    def pause_requested(self, pending: Sequence[Dispatch | Call]) -> bool: ...
```

`clear_set(members, signals, counter, limits, *, pause_exempt=False)` asks `stop_requested()` once per member, as today. Then, unless `pause_exempt`, it asks `pause_requested(members)` exactly once, passing the same sequence it was handed. A `True` answer returns `Halt("pause", "pause requested before a set of <n>")`, unchanged. A pause-exempt set — every node `atomic_with_predecessor` — is never asked.

**Where this layer stops.** The flow host's `FileRunSignals` (`devscene-flow-host/src/devscene_flow_host/host/run_control.py`) and the in-test signals class in `devscene-flow-host/tests/test_claude_executor.py` keep the no-argument method until **Task 5** gives them the argument. That is the story index's stated window between Task 3 and Task 5; this task edits nothing outside `graphscene/`.

### Targets

- `graphscene/src/graphscene/model/run_control.py`
- `graphscene/src/graphscene/engine/safety.py`
- `graphscene/src/graphscene/engine/set_execution.py`
- `graphscene/README.md`
- `graphscene/tests/engine/test_safety.py`, `graphscene/tests/engine/test_set_execution.py`, `graphscene/tests/engine/test_run_loop.py`, `graphscene/tests/facade/test_run_mode.py`, `graphscene/tests/facade/test_execution_rules.py`, `graphscene/tests/model/test_run_control.py`

**Work:**

- [ ] `model/run_control.py`: `RunSignals.pause_requested` takes `pending: Sequence[Dispatch | Call]`, with `Dispatch` and `Call` imported from `graphscene.model.walk_actions` as the module already imports `End`, `Interrupt`, `Refused` and `Stop`. The protocol docstring becomes *"Answers whether the host has asked the run to stop, or to pause before `pending`, the members of the pass about to go out."* The module docstring's *"Deliberately not covered"* gains one line: whether a pending set is a stopping point, and what it needs, are the host's.
- [ ] `engine/safety.py`: `clear_set` calls `signals.pause_requested(members)`. In the module docstring's rule, *"then `pause_requested` once, unless `pause_exempt`"* becomes *"then `pause_requested(members)` once, handed the set itself, unless `pause_exempt`"*. `engine/set_execution.py`'s docstring bullet on clearing each pass says each pass's members are what `pause_requested` is handed, so a retry pass hands only its retried members.
- [ ] Every in-test class satisfying `RunSignals` in the six test files above takes `pending` and keeps its current answer; `mypy` `strict` over `tests` holds them to the protocol.
- [ ] `tests/engine/test_safety.py`: add cases with an in-test signals class that records each `pending` it is handed.
  - A set of two dispatches and a call hands exactly those three members, in order, once.
  - A `pause_exempt` set is never asked.
  - STOP is still asked once per member before PAUSE.

  `tests/engine/test_set_execution.py`: a retry pass hands only the retried member.
- [ ] `graphscene/README.md` → `## What it is`: the `run_control.py` row, and the execution paragraph that names `RunSignals`, state that `pause_requested` is handed the pending set and that whether that set is a stopping point is the host's.

**Verification:**

- `bash scripts/python-service.sh --package graphscene test tests/engine/test_safety.py` and the same command for each other test file this task edited pass.
- The whole-tree typecheck the unit runs (`commands.typecheck`) reports nothing under `graphscene/`.
- No module under `graphscene/src/graphscene/` names a time, a deadline, a unit or a harness word; the README and the docstrings say *pending set* and *host*.

**Deviations from plan:**

- Whole-tree typecheck (`bash scripts/typecheck.sh`, run as configured) exits 1 with `FAIL: typecheck (exit 1)`. Every graphscene leg passes (`graphscene lint PASS`, `graphscene typecheck PASS`), meeting this task's bullet. The one failing leg is `devscene-flow-host typecheck FAIL` (`Found 9 errors in 4 files`): `devscene-flow-host/tests/test_run_control.py` lines 42, 44, 48, 51 (`FileRunSignals` vs `RunSignals`; calls missing `pending`), `devscene-flow-host/tests/test_claude_executor.py` line 583 (in-test `Signals.pause_requested(self)`), `devscene-flow-host/src/devscene_flow_host/host/planning_run.py` lines 291, 305 and `devscene-flow-host/src/devscene_flow_host/host/setup_run.py` lines 269, 283 (`FileRunSignals` passed as `RunSignals`). These come from this unit's protocol change, but they are the Task 3 → Task 5 window the story index states (`## Context`, the **graphscene.** bullet: *"the flow host's typecheck leg and its run-mode suites report the mismatch until Task 5 lands"*) and this file's **Where this layer stops.** They lie outside `graphscene/`, which this dispatch is limited to. Task 5 closes them, and the Run gates phase's whole-tree typecheck verifies that.
