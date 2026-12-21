### Task 12 — Prove that an interrupted Run gates drive of a round loses nothing

**Goal:** Show, through whole drives, that a stop, a pause, the kill switch, an API overload, a park, a lost session, a killed commit and a job's time limit each leave a round's Run gates resumable, with no committed plan lost, no half-written plan committed and no tick without a pass.

**Depends on:**

- Task 11: `tests/review_gates_drive_run.py`, which plants a round with `RG` open, stubs the agents and the launcher, and runs one drive.
- Task 2: `reopen_uncommitted_tick` covering `RG`.
- Task 8 and Task 10: the round's test fix plan paths left out of the working-tree check while `RG` is open in `HEAD`.

**Where this task stops.** It adds tests only. A behaviour a case finds missing is a fault of the task that owns it, reported in this task's deviations, not built here.

### Targets

- `devscene-flow-host/tests/test_user_review_run_gates_interruptions.py` (new)

**Work:**

- [ ] Signals during the wait on a gate round: STOP, the kill switch and PAUSE each end the round's process group as a task run's wait does (`host/gate_round.py`), record nothing on `RG`, and name the user-review command; the next launch finds the round's finished verdict through the launcher and acts on it without a second gate run.
- [ ] An API overload: three undelivered writer dispatches self-pause the drive with the pending writer named; the next launch runs no gate again whose verdict still holds and writes the plan.
- [ ] A lost or killed step: a writer killed in answer mode leaves the tracked index modified, and the next launch neither parks on it nor commits it before the writer and the gate have run again; a flip killed after the ledger write leaves `RG` ticked on disk alone, and the next launch reopens it, commits no ledger with it, and ticks it in its own commit; a walk the store cannot read restarts at `resolve` and writes no plan already committed.
- [ ] A job's time limit: with `HARNESS_JOB_DEADLINE_EPOCH` leaving less than a dispatch, a drive in which an earlier row ran halts before the writer with a budget pause naming it, and the next drive goes on at the writer; the gate round itself is never refused for time.
- [ ] Parks: an unanswered park of the round runs nothing on the next launch, and a park answered from another round or from the task run does not release it.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_user_review_run_gates_interruptions.py` passes.
- Every case asserts the branch's commits after the drive: no commit carries a test fix plan the architecture gate had not passed in that same walk, and no `RG` tick lands without a `pass` verdict in the round's lane.
