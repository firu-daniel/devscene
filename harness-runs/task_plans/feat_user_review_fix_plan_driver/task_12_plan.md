### Task 12 — Prove that an interrupted fix planning continues from its commits

**Goal:** Show through whole drives that a stop, a pause, an overload, a lost session or a job that runs out of time loses no committed work, never writes a finished plan again, and never resets the five-round limit.

**Depends on:** Task 11's `tests/fix_plan_drive_run.py`, which plants the run copy and the main checkout, runs a drive and returns its answer, the agents started with their prompts, and the commits with their files. The behaviour under test is Tasks 4 to 10's.

### Targets

- `devscene-flow-host/tests/test_user_review_fix_plan_interruptions.py` (new)
- `devscene-flow-host/tests/fix_plan_drive_run.py`, for what these cases need to interrupt a drive

**Work:**

- [ ] Stops and pauses, each followed by a second drive: a STOP and a PAUSE placed while the writer is out; a PAUSE placed while the reviewers are out; three undelivered writer runs; one reviewer that returns beside one that is never delivered. The second drive starts only the agents still owed. After a STOP during the writer, it starts the reviewers and not the writer.
- [ ] Lost sessions, with the driver killed and its walk kept, and again with `.flow_walker_state/` deleted: during the first write, during a revision, between the writer's return and its commit, and during a review. The second launch does not park on the working-tree check, drops a half-written plan, and keeps a committed one. One more case: killed after the passing round's commit, which ticks `R1`, and before the fix plan's, with the walk deleted. The second launch starts no agent, ticks `R2` with the fix plan's commit and answers `next: R3`.
- [ ] The limit: four failed rounds, the walk deleted, then one more failure parks. With the walk deleted after the fifth failure and no question on disk, the same question is written again and no agent starts. With an answer applied and the walk deleted, the count starts at that answer.
- [ ] An answer is used once: a drive killed after the answered plan was committed does not send the answer again on the next launch, and reports the pair as consumed.
- [ ] A GitHub job: a `HARNESS_JOB_DEADLINE_EPOCH` that the reviewers do not fit stops with `stopped: budget` after the plan is committed. A fresh clone of the pushed branch, holding no walk and no uncommitted file, then goes on at the reviewers.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_user_review_fix_plan_interruptions.py` passes.
- No case asserts a duration. A drive is interrupted on a file or an event, with a bounded wait.
- Each second drive is asserted on the agents it started and on `git log`, and every commit made before the interruption is still an ancestor of `HEAD`.
