### Task 14 — Add `run_entry_loop`, one drive of a loop row

**Goal:** Compose one drive of any unit-loop row from the host's pieces, run with GraphScene's `start_run` / `continue_run` to its `RunExit`, as `host/planning_run.py` → `run_planning` composes the planning row's. A phase's item then wires its row with a few lines in `host/engine_run.py` → `_ROW_RUNNERS`: an adapter calling this function and Task 15's `act_on_loop_exit` with its own `LoopRow` and graph. This task writes no `_ROW_RUNNERS` entry and no phase-table row; those are each phase's own item.

**Depends on:** Tasks 5, 10, 11 and 13.
- **Task 5:** `FileRunSignals(repo_root, state_dir, *, budget, boundary)`, with `halted_by` and `time_stop`; and Task 4's `TimeBudget` and `read_deadline`.
- **Task 10:** `LoopRow`, `PICK_NODE`, `EntryLoopFunctions(row, *, repo_root, state_dir, branch, commit_wrapper, push_script, observations, narrate, notes)`, `UnitNotes` and `UnitBoundary(row, *, repo_root, state_dir, branch)`.
- **Task 11:** `LoopPromptBuilder(row, *, repo_root, state_dir, branch, findings)`, `FindingsMemory` and `EntryLoopExecutor(inner, *, row, repo_root, state_dir, branch, notes, findings, documents, narrate)`.
- **Task 13:** `decide_loop_entry(walker, repo_root, state_dir, branch, row)`, returning `LoopDone`, `LoopStillParked(node)`, `ContinueLoop(outcome)` or `StartLoop(entry)`.

**What this task hands on to Task 15:** `LoopOutcome`, with these fields:
- `kind`, a `LoopKind` of `"done"`, `"kill_switch"`, `"stop_file"`, `"parked"` or `"run"`;
- `exit: RunExit | None`;
- `sessions: NodeSessions | None`;
- `pending_nodes: tuple[str, ...]`;
- `time_stop: str | None` — set exactly when the exit is a `"pause"` `Halt` and `signals.halted_by == "budget"`.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/loop_run.py` (new)
- `devscene-flow-host/tests/test_loop_run.py` (new)
- `devscene-flow-host/tests/loop_plants.py` (new) — only when the planning suite's plants cannot be imported as they stand

**Work:**

- [ ] `host/loop_run.py` — docstring with *"The rule:"* in the step order below, and *"Deliberately not covered"*: acting on the exit (Task 15), the `_ROW_RUNNERS` adapter, and archiving pairs. `@dataclass(frozen=True) class LoopRequest` holds `PlanningRequest`'s fields, `graph` included, plus `row: LoopRow`. `LoopOutcome` and `LoopKind` are as above.
- [ ] `async def run_entry_loop(request: LoopRequest) -> LoopOutcome`, in `run_planning`'s order:
  1. The kill switch present in the main checkout is `kind="kill_switch"`, and `<stateDir>/STOP` is `kind="stop_file"`, each before anything is written.
  2. The dispatch counter is reset and the walker opened (`host/walking.py` → `open_walker`).
  3. The drive start runs: `host/drive_start.py` → `prepare_drive` over the main checkout's push and restore scripts, with `keep_walk` from `answered_function_park`.
  4. `decide_loop_entry` is asked. `LoopDone` is `kind="done"`; `LoopStillParked` is `kind="parked"` with the node as `pending_nodes`.
- [ ] Then it composes and runs. Reuse `host/planning_run.py` → `graph_contracts` and `host/run_control.py` → `planning_limits()`; do not copy them. Import each name from the module that defines it: `host/planning_run.py` only imports `planning_limits` and declares no `__all__`, so importing it from there fails `mypy` `strict` (`no_implicit_reexport`) (`.claude/context/devscene-flow-host.md` → `## The internal layers`, *"each imports the defining module of what it needs"*).
  - `NodeSessions` serves as the stream, usage, launch and call sink, closed in a `finally`.
  - The executor is `ClaudeExecutor` with `agent_prompt_builder` set to a `LoopPromptBuilder`, and its environment is `host/agent_flags.py` → `session_env(request.environ, venv=request.venv)`, so no node session inherits the flow host's Python environment.
  - `ClaudeExecutor` is wrapped in an `EntryLoopExecutor` sharing that builder's `FindingsMemory`, one `UnitNotes`, and `documents=sessions.return_document`.
  - The function host is `EntryLoopFunctions` over the main checkout's commit wrapper and push script, sharing that `UnitNotes`.
  - The signals are `FileRunSignals(worktree, state_dir, budget=TimeBudget(read_deadline(request.environ)), boundary=UnitBoundary(…))`.
  - `StartLoop` runs `start_run(…, entry=PICK_NODE)` and `ContinueLoop` runs `continue_run(…, outcome=…)`, each with `failure_outcome=FAILURE_OUTCOME` (from `host/call_failures.py`) and `undelivered_limit=UNDELIVERED_LIMIT` (from `host/run_control.py`).
  - A `Halt` exit carries the pending nodes, read from `walker.current()` as `run_planning`'s `_pending` reads them.
