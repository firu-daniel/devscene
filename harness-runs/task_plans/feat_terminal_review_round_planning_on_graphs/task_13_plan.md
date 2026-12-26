### Task 13 — Prove interruptions, stops and changes of route

**Goal:** Prove that a round cut at any step up to its committed fix plan goes on from there, on the same route or the other, and repeats no committed round or plan.

**Depends on:** Task 11: `round_planning_run.py` with `outcome_of(run)`, and the stand-in for the session, which can be cut at an agent, before or after that agent wrote its files.

### Targets

- `devscene-flow-host/tests/test_terminal_round_interruptions.py` (new)
- `devscene-flow-host/tests/round_planning_run.py`

**Work:**

- [ ] `round_planning_run.py`: end a drive or a call with `SIGKILL` at a named commit, before anything is staged or right after it landed, and end a headless drive while a named agent is out, as `fix_plan_drive_run.py` → `killed_drive` does.
- [ ] The session cut at each agent of a round with a FAIL round, once before the agent wrote and once after, then the command typed again. A call killed at each commit of the walk: the ledger's, the screen's, the lessons', the draft's, a round's and the fix plan's.
- [ ] With `phases.parity` on, a round of which one gate had answered when the session ended: typed again, the round closes once, and its commit holds both gates' files of that round.
- [ ] Both changes of route at the same places: a headless drive takes over from a session, and a session from a killed headless drive and from one that parked, with the question still open and with it answered. A `returned` typed after the other route went on is refused with exit `1`, with nothing changed.
- [ ] STOP, PAUSE and the kill switch placed while the gates are out: their returns are kept and the `go_on:` line names the file. Three overloaded returns stop the round as `undelivered`. A question left unanswered when the session ended is asked again. Each round then goes on to the committed plan.

**Verification:**

- Every case ends with the same fix plan, ledger marks and commit subjects as the uninterrupted round. A commit a pause or an overload adds, a lessons commit split in two and a reviewer that went out again are each asserted as literals where they occur.
- No `chore: Fix plan <n> round <k> for feat_x` and no `chore: Add user-review fix plan for feat_x` lands twice in any case, and an answer goes into the plan once.
