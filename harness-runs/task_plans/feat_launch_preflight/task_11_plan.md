### Task 11 — Point the `cli` walker suites at the planning walk's per-flow path

**Goal:** The `cli` suites drive `flow-walker.sh` → `devscene-flow-walker` over this branch's own Python (`cli/test/helpers/walker.mjs` header: the package is copied into the fixture from this build's `dist/python/`), so once Task 4 moves the walk they must look for it where the walker now writes it. Move the shared helper `walkerStatePath` and `cli/test/remote-run.test.mjs`'s bundle assertion to the per-flow path of the planning flow.

**Depends on:** **Task 4.** `devscene-flow-host/src/devscene_flow_host/host/store.py` → `walk_state_path(repo_root, state_dir, branch, flow)` returns `<repo_root>/<stateDir>/.flow_walker_state/<quote(flow, safe="")>/<quote(branch, safe="")>.json`. `devscene-flow-walker` opens the store of the graph's own `flow`, so the planning walk is `<stateDir>/.flow_walker_state/task_plan_writing/<enc>.json`. The flat `<stateDir>/.flow_walker_state/<enc>.json` is never written or read again. The remote bundle (`cli/templates/scripts/lib/harness-run-lib.sh`) already carries every `<enc>.json` under `.flow_walker_state/` at any depth at the same relative path, so it now carries `flow_walker_state/task_plan_writing/<enc>.json`.

**Where this task stops.** It edits two test files and changes no shipped script or source. The walker's Python is Task 4's. The setup graph's walk (`task_setup/`) is written only by the run driver (Tasks 7 and 8), which no `cli` suite here drives, so the helper does not take a flow parameter for it.

**Why the ship order leaves one commit red.** This task ships immediately after Task 4 (readiness entry 5). Between Task 4's commit and this one, the `cli` walker suites read the flat path while the walker writes the per-flow one, so they would fail if run. Nothing runs them there: each unit runs only its own test files, and the Run-gates round's `commands.test` runs only after every entry is committed. The two cannot be one commit because a task stays inside one layer.

### Targets

- `cli/test/helpers/walker.mjs` — `walkerStatePath` and its doc comment
- `cli/test/remote-run.test.mjs` — the slashed-branch save/restore case's bundle assertions

**Work:**

- [ ] `walker.mjs` → `walkerStatePath(dir, branch = 'feat_x')` returns `join(dir, stateDirOf(dir), '.flow_walker_state', FLOW, `${encodeBranch(branch)}.json`)`, where `FLOW` is the module's existing planning-flow constant, `const FLOW = 'task_plan_writing'` (exported as `WALKER_FLOW`). The doc comment says it is the planning flow's walk file for one branch, at `<stateDir>/.flow_walker_state/<flow>/<percent-encoded branch>.json`, and keeps the `store.py` → `walk_state_path` citation. Do not encode the flow segment separately: `task_plan_writing` encodes to itself.
- [ ] `remote-run.test.mjs` → "a walk paused mid-planning in one checkout continues in a fresh one on a slashed branch…": the existence assertion becomes `existsSync(join(out, 'flow_walker_state', 'task_plan_writing', 'feat%2Fx.json'))`, with its message naming the per-flow path. The `carried` filter still keeps only files named `feat%2Fx.json`, and the `walkerStatePath` restore comparison follows the helper. Change nothing else in the case.
- [ ] Re-check the rest with `git grep -n "flow_walker_state" -- cli/test`. Leave alone every hit that plants or asserts a fixture file the shell bundle code copies by name without running the walker: `remote-run.test.mjs`'s `WALKER` / `jobBundle` fixtures, `outer-loop-scripts.test.mjs`'s bundle cases, `remote-save-links.test.mjs`, `check-machine-paths.test.mjs`, `init.test.mjs`, and `flow-walker-hand-off.test.mjs` → `flatStatePath`, which is the bare directory. The walker suites that call `walkerStatePath` (`flow-walker-hand-off`, `flow-walker-resume`, `flow-walker-fan-out`, `flow-walker-ui-and-reentry`, `flow-walker`) follow the helper with no edit.

**Verification:**

- `npm test --workspace cli -- test/remote-run.test.mjs` passes, including the slashed-branch case. Its walker cases skip with the existing `WALKER_SKIP` (`walkerUnavailable()`) reason when the flow-host environment is not provisioned. Provision it first with `bash scripts/python-service.sh provision`, so the case actually runs.
- `cli/test/helpers/walker.mjs` is a helper, not a suite, so it is exercised by the run above through `walkerStatePath`.
- `git grep -n "flow_walker_state" -- cli/test` — invariant: every hit naming a walker-written walk file goes through `walkerStatePath` or carries the `task_plan_writing/` segment. Every remaining hit is a fixture the shell bundle code copies by name, or the bare directory.
  - **Deviations from plan:** `bash scripts/python-service.sh provision` was not run: the flow-host environment was already provisioned, and `npm test --workspace cli -- test/remote-run.test.mjs` reported `# tests 130`, `# pass 130`, `# skipped 0`, with the slashed-branch case `ok 48` executed rather than skipped.
