### Task 8 — Run the branch check and the setup rows first in every drive

**Goal:** Make every drive of `devscene-run-driver` run the preflight before it reads the ledger. The drive order becomes:
1. the kill switch and STOP, unchanged;
2. the branch check: the worktree's current branch must equal `--branch`, else the run fails;
3. the engine's setup rows, each through `run_setup`, where any outcome other than `passed` ends the drive;
4. `require_ledger`;
5. the graph-change gate, whose digest now covers the setup graphs with the phase table's;
6. the phase rows as today.

The command loads the setup rows' graphs and hashes them.

**Depends on:**
- **Task 3.** `records/worktree_branch.py` → `read_current_branch(repo_root) -> str`, which raises `RecordError` for a detached HEAD or a directory that is not a git working tree.
- **Task 5.** `host/phases.py` → `SETUP_TABLES: Mapping[str, tuple[Phase, ...]]`, with the same keys as `PHASE_TABLES` (`"task": (Phase("task_setup", (), "[setup-drive] "),)`), and `table_graph_files(flows, rows)`.
- **Task 7.** `host/setup_run.py` → `SetupRequest(branch, worktree, main_repo, state_dir, graph, log_path, formatter, observations, narrate)` and `async run_setup(request) -> SetupOutcome(kind: "passed" | "park" | "pause" | "stop", consumed, session_rows)`. Its parks and pauses are already written when it returns.
- **Task 1.** `cli/templates/scripts/flows/task_setup.graph.json` is the graph loaded from `--flows`.
- **Task 4.** It already moved `test_run_driver_control.py` → `_WALK_STATE` to the planning walk's per-flow path, `devscene/.flow_walker_state/task_plan_writing/feat_x.json`. Leave that constant as it is; this task's edits to that file are fixture updates only.

**Where this task stops.** The watcher is unchanged: it still launches the driver only after its setup session (`## Context` of the story index). The stdout contract and exit statuses are unchanged. A branch mismatch is a status-`2` fault like any `ValueError`, and a setup park, pause or stop uses the existing `park`, `pause` and `stop` words. The flow-host README is **Task 9's**, and `docs/` is **Task 10's**.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/engine_run.py`
- `devscene-flow-host/src/devscene_flow_host/commands/run_driver.py`
- `devscene-flow-host/tests/drive_scripts.py`
- `devscene-flow-host/tests/test_engine_run.py`
- `devscene-flow-host/tests/test_run_driver_command.py`, `test_run_driver_walk.py`, `test_run_driver_control.py` — fixture updates

**Work:**

- [ ] `engine_run.py`:
  - **`EngineRequest`** gains a required `setup: tuple[Phase, ...]`, and `graphs` holds the setup flows too.
  - **The branch check.** After the kill switch and STOP, `current = read_current_branch(worktree)`. If it differs from `branch`, raise `ValueError(BRANCH_MISMATCH.format(current=current, branch=branch))`, with `BRANCH_MISMATCH: Final = "the worktree is on branch '{current}', not '{branch}'"`.
  - **The setup rows.** For each row of `request.setup` in order, call `run_setup(SetupRequest(…, narrate=request.narrator(phase.narration)))`. Extend `consumed` (without duplicates, via `_extend`) and the session rows. Any kind but `passed` returns `EngineOutcome(kind, consumed=…, session_rows=…)` at once.
  - **Then** `require_ledger`, with its message unchanged. The gate's `consumed` and each row's follow the setup's, in order.
  - **Docstring.** Rewrite the step list to this order. Add that the setup rows run before the ledger and the gate, and that the gate's digest covers them. *"Deliberately not covered"* keeps pins, and drops "the per-flow store", which Task 4 built.
- [ ] `run_driver.py`, `_run`:
  - **Loading.** `setup = SETUP_TABLES[invocation.engine]`, and `graphs = {phase.flow: _graph(invocation.flows, phase) for phase in setup + table}`. A missing setup graph keeps `_graph`'s existing `FileNotFoundError` text.
  - **Passing.** Pass `setup=setup` and `graph_files=table_graph_files(invocation.flows, setup + table)`.
  - **Docstring.** The rule's step list reads "each setup row's and table row's graph". Its narration sentence adds the setup row's `[setup-drive] ` prefix.
- [ ] `drive_scripts.py`: add `plant_run_branch(root: Path, branch: str) -> None`, which runs `git init -b <branch>` with one empty commit in `root` (follow `round_fixtures.py`'s git invocation) and plants `<state>/task_prompts/<branch>_task_prompt.md`. Add `run_digest(flows: Path, flows_in_order: Sequence[str]) -> str`: the canonical digest over the named graphs, computed from the rule `records/graph_hash.py` states, as `graph_digest` does for one. Every driver suite's recorded `- graph-hash:` line uses `run_digest(flows, ("task_setup", "task_plan_writing"))`.
- [ ] `test_engine_run.py`:
  - **Fixtures.** Every fixture calls `plant_run_branch` and records the two-graph digest. `EngineRequest` gets `setup=SETUP_TABLES["task"]` and the setup graph loaded from `_FLOWS`.
  - **New cases**, each with literal expected values:
    - a worktree on another branch raises `ValueError` with the exact `BRANCH_MISMATCH` text, writing nothing and running no row;
    - a detached HEAD propagates `read_current_branch`'s `RecordError`;
    - with the task prompt removed and **no ledger**, the drive returns `park` with `question_1.md` raised by `task_setup check_task_prompt`, never reaching `require_ledger`;
    - with the prompt present and no ledger, the `require_ledger` `RecordError` keeps its message;
    - a drive that otherwise hands off narrates `[setup-drive] setup: passed` before `[run-drive] phase task_plan_writing: resolved`;
    - a ledger recording the **one-graph** digest of `task_plan_writing` alone (a run paused before this branch) parks once on the graph-change question.
  - **The header** names the new rule.
- [ ] The three command suites: their fixtures call `plant_run_branch` where they do not already create a git repository on the run branch, plant the task prompt, and record `run_digest(...)`. Change no expected stdout. The one expected log the setup row adds, `[setup-drive] setup: passed`, is asserted where a suite compares the whole log. `test_run_driver_command.py`'s missing-graph case (`no planning graph at {flows}/task_plan_writing.graph.json`) keeps passing with both graphs absent: the setup graph is loaded first, so plant it in that case's `flows` directory and leave only the planning graph missing.

**Verification:**

- Each edited test file passes on its own, run through `bash scripts/python-service.sh --package devscene-flow-host test tests/<file>.py`: `test_engine_run.py`, `test_run_driver_command.py`, `test_run_driver_walk.py`, `test_run_driver_control.py`.
- In `test_engine_run.py`'s prompt-missing case, the planning walk file `<state>/.flow_walker_state/task_plan_writing/<enc>.json` does not exist after the drive: nothing past the setup row ran.
