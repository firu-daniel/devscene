### Task 9 — Add `run_engine`, the phase loop over the table

**Goal:** Write the run driver's one loop in the `host` layer:
- check the kill switch, STOP and the ledger;
- run the graph-change gate before anything else;
- walk the engine's phase table in order, re-reading the committed ledger before every phase and carrying nothing between phases in memory;
- hand off with the first open ledger entry that no row owns, or `done`.

**Depends on:**
- **Task 6, `host/phases.py`:**
  - `Phase(flow, entries, narration)`;
  - `PHASE_TABLES["task"] == (PLANNING_PHASE,)`, where `PLANNING_PHASE = Phase("task_plan_writing", ("P1", "P2", "P3"), "[plan-drive] ")`;
  - `table_graph_files(flows, table)`, `owning_phase(table, id)`, `first_open_entry(entries)`.
- **Task 5:** `records/ledger.py` → `read_ledger_entries(repo_root, state_dir, branch) -> tuple[LedgerEntry, ...]` and `require_ledger`.
- **Task 7:** `host/graph_change.py` → `check_graphs(*, worktree, state_dir, branch, graphs, wrapper, narrate) -> GraphGate`, whose `kind` is one of `unchanged`, `recorded`, `accepted`, `parked` and `stop`, with `consumed` and `detail`.
- **Task 8:** `host/planning_entry.py` → `planning_resolved(walker, repo_root, state_dir, branch) -> bool`. It is `True` only when `P1`–`P3` are resolved and no function-node park is saved, and it runs no script.

It calls today's `host/planning_run.py` → `run_planning(PlanningRequest) -> PlanningOutcome` and `host/run_exits.py` → `act_on_exit(outcome, …) -> StopKind` unchanged in signature. Task 10 edits their bodies but not their interfaces.

**The contract this task produces.** Task 10's command consumes it.

