### Task 13 — Realign the flow-host suites that walk or drive the shipped planning graph

**Goal:** Bring the flow-host suites that load `cli/templates/scripts/flows/task_plan_writing.graph.json`, or drive a planning run end to end, back in line with the reshaped graph and the new drive start, and add the end-to-end evidence the story owes:
- a converging drive makes exactly two convergence commits, `ui-test-plan --flip P2` then `task-plan --flip P3`, with a push after each;
- a held workflow push parks at its push node and resumes there once answered;
- a dirty run copy is restored and the walk rebuilt from the ledger.

**Depends on:** Task 11, which binds the five functions and wires `prepare_drive` into `run_planning`. Since then, a drive calls `<main_repo>/<scriptsDir>/push-branch.sh --hold-workflows <worktree>` before entering the walk and after every commit node, and `<main_repo>/<scriptsDir>/restore-run-copy.sh <worktree>` at the drive start unless an answered function-node park keeps the walk. The fake main checkout these suites build must carry both scripts.
- A fake `push-branch.sh` prints `push-branch.sh: pushed <branch> to origin`, or one of the hold / refusal / `no longer has` lines.
- A fake `restore-run-copy.sh` prints exactly one of `restored: none`, `restored: <t> tracked, <u> untracked` or `restored: not a run copy`.

The node ids are Task 4's. **This task owns every suite under `devscene-flow-host/tests/` that the graph change or the drive start breaks, except** the files Tasks 9–12 own: `test_commit_points.py`, `test_push_points.py`, `test_drive_start.py`, `test_planning_functions.py`, `test_call_failures.py`, `test_planning_entry.py`, `core_agreement.py` and `test_core_agreement.py`.

### Targets

- `devscene-flow-host/tests/test_planning_run.py`, `devscene-flow-host/tests/test_planning_driver_walk.py`
- `devscene-flow-host/tests/test_walking.py`, `devscene-flow-host/tests/test_flow_walker.py`, `devscene-flow-host/tests/test_re_entry.py`, `devscene-flow-host/tests/test_calls.py`, `devscene-flow-host/tests/test_render.py`
- `devscene-flow-host/tests/test_agent_prompts.py`, `devscene-flow-host/tests/test_node_sessions.py`, `devscene-flow-host/tests/test_run_exits.py`
- `devscene-flow-host/tests/test_planning_driver_control.py`, `devscene-flow-host/tests/test_planning_driver_command.py`: both run `devscene_flow_host.commands.planning_driver.main` end to end over `cli/templates/scripts/flows`. Each builds its own fake main checkout (`_plant_repo`, plus `_plant_wrapper` in the control suite) rather than using a shared helper.
- `devscene-flow-host/tests/fake_planning_agent.py`, `devscene-flow-host/tests/round_fixtures.py`, or a new support module beside them, only where the fake main checkout's scripts are planted. A new support module is `<snake_case>.py` with a docstring stating its rule (`.claude/context/devscene-flow-host.md` → `## What accompanies a new unit here`).

**Work:**

- [ ] The suites that only name the shipped graph's nodes or outcomes (`test_walking.py`, `test_flow_walker.py`, `test_re_entry.py`, `test_calls.py`, `test_render.py`, `test_agent_prompts.py`, `test_node_sessions.py`, `test_run_exits.py`):
  - Move each expectation to Task 4's ids and outcomes: `commit_round_pass` → `push_round_pass` → `ui_writer`; `commit_round_fail` → `push_round_fail` → `plan_writer` (revision); `commit_ui_test_plan` → `push_ui_test_plan` → `commit_task_plan` → `push_task_plan` → `convergence`; `committed` / `pushed` in place of `done`.
  - Each expectation stays a literal written from reading the graph, never taken from the walker's output.
  - Leave every case planting its own graph untouched.
- [ ] The fake main checkout these suites drive planning in plants executable fake `push-branch.sh` and `restore-run-copy.sh` under its `<scriptsDir>`, each appending its argv to a record file under `tmp_path`. This goes in whichever existing helper builds that checkout, or in a new support module. The default fakes print `pushed` and `restored: none`, so every existing drive case keeps its expectations apart from the added calls. The fake **commit wrapper** these suites already plant must print Task 1's full return block on exit 0: `commit_sha:`, `subject:`, `files_committed:` (at least 1), `plan_flipped:`, `ledger_flipped:` (the ticked `- [x] <id>.` line when the argv carries `--flip <id>`, else `none`) and `pushed: no`. Task 11's `landed_wrong_reason` reads those fields, and a stand-in that omits them turns every commit into a `landed_wrong` park (`harness-runs/lessons.md` → *"When a check moves to reading a field one producer writes, the same change makes every path that stands in for that producer … write the field too"*).
  - This holds for **every** fake main checkout a planning drive runs in, the two driver suites' own included.
  - `test_planning_driver_command.py` → `_plant_repo` today plants a commit wrapper that is only `exit 0`. Make it print the full return block above. Beside it under `bin/`, plant executable `push-branch.sh` and `restore-run-copy.sh` that print `push-branch.sh: pushed <branch> to origin` and `restored: none`.
  - With those in place, `test_a_fully_resolved_ledger_hands_off_consuming_nothing` and `test_the_module_runs_as_a_program_writing_to_the_real_stdout` keep their `(0, "consumed:\n", "")` expectations unchanged.
  - `test_planning_driver_control.py` → `_plant_wrapper` gets the same change. Keep its argv logging to `wrapper-calls.log` / `wrapper-after-park.log` and print the full return block before `exit 0`. Plant the two fakes beside it, so the `separate_main` fixture gets them through its own `_plant_wrapper` call. `_plant_repo`'s `git add` list gains the two new `bin/` paths.
  - Move that suite's commit-call expectations to Task 11's argv:
    - `_ROUND_0` and the `--artifact plan-round --round 3 --push` assertion become `--artifact plan-round --round <n> --flip P1`, with no `--push`.
    - `_PARTIAL_0` and `_OBSERVATIONS_CALL`, and the `plan-round-partial --round 1 --push` literal, keep `--push`, because Task 11 leaves `host/run_exits.py`'s partial and cap commits at `push=True`.
    - Any assertion that the call log holds nothing but commit calls stays true, because the push and restore fakes log to their own record file.
