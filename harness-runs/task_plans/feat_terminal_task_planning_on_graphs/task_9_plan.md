### Task 9 — Prove interruptions, stops and changes of route

**Goal:** Prove that a task run cut at any step up to the committed plan goes on from there, on the same route or the other, and repeats no committed round or plan.

**Depends on:** Task 8, whose `task_planning_run.py` plants and drives a task run and gathers `outcome_of(run)`, and whose stand-in for the session can be cut at an agent, before or after that agent wrote its files.

### Targets

- `devscene-flow-host/tests/test_terminal_task_interruptions.py` (new)
- `devscene-flow-host/tests/task_planning_run.py`

**Work:**

- [ ] `task_planning_run.py`: end a drive or a call with `SIGKILL` at a named commit, before anything is staged or right after it landed, and end a headless drive while a named agent is out.
- [ ] The session cut at each agent of a run with a FAIL round and a UI-test plan, once before the agent wrote and once after, then the command typed again: the run ends whole, with each round and plan committed once.
- [ ] A round of which one, then two, of the three reviewers had answered when the session ended: typed again, the round is completed, closes once, and its commit holds all three review files of that round.
- [ ] Both changes of route at the same places: a headless drive takes over from a session, and a session from a killed headless drive. A `returned` typed after the other route went on is refused with exit `1`, nothing changed.
- [ ] STOP, PAUSE and the kill switch placed while a round is out: the three answers are kept, the round is committed, then the run stops and its `go_on:` names the file. Three overloaded returns stop it as `undelivered`. A question left unanswered at the session's end is asked again by the next `run`. Each run then goes on to the committed plan.

**Verification:**

- Every case ends with the same plan files, ledger marks and commit subjects as the uninterrupted run, except the `plan-round-partial` commit a pause or an overload adds, asserted as a literal.
- No subject `chore: Plan round <n> for feat_x` and no `chore: Add task plan for feat_x` appears twice in any case.
- A call killed between a landed commit and its next step is among the cases, for the round, the UI-test plan and the task plan.