- **`host/engine_run.py` (new) → `DRIVE_NARRATION: Final = "[run-drive] "`, `NEXT_DONE: Final = "done"`.**
- **`EngineRequest`**, a frozen dataclass. It carries every `PlanningRequest` field except `graph` and `narrate`:
  - `branch`, `worktree`, `main_repo`, `plugin_dir`, `log_path`, `formatter`, `plugin_dir_added`, `command`, `shared_args`, `environ`, `venv`, `scratch`, `observations`;
  - plus `engine: str`, `table: tuple[Phase, ...]`, `graphs: Mapping[str, FlowGraph]` keyed by flow (already loaded by the command), and `graph_files: tuple[tuple[str, Path], ...]` (`table_graph_files`' result);
  - plus `narrator: Callable[[str], Callable[[str], None]]`, which returns the log narrator for a prefix.
- **`EngineKind: TypeAlias = StopKind | Literal["graph_stop"]`** and **`EngineOutcome`**, a frozen dataclass:
  - `kind: EngineKind`;
  - `consumed: tuple[int, ...]`: the gate's, then each row's `PlanningOutcome.consumed`, in order, without duplicates;
  - `next_entry: str | None`: a ledger id or `NEXT_DONE` on `handed_off`, else `None`;
  - `session_rows: tuple[str, ...]`: every row's `NodeSessions.rows`, in order;
  - `detail: str | None`: the gate's `detail` on `graph_stop`.
- **`async def run_engine(request: EngineRequest) -> EngineOutcome`**, in this order:
  1. **Kill switch and STOP.** If `kill_switch_present(main_repo)` or the worktree's STOP holds, call `act_on_exit(PlanningOutcome("kill_switch" | "stop_file"), …)` with the first row's graph and that row's narrator, so the narration is today's, and return its kind.
  2. **The ledger.** `require_ledger`. A missing ledger is the same `RecordError` `run_planning` raises: the message, then `; ` and `planning_run.SETUP_CREATES_LEDGER`.
  3. **The graph gate.** Call `check_graphs` with `DRIVE_NARRATION`'s narrator and the main checkout's commit wrapper (`commit_points.commit_wrapper_path(main_repo)`).
     - `parked` returns kind `park` with the gate's `consumed`;
     - `stop` returns kind `graph_stop` with `detail` and `consumed`;
     - every other kind continues, keeping `consumed`.
  4. **The rows.** For each `Phase` of the table, in order:
     - open its walker (`host/walking.py` → `open_walker(worktree, branch, graphs[phase.flow])`);
     - if `planning_resolved(...)`, narrate `phase <flow>: resolved` with `DRIVE_NARRATION` and go to the next row, with no publish, restore or session;
     - otherwise build the `PlanningRequest`, with `graph=graphs[phase.flow]` and `narrate=narrator(phase.narration)`, `await run_planning(...)`, then `act_on_exit(...)` with that same narrator;
     - a `handed_off` kind means the row ended. Re-read the ledger by starting the table again from its first row;
     - any other kind returns at once with the accumulated `consumed` and rows.

     The table's only flow on this branch, `task_plan_writing`, runs through `run_planning`. Any other row flow is `ValueError(f"no runner for phase '{flow}'")`.
  5. **The guard.** A row whose walk ended (`handed_off`) but which is picked again in the same drive without `planning_resolved` becoming `True` is `ValueError(f"phase '{flow}' ended its walk with {open ids} still open")`, a fault. The rule is that the same entry picked twice without a tick is a failure, never a loop.
  6. **The hand-off.** Once every row is resolved, `first_open_entry(read_ledger_entries(...))`:
     - `None` gives `next_entry=NEXT_DONE`;
     - an id `owning_phase` maps to a row is the step-5 fault;
     - otherwise that id.

     Narrate `hand-off: next <entry>` with `DRIVE_NARRATION`, and return kind `handed_off`.

**What this task does not do.** It parses no argv, prints no stdout line, maps no exit status and flushes no observations; that is Task 10's command. It changes neither `run_planning` nor `act_on_exit`. It adds no row and no pin.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/engine_run.py` (new).
- `devscene-flow-host/tests/test_engine_run.py` (new).

**Work:**

- [ ] `engine_run.py`: write the module above in the `host` layer. Its docstring's *"The rule:"* gives the six steps in order and says nothing passes between phases in memory. *"Deliberately not covered"*: pins, the per-flow store, the boundary time check and rows for later phases, each left to its own item.
- [ ] Step 4's runner: a private `_ROW_RUNNERS` mapping from flow to an async callable. Its one entry, `task_plan_writing`, wraps `run_planning` plus `act_on_exit`, so a later phase item adds a runner rather than a branch in the loop.
- [ ] `test_engine_run.py`: open with *"The rule this file exists to enforce"*. Plant the configuration, the ledger, the graph and a fake commit wrapper under `tmp_path`, reusing `tests/drive_scripts.py`'s planting helpers where they fit. Every case below runs without a node session:
  - kill switch present, giving `kill_switch` and today's narration line;
  - no ledger, giving the exact `RecordError`;
  - a graph-change park, giving `park` with no row run;
  - a `stop` answer, giving `graph_stop` and its `detail`;
  - `P0`–`P3` `[x]` and `A` open with no saved walk, giving `handed_off`, `next_entry="A"`, no restore script run (assert on a planted restore script's marker file), and `[run-drive] phase task_plan_writing: resolved` then `[run-drive] hand-off: next A` in the log;
  - every entry resolved, giving `next_entry="done"`;
  - `P3` `[x]` with a saved unanswered function-node `Interrupt`, giving the row run, and so not `resolved`. Assert that `run_planning` was reached through its `parked` outcome.

  Walking a whole planning row end to end is the command suites' (Task 10).

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_engine_run.py` passes.
- The resolved-row case runs neither the push nor the restore script. That keeps launches past planning exactly as today, which is the story index's first `Top risks:` entry.
  - **Deviations from plan:** The step-5 fault's `{open ids}` is the row's own entries marked `[ ]` in `read_ledger_entries`, joined with `, `; the plan does not say what an empty list renders as, so it renders `none`. The suite adds one case beyond the plan's list: a row flow with no runner raises `no runner for phase 'other_flow'`.