- [ ] `test_planning_driver_walk.py` (or `test_planning_run.py`, wherever a converging drive is already driven): a drive from `plan_writer` to `convergence` with QA on records exactly these commit calls, in order:
  - `--artifact plan-round --round <n> --flip P1`;
  - `--artifact ui-test-plan --flip P2`;
  - `--artifact task-plan --flip P3`;
  - none carries `--push`, and no `--artifact ledger-flip` appears;
  - one `push-branch.sh --hold-workflows` call follows each commit, and one precedes the walk.

  The same drive on the `no_ui` path records `--artifact ledger-flip --entry P2` between the round commit and `task-plan --flip P3`. This is the story index's first `Top risks:` entry.
- [ ] `test_planning_run.py`:
  - A fake push printing the hold lines after `commit_ui_test_plan` ends the drive with a park whose question names the held path.
  - After an answer is planted for that park, the next drive resumes at `push_ui_test_plan`, and that drive's record shows no restore call.
  - A drive whose fake restore prints `restored: 1 tracked, 0 untracked` over a saved walk at a `Dispatch` enters from the ledger's start entry, not from the saved dispatch.
  - A `no longer has` line at publish ends the drive as a fault naming the branch.
- [ ] For each file changed, read its module docstring and update any sentence naming a removed node (`flip_p1`, `flip_p2`, `flip_p3`) or the `done` outcome, so each header still states the rule its cases enforce.

**Verification:**

- Each test file this task edits or creates passes through `bash scripts/python-service.sh --package devscene-flow-host test tests/<file>.py`, one plain command per file.
- This includes `tests/test_planning_driver_control.py` and `tests/test_planning_driver_command.py`, each run with its own plain command. In the command suite, `test_a_fully_resolved_ledger_hands_off_consuming_nothing` answers `(0, "consumed:\n", "")`. No control-suite drive parks as `landed_wrong` at its first commit node.
- `grep -rnE "flip_p1|flip_p2'|flip_p2\"|flip_p3|DONE_OUTCOME" devscene-flow-host/tests` finds nothing.

**Deviations from plan:**

- `test_calls.py` plants its own graph, but that graph's function outcome must be the one `FUNCTIONS` records in step mode, which Task 11 moved from `done` to `committed`. Its `done` outcome and the quoted refusal were renamed to `committed`. Nothing else in the planted graph changed.
- `test_node_sessions.py` named `flip_p1` as a `flip_ledger` call node in a `CallRun`. It now names `flip_p2_no_ui`, the one `flip_ledger` node the graph still has.
- `test_planning_driver_control.py`: `_ROUND_0` is the pause case's round-0 commit. That round is a `FAIL`, so its commit carries no flip, and the constant is `--artifact plan-round --round 0`, not `… --flip P1`. The questions case's round-3 literal (a `PASS` round) is `--artifact plan-round --round 3 --flip P1`, as planned. Its no-round-0 check now matches any `plan-round --round 0` call.
- `test_planning_driver_control.py`: the pause case's partial commit is now `--artifact plan-round-partial --round 0 --push`, not `--round 1`. The PAUSE is now seen at `push_round_fail`, a pending `Call` that carries no round. So by `host/run_exits.py`'s rule ("for the pending round, else the last committed one") the partial commit takes the last committed round, `0`. It still carries `--push`.
- `test_planning_driver_walk.py`: the converging hand-off's narration gains `[plan-drive] publish: pushed` as its first line. That line is the drive start's publish narration (`host/drive_start.py`, Task 10).
- New support module `devscene-flow-host/tests/drive_scripts.py`. Its fake commit wrapper ticks the `--flip <id>` entry in the worktree's ledger, as the real wrapper does. It does this so `ledger_flipped:` carries the ticked line and the walk suite's `- [x] P1.` / `- [x] P3.` ledger checks still hold now that no `flip_ledger` node runs for `P1` and `P3`.
- The converging-with-QA and `no_ui` drives are asserted in both `test_planning_run.py` (through `run_planning`) and `test_planning_driver_walk.py` (through `main`, where the record also shows the `observations --push` flush).
- The baseline runs before editing also put `tests/test_flow_walker.py`, `tests/test_render.py` and `tests/test_run_exits.py` through `<test_file_cmd>`. All three passed and none was then edited. Those runs exceeded `unit_loop_core.md` → `## The test-run rule` point 1, which allows only files the unit edits. The pass results are not claimed as this unit's evidence. Those three suites stay unedited because a reading found nothing in them naming a removed node or the `done` outcome.
