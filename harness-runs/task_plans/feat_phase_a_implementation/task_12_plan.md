### Task 12 — Add the implementation row to the task engine's `PHASE_TABLES`

**Goal:** The task engine's phase table carries Phase A: `PHASE_TABLES["task"]` is `(PLANNING_PHASE, IMPLEMENTATION_PHASE)`, so `devscene-run-driver --engine task` loads `<flows>/task_implementation.graph.json`, hashes it with the others, runs the row after planning, and hands off at the next open ledger entry.

**Depends on:**
- Task 10: `host/loop_rows.py` exports `IMPLEMENTATION_FLOW == "task_implementation"` and `LOOP_ROWS`, and `host/engine_run.py` resolves and runs every flow in `LOOP_ROWS` (`_ROW_RUNNERS`, `loop_resolved`). `loop_rows.py` imports nothing from `host/phases.py`.
- Task 7: `records/ledger.py` → `IMPLEMENTATION_ENTRY == "A"`.
- Task 11: `tests/core_agreement.py` → `CORE_FOR_FLOW` has a `task_implementation` row and `tests/test_core_agreement.py` passes the graph to `phase_table_violations`, so check 15 accepts the row.
- Task 1's graph file, which `cli/templates/scripts/flows/` now ships.

**Where this task stops.** It adds the row and moves the suites that plant a `--flows` directory or pin the task table. The adapter and the resolved check are Task 10's; nothing in `engine_run.py` or `loop_rows.py` changes here.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/phases.py`
- `devscene-flow-host/src/devscene_flow_host/commands/run_driver.py` — docstring only
- `devscene-flow-host/tests/test_phases.py`
- every suite or support module whose drive goes through the real `PHASE_TABLES` — the `devscene-run-driver` command suites, which plant a `--flows` directory: `devscene-flow-host/tests/test_run_driver_command.py` (it copies `task_setup.graph.json` into its planted `flows/`), and any of `devscene-flow-host/tests/test_run_driver_walk.py`, `devscene-flow-host/tests/test_run_driver_control.py`, `devscene-flow-host/tests/test_driver_return_fields.py` and `devscene-flow-host/tests/drive_scripts.py` that plants or copies the graphs or pins the hashed graph list — read each before editing. Not this task's: `tests/test_engine_run.py` (Task 10's; it builds its own tables), `tests/core_agreement.py` and `tests/test_core_agreement.py` (Task 11's), and `tests/test_graph_change.py`, `tests/test_setup_run.py` and `tests/test_screen_dispatch.py`, which build their own graph lists and do not read `PHASE_TABLES`

**Work:**

- [ ] `phases.py`: `IMPLEMENTATION_PHASE: Final = Phase(IMPLEMENTATION_FLOW, (IMPLEMENTATION_ENTRY,), "[impl-drive] ")`, imported names from `host/loop_rows.py` and `records/ledger.py`; `PHASE_TABLES` becomes `{"task": (PLANNING_PHASE, IMPLEMENTATION_PHASE)}`, template order. Keep the module docstring's rule true (it reads no file and runs no phase); if the import creates a cycle at import time, report it as a `blocker` rather than moving Task 10's names.
- [ ] `run_driver.py` docstring: the narration sentence names `[impl-drive] ` for the implementation row beside `[plan-drive] ` and `[setup-drive] `. No code changes: the command already loads `graph_file(flows, phase)` for every table row.
- [ ] `tests/test_phases.py`: the task table's graph files are the planning then the implementation graph; setup-then-table lists three files in that order; `owning_phase(PHASE_TABLES["task"], "A")` is `IMPLEMENTATION_PHASE`; the implementation row owns `A` and nothing else. Expected values are literals written from the rule.
- [ ] Each run-driver suite or support module named above: plant `task_implementation.graph.json` wherever it plants the other two graphs (copied from `cli/templates/scripts/flows/`, as they are), and update every literal list, digest or count of graph files the drive hashes. A drive test whose ledger leaves `A` `[ ]` after planning now runs the loop row: give it a story index with every entry `[x]` and `A` `[x]` where the case is about something else, so its expected hand-off is unchanged, or assert the new hand-off where the case is about the hand-off.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_phases.py` passes.
- Each test file this task edited passes when run alone through `bash scripts/python-service.sh --package devscene-flow-host test tests/<file>.py`.

**Deviations from plan:**
- The plan asked that a drive test whose case is about something else keep its expected hand-off unchanged with `A` `[x]`. That cannot hold: with `A` resolved the hand-off is the next open entry, never `A`. The run-driver suites' ledgers now carry `A` `[x]` followed by `- [ ] A1.5g. …` (as `host/ledger_templates/task.md` orders them), so every hand-off asserted there is now `next: A1.5g`, and each run log gains `[run-drive] phase task_implementation: resolved`.
- The finished story index cannot be planted before a drive that walks planning: the planning row reads an existing story index as a plan already written and skips the writer (seven `test_run_driver_walk.py` cases failed that way). `drive_scripts.py` therefore gains `FINISHED_STORY_INDEX`, `plant_finished_story_index` (used by `test_run_driver_command.py`, whose ledgers have planning resolved) and `finished_index_on_task_plan`, bash the walk and control suites' fake commit wrappers run to write the index on their `task-plan` call.
- `test_phases.py` → `test_an_id_no_row_owns_has_no_phase` now probes `P0` (owned by no row) since `A` is now owned.
- `test_run_driver_command.py` → `test_a_graph_directory_without_the_graph_is_a_fault_naming_the_file` still plants only the setup graph: it pins the planning graph as the first missing one, so planting the implementation graph there would change nothing it asserts.
