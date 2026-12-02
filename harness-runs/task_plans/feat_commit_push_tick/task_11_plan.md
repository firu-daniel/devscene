### Task 11 — Bind the planning commit and push functions, their parks and the drive start

**Goal:** Make the reshaped planning graph run headless. Each commit function commits through the wrapper without `--push`, with its `flip`, and routes its result. `push_branch` pushes and routes its result. A `landed_wrong` and a `push_held` park at their own node with their own wording. Each drive opens with Task 10's publish-and-restore, and a restore that changed the tree discards the saved walk.

**Depends on:** Task 4, Task 9 and Task 10.
- **Task 4's graph** names these functions and arguments:
  - `commit_plan_round` (optional `args.flip`), `commit_ui_test_plan` (`args.flip` `P2`), `commit_task_plan` (`args.flip` `P3`), `flip_ledger` (`args.entry`), `push_branch`;
  - the outcomes `committed`, `landed_wrong`, `pushed`, `push_held` and `branch_gone`, plus `error` as `FAILURE_OUTCOME`;
  - `entries` holds `commit_task_plan`.
- **Task 9:**
  - `commit_artifact(…, flip=None, push=True) -> CommitResult`, `landed_wrong_reason(result, *, flip)` and `CommitRefLockError`;
  - `push_points.push_branch(script, worktree) -> PushResult`, `push_script_path` and `PushPointError`.
- **Task 10:** `drive_start.prepare_drive(*, push_script, restore_script, worktree, keep_walk, narrate, observations) -> DriveStart(discard_walk)` and `restore_script_path`.

**Where this layer stops.** Core-agreement check 14 and the package README are **Task 12's**. The suites that walk or drive the shipped graph end to end (`test_planning_run.py`, `test_planning_driver_walk.py`, `test_walking.py` and the rest) are **Task 13's**. `host/run_exits.py` is not edited: `_ask` already parks any function-node `Interrupt` through `function_failure_park`, `_escalate` writes the `branch_gone` stop's park, and its `plan-round-partial` and cap commits keep `push=True` by default.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/planning_functions.py`
- `devscene-flow-host/src/devscene_flow_host/host/call_failures.py`
- `devscene-flow-host/src/devscene_flow_host/host/planning_entry.py`
- `devscene-flow-host/src/devscene_flow_host/host/planning_run.py`
- `devscene-flow-host/tests/test_planning_functions.py`, `devscene-flow-host/tests/test_call_failures.py`, `devscene-flow-host/tests/test_planning_entry.py`

**Work:**

- [ ] `planning_functions.py`:
  - **Constants and the table.** `COMMITTED_OUTCOME`, `LANDED_WRONG_OUTCOME`, `PUSHED_OUTCOME`, `PUSH_HELD_OUTCOME` and `BRANCH_GONE_OUTCOME` replace `DONE_OUTCOME`, together with `PUSH_BRANCH` and `FLIP_ARG = "flip"`. `FUNCTIONS` maps the four commit functions to `committed` and `push_branch` to `pushed`, the outcomes step mode records.
  - **Constructor.** `PlanningFunctions` takes `push_script: Path` and `observations: Observations` beside `commit_wrapper`.
  - **The commit functions.** Each commits with `push=False`:
    - `commit_plan_round` makes `plan-round --round <n>` with `--flip` when `args.flip` is given;
    - `commit_ui_test_plan` makes `ui-test-plan --flip P2`, always;
    - `commit_task_plan` makes `task-plan --flip P3`;
    - `flip_ledger` keeps `flip_ledger_entry`, then makes `ledger-flip --entry <e>`.
  - **Argument checks.** An `args.flip` or `args.entry` outside `PLANNING_ENTRIES` is `Failed("agent", …)`.
  - **Commit results.** `CommitRefLockError` is `Failed("infra", …)`. Another `CommitPointError` or a `RecordError` is `Failed("agent", …)`. A non-`None` `landed_wrong_reason` is `Completed("landed_wrong", detail=<reason>)`. Otherwise the result is `Completed("committed")`.
  - **`push_branch` results.** `pushed` is `Completed("pushed")`. `failed` is `Completed("pushed")` plus one `observations.add` naming the line. `held` is `Completed("push_held", detail=<the held paths, one per line>)`. `gone` is `Completed("branch_gone", detail=<line>)`. `refused` is `Failed("agent", <line>)`.
  - **`commit_round`.** It gains `push: bool = True`, and the function passes `False`.
  - **Docstring.** The module docstring's rule is rewritten to match.
