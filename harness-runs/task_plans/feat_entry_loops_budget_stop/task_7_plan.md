### Task 7 — Print `stopped: budget` from `devscene-run-driver`

**Goal:** Make the run driver answer a budget stop on its wire: exit `3` and the first stdout line `stopped: budget`, then the optional `consumed:` line as for every other clean stop.

**Depends on:** Task 6, which added `"budget"` to `host/run_exits.py` → `StopKind` and returns it from `act_on_exit`. `run_engine` returns an `EngineOutcome` whose `kind` is that value, and `commands/run_driver.py` → `answer` looks the word up in `STOP_WORDS`. Without this task, a budget stop raises `KeyError` and becomes a fault.

**The wire this task fixes, consumed by Task 1's watcher:** status `3`, stdout `stopped: budget\n`, then, when `EngineOutcome.consumed` is non-empty, `consumed:` with ` <i>` per index and a newline. The watcher reads only the first line to tell it apart. The pause record that line accompanies is Task 6's. The flow host's README describes the line in **Task 16**, which owns every README edit of this branch.

### Targets

- `devscene-flow-host/src/devscene_flow_host/commands/run_driver.py`
- `devscene-flow-host/tests/test_run_driver_command.py`

**Work:**

- [ ] `commands/run_driver.py`: `STOP_WORDS` gains `"budget": "budget"`. The module docstring's `3:` bullet lists `budget` among `STOP_WORDS`' values.
- [ ] `tests/test_run_driver_command.py`: `answer(EngineOutcome("budget"))` is `(3, "stopped: budget\n")`, and `answer(EngineOutcome("budget", consumed=(2,)))` is `(3, "stopped: budget\nconsumed: 2\n")`. Both expected strings are written as literals.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_run_driver_command.py` passes.
- `STOP_WORDS` has one entry per `StopKind` member but `handed_off`. Read the two side by side: a missing member is a fault at run time, not at typecheck time.
