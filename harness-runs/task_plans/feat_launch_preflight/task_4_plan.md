### Task 4 — Keep each flow's walk in its own store directory

**Goal:** Move a branch's walk from `<stateDir>/.flow_walker_state/<enc>.json` to `<stateDir>/.flow_walker_state/<flow>/<enc>.json`, so a second graph's walk (the setup row's, Tasks 7 and 8) never overwrites the planning walk. A walk left in the old layout is not found, so it is rebuilt, never refused. A `continue` answer to the graph-change park discards every flow's walk and the old-layout file.

**Where this task stops.** It moves the walk file and nothing else:
- **The host's record stores stay per branch.** `round_refusals/`, `revision_findings/` and `printed_reads/` (`host/refusals.py`, `host/revision_findings.py`, `host/printed_reads.py`) are written only by the planning flow's rounds; the setup graph has none. Their modules are not edited.
- **No pins and no watcher-reset change** (`## Context` of the story index).
- **No change to the remote bundle.** `cli/templates/scripts/lib/harness-run-lib.sh` already carries every `<enc>.json` under `.flow_walker_state/` at any depth, at the same relative path.
- **No setup walk.** Opening and walking the setup graph's walk is Task 7's. This task makes `open_walker` choose the store by the graph's own `flow`, which is all Task 7 relies on.
- **No `cli` test.** The `cli` suites that locate the walk through `cli/test/helpers/walker.mjs` → `walkerStatePath`, and `cli/test/remote-run.test.mjs`'s bundle assertion, drive this package's Python, so they read the moved file too. They are in the `cli` layer, so this task does not edit them: **Task 11**, which ships right after this one, moves them to the path this task introduces, `<stateDir>/.flow_walker_state/task_plan_writing/<enc>.json`. Do not run them here.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/store.py`
- `devscene-flow-host/src/devscene_flow_host/host/walking.py`
- `devscene-flow-host/src/devscene_flow_host/host/graph_change.py` — `_discard_walk`
- `devscene-flow-host/src/devscene_flow_host/commands/flow_walker.py` — the no-walk check
- Tests: `devscene-flow-host/tests/test_store.py`, `test_graph_change.py`, `test_flow_walker.py`, and the call sites of `walk_state_path` in `test_planning_run.py`, `test_re_entry.py`, `test_planning_entry.py` and `test_round_gates.py`
- `devscene-flow-host/tests/test_walking.py` — the two-branch case's expected state file
- `devscene-flow-host/tests/test_run_driver_control.py` — `_WALK_STATE` only (Task 8 later edits this file's fixtures and `**Depends on:**` this task)

**Work:**

- [ ] `store.py`:
  - **Paths.** `walk_state_path(repo_root, state_dir, branch, flow)` returns `<repo_root>/<stateDir>/.flow_walker_state/<quote(flow, safe="")>/<quote(branch, safe="")>.json`. An empty `flow` raises `ValueError("a walk's flow is empty")`, as an empty branch already does. `walk_store(repo_root, state_dir, branch, flow, *, lock_timeout=120.0)` follows the new signature. Add `legacy_walk_state_path(repo_root, state_dir, branch)`, the old flat `<enc>.json` path, which only discarding reads.
  - **Docstring.** The rule names the per-flow path. *"Deliberately not covered"* gains that an old-layout walk is never read, so it is rebuilt, and is removed only by the graph-change gate's discard.
- [ ] `walking.py` → `open_walker`: open `walk_store(repo_root, config.state_dir, branch, graph.flow)`. The docstring rule says the store is chosen by the graph's declared `flow`.

  `flow_walker.py`: the `next` / `current` no-walk check reads `walk_store(…, branch, graph.flow)`. Its message names `walk_state_path(…, branch, graph.flow)`, keeping the wording `no walk in progress at {path}: run 'start' first`.
- [ ] `graph_change.py` → `_discard_walk(worktree, state_dir, branch, flows)`: under `RefusalStore`'s lock as today, clear the three record stores, then for each flow in `flows` take that flow's walk store lock and unlink its walk file (`missing_ok=True`). Last, under `FileStateStore(legacy_walk_state_path(...))`'s lock, unlink the old-layout file. `check_graphs` passes the flow names of its `graphs` argument, in order. Extend the module docstring's step-5 `continue` sentence: every hashed flow's walk and the old-layout walk are discarded.
- [ ] Tests:
  - **`test_store.py`.** Rewrite the path cases for the new layout, keeping `feat/x` and `a%b` as branch cases, and add a flow-encoding case. Add one case each for: two flows of one branch keeping separate walks; an old-layout file at `legacy_walk_state_path` not being read by `walk_store(..., flow).read()` (returns `None`); and an empty flow refused with the exact message. Everything written stays inside `.flow_walker_state/`.
  - **`test_graph_change.py`.** A `continue` case planting walks for two flows plus an old-layout file, asserting all three are gone.
  - **`test_flow_walker.py`.** The no-walk message's path becomes `{root}/devscene/.flow_walker_state/task_plan_writing/feat_x.json`, and the saved-state path follows.
  - **The other four suites.** Their `walk_state_path(...)` calls gain the planning flow, `"task_plan_writing"`, with no other change.
  - **The two suites that spell the flat path as a literal.** `test_walking.py`'s two-branch case expects `state_files == ["devscene.config.json", "state/.flow_walker_state/task_plan_writing/feat%2Fa.json"]` after `open_walker(tmp_path, "feat/a", graph, …).start()`. `test_run_driver_control.py` → `_WALK_STATE: Final = "devscene/.flow_walker_state/task_plan_writing/feat_x.json"`. Nothing else in either file changes. Every other literal `flow_walker_state` spelling under `devscene-flow-host/tests` names a record store (`round_refusals/`, `revision_findings/`, `printed_reads/`), which stays per branch, or is a path this task's own `test_store.py` / `test_flow_walker.py` work already rewrites.
- [ ] Leave `cli/templates/scripts/flow-walker.sh` alone. Task 1 already updated its header REPRO line to the per-flow path this task introduces, `<root>/<state_dir>/.flow_walker_state/task_plan_writing/feat_x.json`. Check that the message the command now prints matches that line.

**Verification:**

- Each edited test file passes on its own, run through `bash scripts/python-service.sh --package devscene-flow-host test tests/<file>.py`: `test_store.py`, `test_graph_change.py`, `test_flow_walker.py`, `test_planning_run.py`, `test_re_entry.py`, `test_planning_entry.py`, `test_round_gates.py`, `test_walking.py`, `test_run_driver_control.py`.
- `git grep -n 'walk_state_path\|walk_store(' -- devscene-flow-host/src` shows every call passing a flow.
- `git grep -n 'flow_walker_state' -- devscene-flow-host/tests` finds hardcoded paths as well as calls. Invariant: every hit naming a walk file carries a flow segment (`.flow_walker_state/<flow>/…`), except the old-layout file the `test_store.py` and `test_graph_change.py` cases plant on purpose. Every other hit names a record store (`round_refusals/`, `revision_findings/`, `printed_reads/`) or the bare directory.
