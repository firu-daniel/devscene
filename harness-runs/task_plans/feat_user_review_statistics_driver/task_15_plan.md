### Task 15 — Drive a round's statistics through every interruption

**Goal:** Show that a stop, a pause, the kill switch, an API overload, a budget stop or a lost drive before the statistics commit never commits a half-written file, that the next launch writes the file again, and that after the commit no launch writes it again. These hold locally and for a GitHub job's fresh checkout alike.

**Depends on:**

- Task 14, `tests/review_statistics_drive_run.py`: a round planted with `docs_mark`, one drive whose gates pass at once, the statistics writer scripted through `fake_planning_agent.py`, and the commit wrapper's recorded calls.
- Task 10's re-entry rule: a saved `Call` at `commit` while `HEAD`'s ledger keeps `R5s` open is discarded, and the walk starts at `write`, narrating `D: the branch statistics written before the drive stopped were not committed; writing them again`. With `R5s` `[x]` in `HEAD`, a saved `Call` at `commit` finds the commit landed and dispatches nothing.
- Task 13, which hands the setup row `(<state>/branch_statistics/feat_x/statistics.md,)` as an interrupted path while `HEAD` has `RG` resolved and `R5s` open, so the setup row's `check_tree` does not park on that file.
- `commit` is flagged `atomicWithPredecessor` in Task 1's graph: neither PAUSE nor the time budget stops the drive between `write` and `commit`, while STOP and the kill switch do. A GitHub job's time check is `HARNESS_JOB_DEADLINE_EPOCH` (`host/time_budget.py` → `DEADLINE_ENV`). A set holding one dispatch needs `DISPATCH_SECONDS`.

**Where this task stops.** It adds one suite and changes no source; a fault it finds is reported, not worked around in the test. It imports `review_statistics_drive_run.py` and never edits it.

### Targets

- `devscene-flow-host/tests/test_user_review_statistics_interruptions.py` (new)

**Work:**

- [ ] **A stop after the writer returned.** STOP is raised once the writer has written its file, and the drive answers `stopped: stop` with no statistics commit. The next drive's setup row does not park on the modified `statistics.md`. The writer is dispatched a second time, the rewrite line is narrated, one statistics commit lands with `R5s` ticked, and the drive answers `next: R5o`. Run the same case with the kill switch in place of STOP.
- [ ] **A fresh checkout.** As above, but before the next drive the planted copy's `statistics.md` is returned to `HEAD`, as a GitHub job's next checkout holds it. The next drive writes again and commits once, with no `not_committed` line.
- [ ] **A pause, the budget and an overload.**
  - A PAUSE standing before `write`: `stopped: pause`, no writer session; the next drive writes and commits.
  - A PAUSE raised while the writer runs: the commit still lands, and the drive ends with `R5s` `[x]`.
  - A deadline that leaves less than `DISPATCH_SECONDS` before `write`: `stopped: budget`, no writer session and no commit. The next drive, with no deadline, writes and commits.
  - An undelivered writer on every attempt: `stopped: undelivered`, no commit. The next drive writes and commits.
- [ ] **A lost drive.**
  - A drive that dies right after the statistics commit, the narrator raising on the `D: branch statistics committed:` line, resumes to `next: R5o` with no second writer session and no second statistics commit.
  - A drive left with a saved `Call` at `commit` and `R5s` open in `HEAD`, planted as the walk the store holds, writes again on the next drive and commits once.
- [ ] **The header** states the rule and what it leaves out: a real job's checkout and artifact restore, a real launcher, and a real model session.

**Verification:**

- `tests/test_user_review_statistics_interruptions.py` passes, every expected answer, log line, commit subject and file list a literal.
- In every case the writer's session count is read from the fake agent's call log, and no commit ever holds a `statistics.md` the writer did not return `written` for.

**Deviations from plan:**

- **The "changes no source" rule was lifted by `harness-runs/clarifications/feat_user_review_statistics_driver/answer_1.md`**, which widened this task to fix the two source faults its suite found, so that all 9 cases pass:
  - `devscene-flow-host/src/devscene_flow_host/host/single_row.py` → `run_single_row` takes `reentry_command` (default `REENTRY_COMMANDS[TASK_ENGINE]`) and passes it to `act_on_halt`, and takes `worked_in_this_drive` (default `False`) and builds `FileRunSignals` with `first_exempt=not worked_in_this_drive`. Why: the user-review statistics row's STOP line named `/devscene:branch-start-plan-autonomous` rather than the `user_review` engine's `/devscene:branch-start-user-review-fix-autonomous`, and `write` always went out past a job deadline after the gates row had run in the same drive. The defaults keep every other `run_single_row` caller as it was.
  - `devscene-flow-host/src/devscene_flow_host/host/review_statistics_run.py` → `run_review_statistics_row` takes `worked_in_this_drive` and passes it on, with `reentry_command=REENTRY_COMMANDS[USER_REVIEW_ENGINE]`, as `host/review_gates_exits.py`, `host/ui_test_plan_exits.py` and `host/fix_plan_exits.py` name it.
  - `devscene-flow-host/src/devscene_flow_host/host/engine_run.py` → `_run_review_statistics_row` passes `worked_in_this_drive=request.row_ran`, as `_run_review_gates_row` and `_run_ui_test_plan_row` do; `EngineRequest`'s docstring names the rows `row_ran` is handed to.
  - The new keyword reaches two existing suites: `tests/test_review_statistics_run.py` → `_Row.drive` passes `worked_in_this_drive=False`, and `tests/test_engine_run.py` → `_fake_round_statistics` takes the keyword and records it, with `test_the_round_statistics_row_runs_after_the_round_gates_and_its_tick_hands_off_r5o` asserting `[False]`.
- **The resumed lost drive calls the wrapper once.** Per `host/statistics_step.py` → "with `entry` resolved in `HEAD` the wrapper is called, so a commit that already landed answers nothing-to-commit", the drive after the lost one makes the `--artifact statistics-update --flip R5s --push` call, and that call commits nothing. The case asserts that call and no second statistics commit.
- **A PAUSE standing before `write`** is raised by the planted push script on the first push after the wrapper's `--entry RG` call, not planted before the drive. A PAUSE standing at the drive's start halts the setup row at `check_review_file` (`- phase: setup`), and one raised at `RG`'s tick halts the gates row before `push` (`- phase: G`), measured by this suite's first runs. Each case still dispatches no writer.
- **The lost drive** dies by `commands/run_driver.py` → `_narrator` being replaced by `monkeypatch` with a narrator that raises after logging the `D: branch statistics committed:` line. `main` answers it `2` with `run-driver: internal error: RuntimeError: the drive died`, per that module's "any other exception" rule.
- **The planted `Call` at `commit`** is saved through `host/walking.py` → `open_walker`, `start("write")` then `next("written", "write")`, as `tests/test_review_statistics_run.py` → `_Row.save_call` saves one, with `RG` ticked as a planted commit and a half-written `statistics.md` left in the copy.
