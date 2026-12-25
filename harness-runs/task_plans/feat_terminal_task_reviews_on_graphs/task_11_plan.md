### Task 11 — Prove interruptions, stops and changes of route in the reviews

**Goal:** Prove that reviews cut at any step go on from there, on the same route or the other, repeat no committed review or fix, do an interrupted one again as a whole, and commit nothing an interrupted agent left as another step's work.

**Depends on:** Task 9's planted run, with `kill_at_commit` for a finding and for a review's own commit, `SessionCut`, `HeadlessCut` and `restore_at_start`; Task 7, by which a tick no commit holds is taken back on both routes.

### Targets

- `devscene-flow-host/tests/test_terminal_reviews_interruptions.py` (new)
- `devscene-flow-host/tests/task_planning_run.py`

**Work:**

- [ ] The session cut at each kind of agent (reviewer, meta-reviewer, reviser, reviewer with an answer, a finding's implementer), before it wrote and after, then the command typed again. The agent that is cut writes a source file its second run does not write: that file is in no commit, and its copy is under `state/scratch/`.
- [ ] A kill at a review's commit and at a finding's: before the tick, between the tick and the commit, and after it landed. Also at the ledger commits of `Bm`, `C` and `C2f`. Each in four orders: session then session, session then headless, headless then session, headless then headless. The last order also covers a task of the plan, the gap the task prompt names.
- [ ] Both changes of route with a reviewer out, with its question open, and with its question answered. A `returned` typed after the other route went on is refused with exit `1` and nothing changed, also when that route stands at the same node of another review.
- [ ] STOP and the kill switch while a reviewer and while a fix is out: its return is taken, nothing is committed, and the step is done again. PAUSE at the same places waits for the review's or the fix's commit. Three overloaded returns stop it as `undelivered`. Each `go_on:` names the file, if any, and the command.
- [ ] A reviewer's question, a fifth failed check, a blocker, a workflow change, a refused commit and a held push, each left unanswered at the session's end: asked again by the next `run`, and gone on from once answered.

**Verification:**

- Every case ends with the reviews, fixes, ticks, ledger marks and commit subjects of the uninterrupted run. An added commit, such as `chore: Record run reports for feat_x`, is asserted as a literal where it occurs.
- No finding's subject and no `chore: Flow progress <entry> for feat_x` of the reviews' entries appears twice, and no review is committed twice with its tick.
- In no case does a commit hold a path another step's scripted answer wrote.
- A run whose reviews are all finished, started again with a later step's files uncommitted, answers `done` and leaves those files as they are.

**Deviations from plan:**

- `devscene-flow-host/tests/task_planning_run.py` is unchanged: Task 9 already gave it every kill, cut and script these cases need.
- A headless drive that takes over keeps no copy of what the interrupted agent left, since `restore-run-copy.sh` removes it. So the copies under `state/scratch/` are asserted where a session goes on, and their absence where a headless drive does.
- The kills at `Bm`, `C` and `C2f` have two points, not three: the host ticks a ledger entry before it asks for the commit, so there is no point before the tick.
- A check that wrote its file before the cut keeps it, as Task 5 decided, so a review done again after its last check ends with one more check file than the uninterrupted run. Each such file is a literal.
- A headless drive that takes over after `C2f` landed goes on to the gates, which the planted run cannot run. Those two cases assert that it parks there with no review, fix or tick made again.
- **Assumption:** the parity review has no case of its own, because its graph differs from the architecture review's in names alone; reversible, as one more case.
