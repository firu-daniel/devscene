### Task 10 — Replace `devscene-planning-driver` with `devscene-run-driver` and drop the session cap

**Goal:** Ship the run driver's command line, `devscene-run-driver --engine <engine> …`, in place of `devscene-planning-driver`, with no alias. The command and the watcher ship and upgrade together. Drop the session-wide `MAX_TOTAL_DISPATCHES` cap from the driver: the planning row no longer reads the core's `40` and sets no dispatch cap, while each loop keeps its own `iteration` cap from the graph.

**Depends on:**
- **Task 9:** `host/engine_run.py` → `run_engine(EngineRequest) -> EngineOutcome`, `DRIVE_NARRATION = "[run-drive] "` and `NEXT_DONE = "done"`.
  - `EngineRequest` takes `engine`, `table`, `graphs` (flow to loaded `FlowGraph`), `graph_files`, `narrator` (prefix to narrator) and today's `PlanningRequest` fields other than `graph` and `narrate`.
  - `EngineOutcome` has `kind` (a `StopKind` or `"graph_stop"`), `consumed`, `next_entry` (an id or `"done"` on `handed_off`), `session_rows` and `detail`.
- **Task 6:** `host/phases.py` → `PHASE_TABLES`, `ENGINES`, `graph_file(flows, phase)` and `table_graph_files(flows, table)`.
- **Task 8:** `StartWalk.lost_walk: str | None`, which this task's `run_planning` narrates.

**The stdout and exit contract this task produces.** Task 12's watcher parses it, byte for byte.

- **Argv:** `devscene-run-driver --engine <engine> --branch <b> --worktree <w> --main-repo <m> --plugin-dir <p> --flows <f> --log <l> --formatter <fmt> [--plugin-dir-added] -- <agent cli> [<shared session flags>…]`.
  - Every named flag is required with a non-empty value, and a repeated flag keeps its last value.
  - An `--engine` value not in `ENGINES` is a usage fault, `unknown engine '<e>' (known: task)`.
- **`0`, handed off.** Stdout is exactly two lines: `consumed:` then ` <i>` per consumed index, and then `next: <entry>`, where `<entry>` is a ledger id or `done`.
- **`3`, a clean stop.** Stdout is `stopped: <kind>`, then, only when `consumed` is non-empty, a second line `consumed:` then ` <i>` per index. `<kind>` is one of `park`, `pause`, `undelivered`, `stop` and `kill-switch`. `cap` is gone with the cap.
- **`2`, a fault.** Stdout is empty, and stderr carries one `run-driver: <cause>` line. A `graph_stop` outcome is a fault whose cause is the outcome's `detail`. Every other fault is as today: `UsageError`, `RecordError`, `GraphError`, `CommitPointError`, `OSError`, `ValueError`, `LookupError`, or `internal error: <type>: <message>`.
- **Narration:** the planning row's lines keep `[plan-drive] `. The driver's own lines, and a fault's cause once `--log` is known, use `[run-drive] `.

### Targets

- `devscene-flow-host/src/devscene_flow_host/commands/run_driver.py` (new), and `commands/planning_driver.py` (deleted).
- `devscene-flow-host/pyproject.toml` → `[project.scripts]`.
- `devscene-flow-host/src/devscene_flow_host/host/planning_run.py`, `host/run_control.py` and `host/run_exits.py`.
- `devscene-flow-host/src/devscene_flow_host/records/core_limits.py` and `tests/test_core_limits.py` (both deleted).
- `devscene-flow-host/tests/test_planning_driver_command.py`, `test_planning_driver_control.py` and `test_planning_driver_walk.py`, moved to `test_run_driver_command.py`, `test_run_driver_control.py` and `test_run_driver_walk.py`. Also `tests/drive_scripts.py`, `tests/test_run_control.py`, `tests/test_run_exits.py` and `tests/test_planning_run.py`.

**Work:**

- [ ] **The command.** `run_driver.py` replaces `planning_driver.py`, carrying over its shape: `parse`, `main`, `failure`, `answer`, the scratch directory removed file by file, and the session-table observation and `Observations.flush` in a `finally`.
  - **Constants:** `PROGRAM = "devscene-run-driver"`, `PREFIX = "run-driver: "` and `ENGINE_FLAG = "--engine"`.
  - **Graphs:** load every row's graph from `graph_file(flows, phase)` with `load_graph_file`, refusing a missing file or a graph declaring another flow exactly as `_graph` does today. Build the `EngineRequest`, then `run_engine`, then the contract above.
  - **`STOP_WORDS`** maps `park`, `pause`, `undelivered`, `stop` and `kill_switch`.
  - **`pyproject.toml`:** `devscene-run-driver = "devscene_flow_host.commands.run_driver:main"` replaces the `devscene-planning-driver` line.
  - **Docstring:** the module's *"The rule:"* states the argv, the three statuses and the two narration prefixes.
