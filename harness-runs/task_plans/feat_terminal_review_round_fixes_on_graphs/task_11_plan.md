### Task 11 — Prove interruptions, stops and changes of route in the fixes

**Goal:** Prove that a round cut at any step of its fixes goes on from there, on the same route or the other: it repeats no committed fix, loses none whose tick no commit holds, and commits nothing an interrupted agent left as another fix's work.

**Depends on:** Task 10's use of `round_planning_run.py`: a round planted at `R3` with open findings; `kill_at_commit` for a finding, before the tick, between the tick and the commit, and after the commit; the restoring fake; and a stand-in for the session that can be cut at an agent, before or after it wrote.

### Targets

- `devscene-flow-host/tests/test_terminal_fixes_interruptions.py` (new)
- `devscene-flow-host/tests/round_planning_run.py`

**Work:**

- [ ] The session cut at the implementer and at the reviewer of the first and of the second of two fixes, before the agent wrote and after, then the command typed again. The agent that is cut writes a file its second run does not write: that file is in no commit, and its copy is under `state/scratch/`. A failed review made before the cut still counts and is in the fix's commit.
- [ ] A call killed at a fix's commit at each of the three points, at the commit of `R3`, and between a fix's commit and its push. The same for a headless drive that a session then takes over.
- [ ] Both changes of route at the same places. A headless drive that takes over from a session does the open fix again. A `returned` typed after the other route went on is refused with exit `1` and nothing changed.
- [ ] STOP and the kill switch while an implementer and while a reviewer is out: the return is taken, nothing is committed, and the fix is done again. PAUSE at the same places: the fix is committed, then the round stops. Three overloaded returns stop it as `undelivered`. Each `go_on:` names the file and the command.
- [ ] A blocker, the review limit, a workflow change, a refused commit and a held push, each left unanswered at the session's end, asked again by the next `run`, and gone on from once answered on either route. A question a headless run left open, and one it left answered, are each taken up by a session. An answer the watcher archived still reaches its fix.

**Verification:**

- Every case ends with the fixes' files, the ticks, the ledger marks and the commit subjects of the uninterrupted round. An added commit is asserted as a literal where it occurs.
- No fix's subject and no `chore: Flow progress R3 for feat_x` appears twice in any case.
- In no case does a fix's commit hold a path that another fix's scripted answer wrote.

**Deviations from plan:**

- `devscene-flow-host/tests/task_planning_run.py` is edited too: `set_aside_copies` now takes any `RecordedRun`, so this suite reads a round's kept copies with it.
- `round_planning_run.py` had no kill between a fix's commit and its push, and none for `R3`'s commit alone. It gained `kill_at_push_after(k)` and the kind `ledger-flip-<entry>` of `kill_at_commit`.
- "Every case ends with the fixes' files … of the uninterrupted round" holds for the work files. A fix interrupted after a review file was written keeps that file, so its commit holds one review file more. Each case states that count as a literal.
- A headless drive that finds `R3` committed goes on to the gates, which refuse to run in the planted run, so that case ends in the gates' park with nothing more committed.
- **Assumption:** "a workflow change" is the workflow park point, an implementer's `blocker` answered until the change is on the branch, since the plan names a held push beside it. Reversible: one test case.
