### Task 3 — Commit the run reports record after every row `run_engine` runs

**Goal:** Make `run_engine` commit the run reports record at the end of every row it runs that changed the record, setup rows and table rows alike. The commit happens before the next row starts and before the drive returns. A branch review row's report is then on the branch before the skeptic review row starts, and the same holds for the task plan writing row and the skeptic review row. In the same commit, update every existing test expectation this change falsifies, so no existing suite fails at this task's commit.

**Depends on:** Task 2, which adds to `devscene-flow-host/src/devscene_flow_host/host/run_reports.py`:
- `held_run_reports(repo_root: Path, state_dir: str, branch: str) -> bytes | None`: the record's bytes, `None` when absent or unreadable, and it never raises.
- `async def commit_row_reports(wrapper: Path, worktree: Path, state_dir: str, branch: str, before: bytes | None) -> str | None`: `None` with no git command and no wrapper call when the record's bytes equal `before`. Otherwise it returns `commit_run_reports`'s result unchanged: `None`, or one `run-reports: not committed — …` line. It never raises for a refused commit.

This task calls those two functions and decides only *when* they run. It owns no comparison rule.

**Story-wide facts this task acts on.**
- The trigger is "the row changed the record", which is Task 2's rule. The drive-end commit in `commands/run_driver.py` stays as it is, after `Observations.finish`, comparing against `HEAD`.
- **A refused row commit never stops the drive and never parks.** Its line is narrated and the drive goes on as the row's outcome says. This follows the task prompt's *Done when*.
- Only the driver's record changes. The engine session's per-report commit is not touched.
- Every task's commit leaves passing every existing test its change affects. The two existing suites that pin the old drive-end commit order, `tests/test_run_driver_walk.py` and `tests/test_run_reports_drive.py`, are updated here, in this task. Every existing `tests/test_engine_run.py` case leaves `run_reports` `None`, so this change runs nothing new for any of them. The other `observed_run.py` suites (`test_observations_drive.py`, `test_observations_kill.py`, `test_clarification_digest_drive.py`) plant no `commits-run-reports` marker, so their fake wrapper refuses `--artifact run-reports`: a reporting row there now adds one refused wrapper call, which makes no commit, and one narrated `[run-drive] run-reports: not committed — …` line. A refused call adds no commit, and none of them asserts the whole drive log, so none needs an edit.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/engine_run.py`: `_drive` and its module docstring.
- `devscene-flow-host/src/devscene_flow_host/commands/run_driver.py`: module docstring only.
- `devscene-flow-host/tests/test_run_driver_walk.py`: the expected wrapper and script lists that now carry a row commit.
- `devscene-flow-host/tests/test_run_reports_drive.py`: the header sentence on when the record is committed, and the shared commit-order helper.

**Work:**

- [ ] `engine_run.py` → `_drive`: when `request.run_reports` is not `None`, bracket each `run_setup` call in the setup loop, and each `await runner(request, phase, state_dir)` in the table loop:
  - Before the call: `before = held_run_reports(target.repo_root, target.state_dir, target.branch)`.
  - After it returns, whatever its kind, and before any `return`, hand-off or table restart that follows: `line = await commit_row_reports(commit_wrapper_path(request.main_repo), target.repo_root, target.state_dir, target.branch, before)`. Narrate a non-`None` line through `request.narrator(DRIVE_NARRATION)`, then carry on exactly as the outcome says.

  Nothing is bracketed for a resolved row, for the kill switch or STOP exit, or for the graph-change gate. A row that raises propagates as today, with no row commit: the command's drive-end commit covers it. With `run_reports` `None`, nothing new runs. Put the bracket in one private helper that both loops call, rather than two copies. Import both functions into `engine_run`'s namespace (`from devscene_flow_host.host.run_reports import …`) and call them by that name, so a monkeypatch of `engine_run.commit_row_reports` reaches the call. The call order this produces is part of the contract Task 4 tests: the setup row's call first, then one call per table row that ran, in table order.
- [ ] `engine_run.py` module docstring: add the bracket to the steps it changes, 4 and 6, or state it once as a closing paragraph after step 9. Name `held_run_reports` and `commit_row_reports`, `DRIVE_NARRATION`, "whatever the row's outcome" and "a resolved row commits nothing". In *"Deliberately not covered"*, replace *"building the run reports target and committing its record then: the command over this module. `run_reports` is only handed to each row's `NodeSessions`."* with wording that keeps building the target and the **drive-end** commit with the command, and drops the claim that `run_reports` is only handed on.
- [ ] `run_driver.py` module docstring: in the sentence about the end of the drive, where `commit_run_reports` runs *"so a resumed job finds the record committed"*, add that each row's own commit of the record is `run_engine`'s, so this drive-end commit commits whatever those left uncommitted, a refused row commit's record included. No code change in this module.
- [ ] `tests/test_run_driver_walk.py`: the planning drive's plan writer creates the record during the planning row. Its fake wrapper commits nothing, so `HEAD` never holds the record. The row commit therefore runs right after the planning row's last commit, and the drive-end commit runs again after `observations --push`. Update the three expectations that end in `run-reports --push`:
  - In `test_a_converging_first_drive_records_the_graph_hash_and_narrates_the_same_hand_off`, `drive.wrapper` becomes `[…, "task-plan --flip P3", "run-reports --push", "observations --push", "run-reports --push"]`.
  - In `test_a_converging_drive_with_qa_makes_two_convergence_commits_each_followed_by_a_push` and `test_a_no_ui_drive_commits_the_p2_flip_alone_between_the_round_and_the_task_plan`, `drive.scripts` becomes `[…, "commit-on-branch.sh --artifact task-plan --flip P3", _push(drive), "commit-on-branch.sh --artifact run-reports --push", "commit-on-branch.sh --artifact observations --push", "commit-on-branch.sh --artifact run-reports --push"]`.
  - Reword the comment above the first list to match.

  Leave every other expectation as it is.
- [ ] `tests/test_run_reports_drive.py`: its wrapper commits for real, so each reporting row's record commit lands at that row's end, before the drive-end observations commit, and the drive-end record commit then finds the record equal to `HEAD` and makes none.
  - Rewrite the header's *"commits the record after the observations at the drive's end"* to that rule.
  - Replace `_assert_committed_after_the_observations` with a helper, named for the new order, asserting: `run.subjects()[:2] == [OBSERVATIONS_SUBJECT, RUN_REPORTS_SUBJECT]`; `run.files_of("HEAD") == [OBSERVATIONS]`; `run.files_of("HEAD~1") == [RUN_REPORTS]`; the worktree's record equals the committed one; and `run.subjects().count(RUN_REPORTS_SUBJECT) == 1`.
  - Use it in the three existing test functions, the parametrized reviewer case included. Their record expectations stay as they are. Add no new case to this file.

This task does **not** touch `tests/test_engine_run.py`, which is **Task 4's**, or `tests/observed_run.py` and the new end-to-end suite `tests/test_run_reports_row_commit.py`, which are **Task 5's**.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_run_driver_walk.py` and `bash scripts/python-service.sh --package devscene-flow-host test tests/test_run_reports_drive.py` pass.
- The configured type check, `bash scripts/typecheck.sh`, run whole-tree, reports no failure in a file this task changed.
- Read `_drive` back: every `await runner(…)` and every `await run_setup(…)` passes through the one helper, and no `return` between a row's call and its commit skips the commit.
