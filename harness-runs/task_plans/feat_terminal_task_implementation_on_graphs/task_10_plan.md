### Task 10 — Prove interruptions, stops and changes of route

**Goal:** Prove that an implementation cut at any step goes on from there, on the same route or the other, repeats no committed task, does an interrupted one again as a whole, and commits nothing an interrupted agent left as another task's work.

**Depends on:** Task 9's planted run with a committed plan, and Task 8's `kill_at_commit` for a task, `HeadlessCut`, `SessionCut` and the restoring fake.

### Targets

- `devscene-flow-host/tests/test_terminal_implementation_interruptions.py` (new)
- `devscene-flow-host/tests/task_planning_run.py`

**Work:**

- [ ] The session cut at each task's implementer, before it wrote and after, then the command typed again. The agent that is cut writes a file its second run does not write: that file is in no commit, and its copy is under `state/scratch/`.
- [ ] A call killed at a task's commit: before the tick, between the tick and the commit, right after it landed, and at the commit of `A`. The same for a headless drive that a session then takes over.
- [ ] Both changes of route at the same places. A `returned` typed after the other route went on is refused with exit `1` and nothing changed, also when that route stands at another task's implementer, where the saved walk has the same content.
- [ ] STOP and the kill switch placed while an implementer is out: its return is taken, nothing is committed, and the task is done again after the file is deleted. PAUSE at the same place: the task is committed, then the run stops. Three overloaded returns stop it as `undelivered`. Each `go_on:` names the file and the command.
- [ ] A blocker, a workflow park point, a refused commit and a held push, each left unanswered at the session's end: asked again by the next `run`, and gone on from once answered. The park point's answer without the pushed change is asked again.

**Verification:**

- Every case ends with the tasks' files, the ticks, the ledger marks and the commit subjects of the uninterrupted run. An added `chore: Record run reports for feat_x` is asserted as a literal where it occurs.
- No task's subject and no `chore: Flow progress A for feat_x` appears twice in any case.
- In no case does a task's commit hold a path that another task's scripted answer wrote.