- [ ] `tests/test_loop_run.py` opens on its rule. It uses the fake `claude` session of `tests/fake_claude.py`, the planted plugin, agent contracts and main-checkout scripts that `tests/test_planning_run.py` plants, and `entry_loop_graph(review=False, already_passing_closes=False)` from Task 12. Cases:
  - the kill switch and `STOP`, each with no session launched;
  - one open `Task` whose implementer returns `implemented` ends in an `End`, with the entry `[x]` through the planted wrapper and one push;
  - an open question raised by `implement` is `kind="parked"` with no session;
  - with two open entries and `environ` carrying `HARNESS_JOB_DEADLINE_EPOCH="1"`, exactly one unit runs, then the run halts with `time_stop` set;
  - without the variable both units run.

  Set `PD_BACKOFF_SECS=0`.

  On those plants: import `tests/test_planning_run.py`'s helpers by module name where they are module-level functions. Where they are not, put the plants this suite needs in a new support module, `tests/loop_plants.py`, with its own docstring rule (`.claude/context/devscene-flow-host.md` → `## What accompanies a new unit here`, *A test-support module*). Never edit `tests/test_planning_run.py`, which Task 6 owns on this branch.
- [ ] In the same suite, where the fake session records its environment: a run whose `request.environ` carries `VIRTUAL_ENV` and `PYTHONPATH` launches its node session without either (`host/agent_flags.py` → `FLOW_HOST_LAUNCH_VARIABLES`). This is the task prompt's lead *"Node sessions must not inherit the flow host's venv"*, observed on the loop's own launch.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_loop_run.py` passes.
- The deadline case launches the implementer exactly once: the first unit of a drive always runs.
- **Deviations from plan:**
  - The node sessions run `tests/fake_planning_agent.py`, not `tests/fake_claude.py`: `fake_claude.py`'s scenario answers every launch with the same fixed stdout and records no environment, so it can neither return the `layer-implementer` `implemented` document per call nor show the `VIRTUAL_ENV` / `PYTHONPATH` case; `fake_planning_agent.py` is the fake `claude` session `tests/test_planning_run.py` uses and records both variables.
  - `tests/test_planning_run.py`'s plants are private (`_plant_repo`, `_plant_wrapper`) and plant a planning ledger and an `--artifact` wrapper, so `tests/loop_plants.py` was added with a `--unit` wrapper that ticks the index; the push and restore fakes are imported from `tests/drive_scripts.py`.
  - The pending nodes are read by a local `_pending_nodes` in `host/loop_run.py` that follows `run_planning`'s `_pending` without the round, since `_pending` is private to `host/planning_run.py`.
