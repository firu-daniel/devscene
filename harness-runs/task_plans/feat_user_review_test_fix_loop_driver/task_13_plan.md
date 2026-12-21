### Task 13 — Prove that an interrupted test fix of a round loses nothing

**Goal:** Show, through whole drives, what each interruption in the middle of a round's test fixes leaves resumable: a stop, a pause, the kill switch, an API overload, a park, a lost session, a killed commit and a job's time limit. No committed fix is lost, no half-made one is committed, no committed fix is made twice, the next launch does not park on what the fix left, and the layer's review count holds.

**Depends on:**

- Task 12: `tests/review_gates_drive_run.py`, which plants a round with a committed test fix plan, scripts the implementer and the reviewer, and runs one drive.
- Task 10: an unfinished test fix makes the working-tree check `WHOLE_TREE` and reaches the row as `fix_unfinished`.
- Task 6: `start_round_fixes` restores after an interrupted fix and keeps its untracked review files.

**Where this layer stops.** Tests only. A behaviour a case finds missing is a fault of the task that owns it, reported in this task's deviations, not built here.

### Targets

- `devscene-flow-host/tests/test_user_review_run_gates_interruptions.py`

**Work:**

- [ ] Update the suite's existing cases that end on G.0's `fix` arm with a hand-off at `RG` (the unreadable-walk case among them): each now goes on into the fixes, and asserts what it asserted before up to that point.
- [ ] Signals inside a fix:
  - STOP and the kill switch during a reviewer dispatch leave no commit of that fix. The next launch restores the edited source, parks on nothing, and makes the fix again whole. It keeps the failed review files already saved, so the layer's count goes on from them.
  - PAUSE is taken only after the fix's commit and push.
- [ ] Lost work:
  - An API overload of three undelivered implementer dispatches self-pauses naming the pending node, and the next launch makes the fix again.
  - A session lost during the implementer, a saved `Dispatch` with no return, does the same.
  - A commit killed after it landed, its tick in `HEAD`, is published by the next launch and never made again; the walk goes on at the next open fix.
- [ ] A job's time limit: with `HARNESS_JOB_DEADLINE_EPOCH` leaving too little for a fix in a drive that has already worked, the drive halts at `pick` before the next fix with a budget pause. Every earlier fix is committed and pushed, and the next drive goes on at that fix.
- [ ] Parks across launches:
  - An unanswered test-fix park of the round runs nothing on the next launch.
  - A park answered for another round, or for the task run, does not release it.
  - Answered, the fix is made again with the answer in its prompt, and the answer is archived only once that fix's commit lands, through the drive's `consumed:` line.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_user_review_run_gates_interruptions.py` passes.
- Every case asserts the branch's commits after each drive: no commit carries a test fix whose layers were not all reviewed `PASS` in that same walk (an `already_passing` layer excepted), and no finding is ticked in two commits.

**Deviations from plan:**

- No case found a behaviour missing from Tasks 1–12, so no fault is reported against another task.
- The unreadable-walk case's first drive now writes the plan, makes its fix and ends on gate round 2's `in-session`, handing off at `RG`; the walk is made unreadable there. The next drive starts at `resolve` and launches gate round 2 with no writer and no fix. That keeps the case's point ("writes no committed plan again") and extends it to the committed fix.
- `fix_item_drive_run.py`'s commit wrapper can kill only before it stages anything, which leaves the tick on disk alone. The case "a commit killed after it landed, its tick in `HEAD`" needs a kill after the commit, so `_kill_once_landed` patches the planted main checkout's `bin/commit-unit.sh`. The kill goes after the line that records the commit, anchored on one literal with an assertion that fails if that literal drifts, and it reuses `killed_drive`'s kill-at file with the value `landed review_item`, which no stock check matches. The helper module is not this task's target, so the patch is local to the suite.
- STOP and the kill switch "during a reviewer dispatch" are written by the second reviewer session's `writes`. That session returns `FAIL`, so the walk halts before `limit`, with two failed reviews saved.
- **Assumption:** "reviewed `PASS` in that same walk" is checked over the sessions of the drive that made the fix's commit. For each layer in the entry's `_(layer: …)_` tag, a `layer-reviewer` session for that finding and layer must come after the layer's last `layer-implementer` session, and the review file it names must hold `verdict: PASS` at the commit. Reversible: the check is the suite's `_assert_reviewed`.
- **Assumption:** a test drive takes no real time, so the case that halts before the next fix makes its second fix two-layer (`app, server`): 3900 seconds at `pick`, against 1980 for the one-layer first fix. `HARNESS_JOB_DEADLINE_EPOCH` is set 3000 seconds ahead, and `R3` is reopened so the fixes row runs first and the drive "has already worked". Reversible: the deadline and the second fix's layers are literals in that case.
- The parks bullets are one case over a test fix's `implement` park: unanswered, then held by a task run's answered pair and by round 2's, then answered, then a STOP drive that keeps the pair, then the drive whose fix commit consumes it. The existing writer-park case stays as it was.
