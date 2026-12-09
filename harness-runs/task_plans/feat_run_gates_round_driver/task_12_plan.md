### Task 12 — `run_gates_row`: one drive of the Run gates row, and its exits

**Goal:** The runner the engine calls for the `task_run_gates` row. It walks the graph in GraphScene's run mode with the row's signals and boundary rule, then acts on the walk's exit: a tick of `G`, a hand-off at `G`, a park, a pause or a stop. It keeps the orchestrator's duties the task prompt lists for this phase: the STOP and kill-switch checks, the heartbeat lines, the `<escalate>` park, the PAUSE protocol, the ledger flip and the clean-tree commit points.

**Depends on:**
- **Task 2**: graph `task_run_gates`, start `resolve`. Its function nodes are `resolve`, `gates`, `flip` and `push`. Its bindings are `<ask>` (interrupt, resuming at the node itself), `<escalate>` (stop, reason `branch_gone`) and `<gates_end>` (end).
- **Task 8**: `host/time_budget.py` → `EverySet(max_concurrent, *, exempt: frozenset[str])`.
- **Task 10**: `host/run_gates.py` → `RunGatesFunctions(repo_root, main_repo, state_dir, branch, narrate, environ)`, `RUN_GATES_EXEMPT`, and the outcome names. The `gates` function returns `interrupted` when STOP, the kill switch or a PAUSE ended its wait; on a PAUSE it has already stopped the round's process group.
- **Task 4**: `records/ledger.py` → `RUN_GATES_ENTRY = "G"`.

**Where this layer stops.** **Task 14** registers this runner in `host/engine_run.py` → `_ROW_RUNNERS` and adds the row to `PHASE_TABLES`. It also gives `_RowResult` the `next_entry` field this runner fills on a hand-off. Until then this module is reached only by its own suite and Task 13's drive. The runner never reads the gate lane or launches anything itself.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/run_gates_run.py` (new)
- `devscene-flow-host/tests/test_run_gates_run.py` (new)

**Work:**

- [ ] **The request, the result and the entry.**
  - A frozen `RunGatesRequest` with `host/setup_run.py` → `SetupRequest`'s fields that a function-only row needs: `branch`, `worktree`, `main_repo`, `state_dir`, `graph`, `log_path`, `formatter`, `observations`, `narrate`, `environ`, `scratch`.
  - A frozen `RunGatesOutcome(kind: StopKind, consumed: tuple[int, ...], next_entry: str | None)`, `StopKind` from `host/run_exits.py`.
  - The entry follows `run_setup`'s rule for a function-node park (`harness-runs/lessons.md` → *"A resume decision checks the saved walk for a parked step before it reads the ledger"*, *"A park is left only by its answer"*):
    - a saved `Interrupt` for which `host/call_failures.py` → `answered_function_interrupt(graph, interrupt, pairs)` is true (a function node, resuming at itself, with an answered pair raised as `task_run_gates <node>`) is continued with its `resume_outcome`. Never match through `call_failures.setup_origin`: it answers only for a flow in `host/phases.py` → `SETUP_FLOWS`, which `task_run_gates` is not, so every answered park of this row would read unanswered;
    - unanswered, it is `park`: narrate `run_exits.STILL_PARKED_LINE`, run nothing, write nothing;
    - a saved `Call` is continued with `outcome=None`;
    - anything else is `start_run` from `resolve`, because G.0 re-derives the round on every drive.
