### Task 9 — Drive planning through `PlanningFunctions` and retire `PlanningHooks`

**Goal:** Make the planning driver run the shipped format-6 graph's function nodes through `PlanningFunctions`, and record each call's `CallRun` row in `NodeSessions`, so an escalation park can name a failed call's reason. Then retire `PlanningHooks`, its suite and its wrapper `_DrivenHooks`.

**Depends on:**

- **Task 5.** `start_run(…, hooks=None, functions: FunctionHost | None = None, call_sink: CallSink | None = None)` and `continue_run` with the same two keywords. A graph naming a function with no host is refused before the walk is touched. A pending `Call` is a walk action.
- **Task 7.** The shipped graph declares `vocabulary.functions` and no hooks.
- **Task 8.** It produced these in `devscene_flow_host.host.planning_functions`:
  - `PlanningFunctions(graph, *, repo_root, state_dir, branch, commit_wrapper)` with `provides`, `async run(call)` and `last_round: int | None`;
  - `commit_round(...)`;
  - `FUNCTIONS`;
  - the constants `UI_TEST_SLOT`, `UI_TEST_INDEX_PATH` and `DONE_OUTCOME`.

**Where this task stops.** The escalate act's commit of a capped round, and continuing a saved `Call` at entry, are Task 10's. Step mode is Task 11's. The README is Task 12's.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/planning_run.py`
- `devscene-flow-host/src/devscene_flow_host/host/node_sessions.py`
- `devscene-flow-host/src/devscene_flow_host/host/run_exits.py` — its `planning_hooks` import and its module docstring's `` `host/planning_hooks.py` `` reference (line 29) only.
- `devscene-flow-host/src/devscene_flow_host/host/planning_entry.py` — its `planning_hooks` import only.
- `devscene-flow-host/src/devscene_flow_host/host/commit_points.py` — the module docstring's `` `host/planning_hooks.py`'s `` reference (line 25) only.
- `devscene-flow-host/src/devscene_flow_host/host/planning_hooks.py` (deleted), `devscene-flow-host/tests/test_planning_hooks.py` (deleted)
- `devscene-flow-host/tests/test_planning_run.py` (including its module docstring's `tests/test_planning_hooks.py` → `_plant_wrapper` reference, line 13), `devscene-flow-host/tests/test_node_sessions.py`, `devscene-flow-host/tests/test_planning_driver_walk.py`, and any other test module that imports `devscene_flow_host.host.planning_hooks`.
- `devscene-flow-host/tests/test_run_exits.py` — the module docstring's `tests/test_planning_hooks.py` reference (line 20) only. Task 10 edits this file's cases afterwards and `**Depends on:**` this task.

**Work:**

- [ ] `planning_run.py`:
  - **The function host.** Build `PlanningFunctions(graph, repo_root=worktree, state_dir=state_dir, branch=branch, commit_wrapper=commit_wrapper_path(request.main_repo))`. Pass it as `functions=` and `sessions` as `call_sink=` to both `start_run` and `continue_run`, and pass no `hooks`.
  - **What it replaces.** Remove `_DrivenHooks`, whose `last_round` and revision-findings clearing `PlanningFunctions` / `commit_round` now do. `PlanningOutcome.last_round` is `functions.last_round`.
  - **A pending call.** `_pending` answers a pending `Call` as `(None, (call.node,))`.
  - **Docstring.** It says the function host replaces the hooks.
- [ ] `node_sessions.py`:
  - `NodeSessions` satisfies `CallSink`. `record_call(run: CallRun)` keeps the run's result under its node, so `launch_result(node)` and `exhausted_attempts(node)` answer for a function node as they do for a dispatch node.
  - It writes no stream line and no narration line, so a drive prints exactly what it printed before.
  - Update its docstring.
- [ ] Retire the hooks.
  - **Imports.** Repoint every import of `devscene_flow_host.host.planning_hooks`, in `run_exits.py`, `planning_entry.py` and every test module that has one, to `devscene_flow_host.host.planning_functions` for `UI_TEST_SLOT` and `UI_TEST_INDEX_PATH`.
  - **Prose references.** Repoint each docstring reference: `commit_points.py` line 25 and `run_exits.py` line 29 to `host/planning_functions.py`; `test_run_exits.py` line 20 ("The convergence commits and the `P3` flip") to `tests/test_planning_functions.py`; `test_planning_run.py` line 13 to `tests/test_planning_functions.py`'s planted fake wrapper.
  - **Delete** `host/planning_hooks.py` and `tests/test_planning_hooks.py`. `git grep -n planning_hooks -- devscene-flow-host/src devscene-flow-host/tests` then lists nothing.
- [ ] `test_planning_run.py` and `test_node_sessions.py`. They plant a fake wrapper and agent, as the suites already do:
  - a drive through a `FAIL` round dispatches the plan writer's `revision` with the round's findings files. This proves the closed round crosses `commit_round_fail`, the story index's first `Top risks:` entry;
  - `last_round` is the committed round;
  - a pending call left by a STOP halt is reported in `pending_nodes`;
  - `record_call` makes `launch_result(<function node>)` return the call's `Failed` result, and writes no line to the log or the narration.
- [ ] `test_planning_driver_walk.py`: one case driving a converging walk end to end through the command. It asserts the fake wrapper's argv sequence is today's, written by hand from the order `PlanningHooks` made them:
  - `plan-round --round 1`;
  - `ledger-flip --entry P1`;
  - `ui-test-plan` when the UI loop ran;
  - `task-plan`;
  - `ledger-flip --entry P3`;
  - with the `ledger-flip --entry P2` call where `P2` was routed.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_planning_run.py`, and the same for `tests/test_node_sessions.py` and `tests/test_planning_driver_walk.py`, each passes. So does every other test module this task edited for its import.
- `git grep -n 'PlanningHooks\|_DrivenHooks\|HookHost' -- devscene-flow-host/src` lists nothing.
- The driver's narration for a converging drive has the same lines as before this task: the `test_planning_driver_walk.py` case compares the lines, not only their count.
