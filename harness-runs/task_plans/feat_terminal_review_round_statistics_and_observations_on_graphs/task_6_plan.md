### Task 6 — Carry the shared planted round on to its observations

**Goal:** `round_planning_run.py` can take a user-review round through its statistics and its observations on both routes, so that the suites after it can compare and interrupt the two steps.

**Depends on:** Task 5: a typed round goes from the documentation phase, or with that phase off from the gates, to the statistics writer in one call, and the call that takes its return ends in `action: done` with the first open entry after `R5o`. Task 1: the session's notes of round `<n>` are in `state/scratch/session_observations/feat_x/user_review_<n>.md`.

**What is there.**

- `RoundPlanningRun` plants a round. `plant_gated` commits one with every entry up to `RG` resolved. `drive_headless(until="R5d")` ends a headless drive by a `STOP` the commit wrapper writes. `stops_after(<entry>)` does the same for a typed one.
- `task_planning_run.py` has the closing steps of a task run: `writes_statistics`, `writes_no_statistics`, `STATISTICS_WRITER`, and the wrapper's `statistics` and `observations` forms with their ticks. A round's statistics use the form `statistics-update`.
- `take_over_observations` and `close_observations` play the session's old step at `R5o`. Task 8 removes them with their last users.
- `terminal_docs_run.py`'s stand-in session acts on every action and plays the interactive tests through `tests`.

**Where this task stops.** It gives the support code. Tasks 7, 8 and 10 to 13 change or write the suites.

### Targets

- `devscene-flow-host/tests/round_planning_run.py`
- `devscene-flow-host/tests/task_planning_run.py`, only where a helper both runs need moves or takes an argument
- `devscene-flow-host/tests/test_round_planning_run.py`
- `devscene-flow-host/tests/test_task_planning_run.py`, only where a helper it covers changed

**Work:**

- [ ] `plant_documented` commits a round with every entry up to `R5d` resolved, so that the first agent out is the statistics writer. `HEAD` holds a statistics file of the task run, as a real branch does; an option leaves it out.
- [ ] The commit wrapper takes `statistics-update` and `observations` with the ticks of `R5s` and `R5o`, over the real `unit-commit-lib.sh`. The kills, refusals, held pushes and lost branches that name a commit also take these two and the lone ticks of the two entries.
- [ ] The statistics writer's answers for a round, shared with `task_planning_run.py` and not copied. `drive_headless(until="R5o")` ends a headless drive once `R5o` is committed.
- [ ] `notes_tests` appends a note to the round's notes file, for use as the stand-in's `tests` beside the tick of `R4`. Git ignores the file, as in a real checkout.
- [ ] `outcome_of` keeps the improvement observations apart for a round, as it does for a task run.

**Verification:**

- `test_round_planning_run.py`: each new wrapper form against the real library, a refused and a held one, a kill before and after each of the two commits, and what `plant_documented` leaves at `HEAD`.
- The module docstring says where a drive stops with each option and what `plant_documented` commits.
- A changed helper of `task_planning_run.py` answers a task run's suites as before.

**Deviations from plan:**

- `outcome_of` needed no change: it already keeps every commit that holds the observations file apart, the one that ticks `R5o` included. A case of `test_round_planning_run.py` now asserts it for a round.
- **Assumption:** every planted round has a `main` at its first commit, with the documentation phase off too, because the round's closing observations read the commits since `main`. Reversible: one line of `RoundPlanningRun`.
