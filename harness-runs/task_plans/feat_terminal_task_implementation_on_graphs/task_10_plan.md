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

**Deviations from plan:**

- The plan names test files only; `host/engine_run.py`, `host/task_files.py` and `tests/test_task_files.py` changed too. The new suite showed that a headless drive taking over from a session killed between a task's tick and its commit passed over that task and wiped its work, the tick staying on disk as done. The same kill at `A` put its tick into the setup row's ledger commit. The task prompt requires an interrupted task to be done again also *"when a headless run takes over from a session"*.
- **Assumption:** the task prompt also rules out *"Any change to what a headless run does"*, so a headless drive takes such ticks back only where the task files record shows that a typed call wrote the saved walk last (`moved_the_walk_last`). Reversible: it is one branch in `_run_start`. Every other headless drive is unchanged, so a headless run killed at that point and continued headless still passes over the task.
- No case holds a `chore: Record run reports for feat_x` commit: from a committed plan on, no agent of the run adds to that record.
- `kill_at_commit` takes a ledger entry's id for the kind `ledger-flip`, because the setup row asks for a commit of that kind before the first task.
