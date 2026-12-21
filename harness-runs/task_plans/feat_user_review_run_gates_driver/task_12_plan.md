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

**Deviations from plan:**

- **Signals — "name the user-review command":** only STOP's halt line names a re-entry command (`host/run_exits.py` → `STOP_LINE` with `REENTRY_COMMANDS[USER_REVIEW_ENGINE]`, `/devscene:branch-start-user-review-fix-autonomous`). The kill switch writes `KILL_SWITCH_LINE` and PAUSE writes `PAUSED_LINE` plus a pause record, and neither names a command. The case asserts the line each one actually writes. If every halt line should name the command, that is a fault in the task that owns `host/review_gates_exits.py` / `host/run_exits.py`; nothing for it was built here.
- **"Without a second gate run" / "runs no gate again":** the next launch calls the launcher again. A halt saved at `resolve`, or a saved `Dispatch` at `write` (which `run_review_gates_row` restarts at `resolve`), re-derives the round from the tree (G.0), and `gates` launches. The real launcher reuses a finished verdict (`ONE RUN PER LABEL`), so the fake's second answer is `pending_dead()`, which starts no run and leaves the first round's verdict in the lane. The cases therefore assert one launcher call that starts nothing, not zero calls. Only the killed flip, which continues its saved `Call`, and the unreadable walk, which ends on the `fix` arm, assert no launch at all.
- **"the writer and the gate have run again" (answer mode):** read as the architecture gate. The resumed answer-mode writer returns a fixable plan, so `arch` runs before `commit_plan`. A `fixable: 0` answer-mode plan goes `write` → `commit_plan` with no gate, by the graph.
- **The time limit's "earlier row":** the fixes row closing `R3`. The case reopens `R3` in the committed ledger, with the fix plan's entries already `[x]`. The deadline is `now + 600`: enough for `resolve`'s `CALL_SECONDS` and the fixes' tick, not enough for a writer's `DISPATCH_SECONDS`. The gate round still launches, which shows `RUN_GATES_EXEMPT` holds.
- **Branch check — gated plans:** a committed index that has a readiness entry must have an `architecture-reviewer` session after its last `test-fix-plan-writer` session in the same drive. An index with no entry (`fixable: 0`) is exempt, because the graph never gates one.
- **Evidence downgrade — `_end_round`'s outcome line:** the drive runs the real `ps` and the fake launcher starts no supervisor, so the case asserts only the `G: <trigger> during review_1_round_1: ` prefix. Which ending follows it (`no round in flight to end`, or `the round was not ended: …` if `ps` is refused) is not asserted.
