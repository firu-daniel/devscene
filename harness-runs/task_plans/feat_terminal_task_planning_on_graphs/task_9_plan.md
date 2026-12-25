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

**Deviations from plan:**

- *"the round is committed, then the run stops"* holds for PAUSE only. GraphScene exempts a round's commit from PAUSE but asks STOP before every step (`graphscene/src/graphscene/engine/run_loop.py` → *"STOP is asked whatever the flag"*), and Task 5's `test_a_stop_waits_for_the_returns_that_are_owed` pins the same for the planning row. With STOP and the kill switch the three answers are kept, and the next call commits the round with no reviewer started again. The cases assert that.
- *"the same … commit subjects … except the `plan-round-partial` commit"* does not hold for two more commits, each asserted as a literal at its place. `chore: Record run reports for feat_x` is also made at every stop, and by a session that finds the record uncommitted before it goes on. `chore: Add flow-progress ledger for feat_x` is made once more when a headless drive takes over from a session, since it marks `E` skipped; the ledger marks then hold `[-]` for `E`.
- *"the same plan files"* has one addition: the UI-test plan's reviewer cut after it wrote `review_0.md` goes out again for the next free number, so `review_1.md` is there too. That number is the planning core's rule for `ui_review`.
- A PAUSE while a round is out adds no partial commit, because the round's own commit has taken everything. The partial commit is asserted for a PAUSE while the writer is out and for the overload.
- `devscene-flow-host/tests/terminal_docs_run.py` is edited though it is not a target: the loop that makes each call a process of its own, and `hand_back`, took a docs run only. The docs suites that use it were not run here; that they still pass rests on the typecheck and on reading, and is deferred to the Run gates phase.
- `tests/test_terminal_task_agreement.py`, which this unit neither created nor edited, was run once, early, over the edited `task_planning_run.py`: 11 passed. The test-run rule does not allow that run, and it is no evidence for the final text of that module; the Run gates phase runs the suite.
