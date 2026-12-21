### Task 15 — Drive a round's closing observations through every interruption

**Goal:** Show that a stop, a pause, the kill switch, an API overload, a job's time budget or a lost session before the observations commit never commits a half-written round block, that the next launch writes the block again with no duplicate, and that after the commit no launch writes it again — in the same run copy and in a job's fresh checkout alike.

**Depends on:**

- Task 14: `tests/review_observations_drive_run.py` → `ReviewObservationsRun`, `plant_condition`, `observations_drive`, the committed versions of the observations file a drive leaves, and `R5s` open on request.
- Task 11: a saved `Call` at `commit` while `HEAD` keeps `R5o` open is discarded and the walk starts at `write`, narrating `D: the closing observations written before the drive stopped were not committed; writing them again`; with `R5o` `[x]` in `HEAD` the walk continues at `commit` and writes nothing.
- Task 8: `Observations.finish` leaves an uncommitted round block out of the drive-end commit, the record never carries it, and `start` drops a round block `HEAD` does not hold, logging `observations: '<rel>': the uncommitted block '<label>' was dropped`.
- Task 1's graph: `commit` is atomic with `write`, so PAUSE and the time check never stop the drive between them, and STOP and the kill switch do. A job's deadline is `HARNESS_JOB_DEADLINE_EPOCH` (`host/time_budget.py` → `DEADLINE_ENV`); a set holding one call needs `CALL_SECONDS`; the row's first set goes out whatever the time left only when no row ran before it in the drive.

**Where this task stops.** It adds one suite and changes no source; a fault it finds is reported, not worked around in the test.

### Targets

- `devscene-flow-host/tests/test_user_review_observations_interruptions.py` (new)

**Work:**

- [ ] **A stop between `write` and `commit`.** STOP is planted while `write` runs, by wrapping `host/observations_step.py`'s `round_closing_entries` through `monkeypatch`. The drive answers `stopped: stop`, and no committed version of the file holds the round label. The next drive narrates the rewrite line, writes the block once, makes one observations commit with `R5o` ticked and hands off at `R5c`. The same with the kill switch in place of STOP, and the same again with the file returned to `HEAD`'s text before the next drive, as a job's fresh checkout holds it.
- [ ] **A killed drive's leftovers.** The run copy is left with a saved `Call` at `commit`, `R5o` open in `HEAD` and a half-written round block in the working file, as a drive killed after part of `write` leaves them. The next drive logs the drop line, narrates the rewrite line and commits the block once, each heading once.
- [ ] **Stops before the step.** With `R5s` open, so the statistics row runs first in the drive: a PAUSE raised by the push script on the statistics commit's push answers `stopped: pause` with no observations write; a deadline that leaves less than `CALL_SECONDS` once the statistics commit lands answers `stopped: budget`; a statistics writer undelivered on every attempt answers `stopped: undelivered`. In each, no committed version holds the round label, and the next drive, with no deadline, writes and commits the block once and hands off at `R5c`.
- [ ] **A lost drive after the commit.** The narrator raises on the `D: improvement observations committed:` line, as `tests/test_user_review_statistics_interruptions.py` makes a drive die. The next drive finds `R5o` `[x]` in `HEAD`, narrates no rewrite line, writes nothing, and makes no second commit holding the block; the committed file holds each round-2 heading once.
- [ ] **The header** states the rule and what it leaves out: a real job's checkout and artifact restore, a real launcher and a real model session.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_user_review_observations_interruptions.py` passes, every expected answer, log line, commit subject and file text a literal.
- In every case, every committed version of the observations file either lacks the round label or holds the whole block, each heading once.

**Deviations from plan:**

- Plan specified the PAUSE raised "by the push script on the statistics commit's push". In `fix_plan_drive_run.py` the fake commit wrapper pushes a `--push` commit itself with `git push` and never calls `push-branch.sh`, so a plant there would never fire on the statistics commit (the first run answered `(0, 'consumed:\nnext: R5c\n', '')`). Implemented as: the logging commit wrapper `main/bin/commit-on-branch.sh` creates the copy's PAUSE, once, when its arguments after `--repo <copy>` are `--artifact statistics-update --flip R5s --push`, the call that commits and pushes the statistics. The answer the plan states for this case, `stopped: pause`, is unchanged.