- [ ] **The run's signals.**
  - Use `FileRunSignals(worktree, state_dir, boundary=EverySet(MAX_CONCURRENT_DISPATCHES, exempt=RUN_GATES_EXEMPT), budget=…)` as `run_planning` builds its budget.
  - Wrap it so that `stop_requested()` is also true while `kill_switch_present(main_repo)`. Without that, a kill switch seen mid-wait would loop `resolve` → `gates`.
  - Use `FileDispatchCounter` and `planning_limits()`, with `NodeSessions` as the `call_sink` only (no dispatch node, so no executor is built: pass GraphScene's own no-dispatch executor or a refusing stub, whichever `start_run` admits). Close every sink in a `finally`.
- [ ] **Acting on the exit.**
  - **`End`**: read `G`'s mark from the ledger. `[x]` → `handed_off`, `next_entry=None`: the engine re-reads the table and finds the row resolved. `[ ]` → `handed_off` with `next_entry=RUN_GATES_ENTRY`, narrating `G: the engine session runs Phase G from here`.
  - **`Interrupt` bound `<ask>` at function node `N`** → `park`. When an open question is already raised by `task_run_gates <N>` + `run_records.RAISED_BY_SUFFIX`, narrate `ALREADY_PARKED_NARRATION` and write nothing. Otherwise write one park through `run_records.write_park`, raised by `task_run_gates <N>`, with `call_failures.function_failure_park`'s title and body quoting the node's `launch_result` reason, then `PARKED_LINE`.
  - **`Stop` bound `<escalate>`** → park as `run_exits.act_on_exit` parks a loop row's `branch_gone`.
  - **`Halt("stop")`** → `act_on_exit` over `PlanningOutcome("kill_switch")` when `kill_switch_present(main_repo)`, else `PlanningOutcome("stop_file")`, as `engine_run` acts before its rows.
  - **`Halt("pause")` and `Halt("undelivered")`** write `run_records.write_pause` with phase `RUN_GATES_PAUSE_PHASE: Final = "G"` and next step `call <N>`, narrate `PAUSED_LINE`, and return `undelivered` for the latter. For a pause, return `budget` when the signals' `halted_by` is `"budget"`, with `time_stop` as `run_planning` passes it on, and `pause` otherwise.
  - Any other exit is a `ValueError` naming it.
  - `consumed` is every answered pair for which `call_failures.function_origin(graph, pair) is not None` (raised as `task_run_gates <node>` at one of the graph's function nodes), whenever a walk ran. A Phase G pair raised by the engine session (origin opening `Phase G`) is never consumed here: G.0 still needs it.
- [ ] **The docstring and `tests/test_run_gates_run.py`.** The docstring states the rule above. Its *"Deliberately not covered"* list names the engine's row loop and the hand-off line (`host/engine_run.py`). The tests plant a worktree, a main checkout, the shipped graph read-only, a fake launcher planted through Task 9's `tests/fake_launcher.py` → `plant_launcher(main_repo, worktree, state_dir, branch, script)`, and a stub commit and push wrapper, with `PD_GATE_POLL_SECS=0`. One case per exit kind:
  - `pass` → `G` `[x]`, `next_entry` `None`;
  - `fail` and `in-session` → `next_entry` `"G"`, the ledger untouched;
  - a launcher refusal → `park` with the park file's `Raised by: task_run_gates gates (script-driven planning)` line;
  - an unanswered saved park → `park`, with nothing launched;
  - an answered park → the launcher re-issued, and the pair in `consumed`;
  - PAUSE mid-wait → `pause` with the pause record's `G` phase, and the launcher's `--stop` recorded;
  - STOP mid-wait → `stop`;
  - the kill switch → `kill_switch`;
  - `push`'s `branch_gone` → park.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_run_gates_run.py` passes.
- The runner builds no `ClaudeExecutor`. Grep the module for `ClaudeExecutor` and find no import.

- **Deviations from plan:**
  - `start_run` / `continue_run` require a `LaunchSink` as `sink`, so `NodeSessions` is passed as `sink` as well as `call_sink`; no stream or usage sink is built. The executor is a local refusing stub, `_NoDispatch`, not GraphScene's `StubExecutor`, which takes a per-node script.
  - A `<escalate>` park goes through `act_on_exit`'s `_escalate`, so it is raised by `push` (the bare function node, per `run_exits` → *"A `Stop` at a `FunctionNode` is raised by that node"*) and titled `Planning escalated at push (branch_gone)`, not `task_run_gates push`. The suite asserts that literal.
  - **Assumption:** `RunGatesOutcome` has no `time_stop` field, so a budget pause carries `time_stop` in the pause record's next step as `call <N>; <time_stop>`, mirroring `run_exits.BUDGET_NEXT_STEP`. Reversible: one `Final` (`BUDGET_NEXT_STEP`) in `host/run_gates_run.py`.
  - **Assumption:** after an `End`, a `G` mark of `[-]` counts as resolved, like `[x]` (`records/ledger.py` → `RESOLVED_VALUES`), since the engine reads it as resolved too. A missing `G` line hands off at `G`. Reversible: the one membership test in `_act`.
  - Added one case beyond the plan's list: an answered pair raised `Phase G …` is not consumed.