- [ ] **The cap.**
  - `run_control.py` → `planning_limits()` takes no argument and returns `ExecutionLimits(..., dispatch_cap=None, ...)`. Its docstring says the driver sets no session-wide cap and each loop keeps its own.
  - `planning_run.py` stops reading `read_max_total_dispatches`, and its outcome's `dispatch_cap` is `None`.
  - When `decide_planning_entry` returns a `StartWalk` with `lost_walk` set, `planning_run.py` narrates `walk: the saved walk could not be read (<lost_walk>); rebuilt from the ledger` before the start.
  - Its docstring cites `commands/run_driver.py` in place of `commands/planning_driver.py`.
  - Delete `records/core_limits.py` and `tests/test_core_limits.py`.
- [ ] **The cap's halt.** `run_exits.py`: remove the `Halt("cap")` branch, its `MAX_TOTAL_DISPATCHES` halt text and `"cap"` from `StopKind`. GraphScene returns `Halt("cap")` only when a dispatch cap is set, and none is. Cite `commands/run_driver.py` in its docstring. Keep the `cap` **`Stop`** (the `iteration` counter's `onCap` park) exactly as it is.
- [ ] **The suites.**
  - Move the three command suites to their `test_run_driver_*` names. Pass `--engine task`, and expect the second stdout line `next: A` on a converged plan (the task-engine ledger's next open entry).
  - **The console-script pairing, handed to Task 12.** In the moved `test_run_driver_command.py`:
    - `test_the_manifest_declares_the_console_script` now asserts `manifest["project"]["scripts"]["devscene-run-driver"] == "devscene_flow_host.commands.run_driver:main"`;
    - `test_the_watcher_launches_the_declared_name` is **removed**, together with the now-unused `_HARNESS_RUN_LIB` constant. It reads `cli/templates/scripts/lib/harness-run-lib.sh` → `HR_FLOW_HOST_DRIVER`, which only Task 12 changes, so no literal it could assert holds at both Task 10 and Task 12. The pairing check moves to the cli layer: Task 12 adds a case to `cli/test/watcher-planning-driver.test.mjs` asserting that `HR_FLOW_HOST_DRIVER` equals the console-script key of `devscene-flow-host/pyproject.toml` → `[project.scripts]` whose value is `devscene_flow_host.commands.run_driver:main`. Between Task 10 and Task 12 the pairing is unasserted, and no test fails.
  - Expect the first drive's `graph-hash` commit: teach `tests/drive_scripts.py`'s planted wrapper to answer `--artifact graph-hash`, and plant ledgers that already carry the line where a case is not about it.
  - Add a case for a usage fault on an unknown engine, and one for a `graph_stop` answer exiting `2` with the exact `run-driver: ` line.
  - Remove the cap-halt case, and the `cap` expectations in `test_run_control.py`, `test_run_exits.py` and `test_planning_run.py`.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_run_driver_command.py`, `… test tests/test_run_driver_control.py`, `… test tests/test_run_driver_walk.py`, `… test tests/test_run_control.py`, `… test tests/test_run_exits.py` and `… test tests/test_planning_run.py` pass.
- A converged planning walk's log lines carrying `[plan-drive] ` are byte-identical to the moved suite's existing expectations. Only the driver-level lines are new. This guards the story index's first `Top risks:` entry.
- `git grep -n 'devscene-planning-driver\|read_max_total_dispatches\|core_limits' -- devscene-flow-host/src devscene-flow-host/pyproject.toml` finds nothing.

- **Deviations from plan:**
  - *Teaching the planted wrapper `--artifact graph-hash`.* Not needed: `tests/drive_scripts.py` → `return_block` already answers every artifact with `files_committed: 1` and a `commit_sha:`, which `landed_wrong_reason` accepts for the gate's `push=False` commit. `test_run_driver_command.py` → `test_the_first_drive_records_and_commits_the_graph_hash` and `test_run_driver_walk.py` → `test_a_converging_first_drive_records_the_graph_hash_and_narrates_the_same_hand_off` pass against it unchanged. What `drive_scripts.py` gained instead is `graph_digest`, computing the `- graph-hash:` value from `records/graph_hash.py`'s rule. The suites use it to plant ledgers that already carry the line.
  - *The `qa`-off fixture ledgers seed `P2` as `[-]`.* Without that, `test_run_driver_control.py` failed 5 of 11 cases with `run-driver: phase 'task_plan_writing' ended its walk with P2 still open`. The old control and walk suites left `P2` as `[ ]` with `phases.qa` false. The planning row converged without flipping it, and `run_engine`'s row-ended guard faulted on that, as it should. A real ledger seeds `P2` as `[-]` when `phases.qa` is off (`plugin/instructions/autonomous_pause_and_ledger.md` → **Seeded, never flipped.**). So the control ledger now carries `[-]`, and the walk ledger carries `[-]` exactly when its case's `qa` is false. The `[plan-drive] ` hand-off lines are unchanged byte for byte.
  - *A missing graph file keeps today's cause, `no planning graph at <path>`,* because the plan said the refusal stays exactly as `_graph` gives it today. The wording still says "planning graph" even though the driver now loads each table row's graph.
