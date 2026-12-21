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
