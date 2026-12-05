### Task 15 — Act on a loop row's exit, the budget stop included

**Goal:** Do, for a loop row, what `host/run_exits.py` → `act_on_exit` does for the planning row once its walk has stopped: narrate, write the pause or the park, add the observation, and return the `StopKind` the run driver prints. The loop's stops all fall at `pick`, a clean boundary after a commit, so no exit here makes a partial commit. A time stop returns `budget` and writes the pause record a PAUSE writes, which **Task 1's** watcher classifies from the driver's `stopped: budget` line.

**Depends on:** Tasks 6, 10, 13 and 14.
- **Task 6:** `host/run_exits.py` → `StopKind` including `"budget"`, plus its reusable `Final`s `KILL_SWITCH_LINE`, `PAUSED_LINE`, `PARKED_LINE`, `STILL_PARKED_LINE`, `FLOW_EFFICIENCY`, `SILENT_FAILURE`, `PAUSED_COST`, `PARKED_COST` and `NO_DISPATCH_COST`.
- **Task 10:** `LoopRow` and `loop_path`.
- **Task 13:** `decide_loop_entry` finds a park by its origin being one of the graph's node ids. So **every park this task writes is raised by a node id of the graph**, read the way `host/call_failures.py` → `function_origin` reads it.
- **Task 14:** `LoopOutcome`, with fields `kind` (`"done"`, `"kill_switch"`, `"stop_file"`, `"parked"` or `"run"`), `exit`, `sessions`, `pending_nodes` and `time_stop`.

**What this task hands on:** a phase's item calls `act_on_loop_exit` from its `_ROW_RUNNERS` adapter, as `host/engine_run.py` → `_run_planning_row` calls `act_on_exit`.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/loop_exits.py` (new)
- `devscene-flow-host/tests/test_loop_exits.py` (new)

**Work:**

- [ ] `host/loop_exits.py` → `async def act_on_loop_exit(outcome: LoopOutcome, *, row: LoopRow, graph: FlowGraph, repo_root: Path, main_repo: Path, state_dir: str, branch: str, observations: Observations, narrate: Callable[[str], None], now: datetime) -> StopKind`. It writes through `host/run_records.py` → `write_pause` and `write_park`, and imports the `Final`s it shares from `host/run_exits.py` rather than retyping them. Its docstring opens on *"The rule:"*, listing the arms below in order, then carries a *"Deliberately not covered"* list naming: the partial commit, which no loop exit makes because every loop stop falls at `pick` after a commit; running the drive (`host/loop_run.py` → `run_entry_loop`, Task 14); and the `_ROW_RUNNERS` adapter that calls this function (each phase's own item).
- [ ] The end and the halts:
  - **The end.** `"done"` and an `End` narrate `LOOP_DONE_LINE = "{row}: no open entry left in {index}"` and return `"handed_off"`.
  - **The kill switch.** `"kill_switch"` narrates `KILL_SWITCH_LINE` and observes `FLOW_EFFICIENCY` with `LOOP_KILL_SWITCH_PROBLEM = "The global kill switch ended the {row} loop"`.
  - **STOP.** `"stop_file"` and `Halt("stop")` narrate `LOOP_STOP_LINE = "Halted by STOP file at {state_dir}/STOP. Delete the file and resume the run to continue."` and return `"stop"`.
  - **Still parked.** `"parked"` narrates `STILL_PARKED_LINE` and returns `"park"`.
- [ ] The pauses:
  - **PAUSE.** `Halt("pause")` without `time_stop` writes the pause with phase `LOOP_PAUSE_PHASE = "{row} loop"` and next step `LOOP_NEXT_STEP = "pick the next open entry of {index}"`. It narrates `PAUSED_LINE`, observes `LOOP_PAUSE_PROBLEM`, and returns `"pause"`.
  - **The time stop.** With `time_stop` it writes phase `LOOP_BUDGET_PHASE = "{row} loop (job time limit)"` and next step `LOOP_NEXT_STEP` followed by `; ` and the detail. It observes `LOOP_BUDGET_PROBLEM = "The job's remaining time stopped the {row} loop before a unit that did not fit"`, and returns `"budget"`.
  - **API overload.** `Halt("undelivered")` writes phase `"{row} loop (API overload)"` with the halt's detail and returns `"undelivered"`.

  `{index}` is the row's rendered index path.
- [ ] The parks:
  - **A function-node park.** An `Interrupt` at a `FunctionNode` parks through `host/call_failures.py` → `function_failure_park` with that node's `launch_result`, as `act_on_exit` does, and returns `"park"`. Any other `Interrupt` is a `ValueError`: the loop graph's only interrupts are function-node parks.
  - **An escalation.** A `Stop` writes one park raised by `stop.node`, titled `LOOP_ESCALATION_TITLE = "{row} loop escalated at {node} ({reason})"`. Its body names the unit, from the index's first open entry and the row's `unit_label`, and the reason. For `blocker` it quotes the implementer's or reviewer's return-document `blocker`, and for `already_passing` its `cause`. It ends with a `## Q1 — How should the {row} loop continue?` section, and returns `"park"`.
  - **A refused step.** A `Refused` writes one park raised by `PICK_NODE`, quoting the reason, observes `SILENT_FAILURE`, and returns `"park"`.
- [ ] `tests/test_loop_exits.py` opens on its rule. It plants a state dir, an index and an in-test sessions stand-in under `tmp_path`, with one case per arm. It asserts the returned kind, the exact `- phase:` and `- next step:` lines of `PAUSE_PROGRESS.md`, that `PAUSE_ACK` exists for each pause, and each park's `Raised by: <node>` line and `## Q` heading. It asserts that no arm calls the commit wrapper, by planting none. It also asserts the budget and pause arms differ only in phase, next step and observation.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_loop_exits.py` passes.
- Every park the suite writes names a node id of `entry_loop_graph(…)` as its origin, the property Task 13's still-parked check reads.
  - **Deviations from plan:**
    - The plan named no observation for STOP; it observes `LOOP_STOP_PROBLEM` ("A STOP file ended the {row} loop") as `act_on_exit` observes `STOP_PROBLEM`, with `PRESENT_EVIDENCE` and `NO_FURTHER_DISPATCH_COST` imported from `host/run_exits.py`.
    - The plan left the undelivered next step, the `LOOP_PAUSE_PROBLEM` text and the function-park and escalation observations unstated. They follow `act_on_exit`'s shape in loop wording: `LOOP_UNDELIVERED_NEXT_STEP` is `LOOP_NEXT_STEP` + `; three consecutive dispatches undelivered: {detail}`; `LOOP_PAUSE_PROBLEM` is "A PAUSE request paused the {row} loop at a unit boundary"; the call-failure, held-push, landed-wrong and escalation problems are `LOOP_*_PROBLEM` constants naming the `{row} loop`.
    - An escalation's body also carries the `Stop`'s `summary` when present (a `cap` escalation's only detail), and an `error` escalation quotes the stopped node's launch reason; an escalation with no open entry names `no open entry of <index>` as its unit.
    - A `Halt("cap")` is a `ValueError`, since `planning_limits` sets no dispatch cap; `act_on_exit` would have read it as undelivered.
    - The reused costs `PAUSED_COST` and `PARKED_COST` read "planning paused" / "planning parked", as the plan's Task 6 list names them for reuse.