- [ ] `call_failures.py`: `function_failure_park(node, result)` picks its text by the result.
  - A `Completed` whose outcome is `push_held` gets `PUSH_HELD_TITLE` / `PUSH_HELD_BODY`. The body names the node, quotes the held workflow paths from `detail`, and states the case: nothing was pushed, push the commits by hand in a supervised session, then answer. Answering re-runs the push node, which then finds nothing to send.
  - A `landed_wrong` result gets `LANDED_WRONG_TITLE` / `LANDED_WRONG_BODY`. The body quotes the `commit_sha:` reason, states that a landed commit is never repaired, and says that answering re-runs the node, which finds the commit landed and continues.
  - Every other result keeps today's `FAILURE_TITLE` / `FAILURE_BODY`.
  - Each body ends in one `## Q1 — …` question.
  - `raised_by` stays the node id, so `function_origin` and `answered_function_interrupt` work unchanged for every park.
- [ ] `planning_entry.py`:
  - `CONVERGENCE_COMMITS_ENTRY` becomes `"commit_task_plan"` (`P1` `x` with `P2` resolved now enters at the task-plan commit, whose `--flip P3` closes planning), and the docstring's entry list follows.
  - Add `answered_function_park(walker, repo_root, state_dir, branch) -> bool`. It is true when the saved step is an `Interrupt` at a `FunctionNode` and `answered_function_interrupt` holds.
  - `decide_planning_entry` gains a keyword `discard_walk: bool`. When it is true, no saved step is continued and the entry falls through to `_start_entry`, with `round_resume` as today.
- [ ] `planning_run.py`: after `require_ledger`, the counter reset and `open_walker`:
  1. compute `keep_walk` with `answered_function_park`;
  2. `await prepare_drive(push_script=push_script_path(main_repo), restore_script=restore_script_path(main_repo), worktree=…, keep_walk=…, narrate=request.narrate, observations=request.observations)`;
  3. pass its `discard_walk` to `decide_planning_entry`.

  Construct `PlanningFunctions` with `push_script_path(main_repo)` and `request.observations`. Update the docstring's rule with the drive start's place in `pd_main`'s order, after the kill-switch, STOP and ledger checks.
- [ ] Tests, each expected value a literal written from the rules:
  - `test_planning_functions.py`, against a fake wrapper and a fake `push-branch.sh` recording their argv under `tmp_path`, covers:
    - each commit function's argv: `--flip`, and no `--push`;
    - exit 4 → `Failed("infra")`;
    - a `ledger_flipped: none` landing with `flip` → `landed_wrong` carrying `commit_sha:`;
    - each push kind's result;
    - the `failed` observation.
  - `test_call_failures.py`: the held and landed-wrong park texts, and that both stay answerable through `answered_function_interrupt`.
  - `test_planning_entry.py`: `discard_walk=True` over a saved `Dispatch` and over a saved `Call` starts from the ledger; `answered_function_park` holds for an answered push-node park; `P1` `x` with `P2` `x` enters `commit_task_plan`.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_planning_functions.py`, `… test tests/test_call_failures.py` and `… test tests/test_planning_entry.py` pass.
- `grep -n 'DONE_OUTCOME\|"done"' devscene-flow-host/src/devscene_flow_host/host/planning_functions.py` finds nothing.
- `PlanningFunctions` passes `push=False` on every commit it makes. Read the four commit functions' call sites and confirm the push is left to the `push_branch` node that follows each commit in Task 4's graph.
- The `Failed("infra")` a ref lock returns is retried by GraphScene's attempt rules alone, a bounded count, and parks once they are spent. No retry loop is written in this module (`harness-runs/lessons.md` → *"An unattended driver retries … a bounded number of times before parking"*).
- Every fake wrapper the three suites plant prints a full return block, `commit_sha:`, `files_committed:` and `ledger_flipped:` included. Now that the host reads those fields, a fake that printed only an exit would turn every commit into `landed_wrong` (`harness-runs/lessons.md` → *"When a check moves to reading a field one producer writes …"*).

**Deviations from plan:**
- `commit_round` gains `flip: str | None = None` beside `push: bool = True` and now returns the `CommitResult`, so `commit_plan_round` can pass `args.flip` and route `landed_wrong`; `host/run_exits.py`'s cap call is unchanged and ignores the return.
- `commit_ui_test_plan` / `commit_task_plan` take `args.flip` when the node gives one, else `P2` / `P3`; the shipped graph gives exactly those, so the argv is the plan's.
- `commit_ui_test_plan` no longer gates on `P2` `x` and the UI-test index on disk (plan: "always"); `UI_TEST_INDEX_PATH` stays because `host/planning_entry.py` imports it.
- `decide_planning_entry`'s `discard_walk` keyword defaults to `False`, so the suites Task 13 owns still call it unchanged.
- `call_failures.py` imports `PUSH_HELD_OUTCOME` / `LANDED_WRONG_OUTCOME` from `host/planning_functions.py` rather than restating them.
- `tests/test_call_failures.py` and `tests/test_planning_entry.py` cases that used Task 4's removed `flip_p1` / `flip_p3` nodes and the `done` outcome were re-pointed at `flip_p2_no_ui` / `push_task_plan` and `committed` → `pushed`; they failed before this unit's edit.
