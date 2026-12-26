### Task 12 — Prove interruptions, stops and changes of route in the gates

**Goal:** Prove that gates cut at any step go on from there, on the same route or the other, repeat no committed plan or fix and no gate round, do an interrupted step again as a whole, and commit nothing an interrupted agent left as another step's work.

**Depends on:** Task 10's planted run: the kills at a commit, the cut of a session at an agent and during a round, the count of each round's starts. Task 8, by which both routes take back a test fix's tick that no commit holds. Task 2, by which a finished round's verdict stands while the user's uncommitted files have not changed.

### Targets

- `devscene-flow-host/tests/test_terminal_gates_interruptions.py` (new)

**Work:**

- [ ] The session cut at the writer, the reviewer, the reviser, the writer in answer mode and a finding's implementer, before each wrote and after, then the command typed again. The agent that is cut leaves a file its second run does not write: it is in no commit, and its copy is under `state/scratch/`, except a review file, which stays.
- [ ] The session cut while a round runs and after it finished, then typed again: the round is joined, or its verdict taken, and is started once. The same with an uncommitted file of the user's in the tree. A round a headless drive left running is collected by a session, and the other way round.
- [ ] A kill at the plan's commit, at a fix's and at the tick of `G`, before the tick, between the tick and the commit, and after it landed, each in four orders: session then session, session then headless, headless then session, headless then headless. The last order, between a fix's tick and its commit, is the gap the task prompt names: the fix is made again and its work is in the commit.
- [ ] STOP, the kill switch and PAUSE while a round runs, inside a call and between two calls: the round's process group is asked to end, and `action: stopped` names the file and the command. The same three while an agent is out: its return is taken first, and PAUSE waits for a fix's commit. Three overloaded returns stop the run as `undelivered`.
- [ ] Each question left open at the session's end, then asked again by the next `run`, answered and gone on from, a refused commit, a held push and a workflow change among them. A `returned` typed after the other route went on exits `1` with nothing changed.

**Verification:**

- Every case ends with the plans, fixes, ticks, ledger marks and commit subjects of the uninterrupted run; an added commit is a literal where it occurs.
- No `Test fix <K>` subject of one round and no `chore: Flow progress G for feat_x` appears twice.
- A run whose gates have passed, started again with a later step's files uncommitted, answers `done` with its first open entry and leaves those files as they are.

**Deviations from plan:**

- "It is in no commit" does not hold on one route. A finding file that an interrupted writer or plan reviewer left in the plan's folder is in the plan's commit when a **headless** drive goes on, since such a drive puts nothing back under the state directory. It is in the commit of its own step, not of another one, and the index does not name it. The suite asserts it as an allowed difference. Changing it would change headless runs, which the story's `## Context` rules out. When the command is typed again the file is put back and its copy kept, as the plan says.
- A kill at the tick of `G` before its commit ends with no `chore: Flow progress G for feat_x`: the next start commits the ledger, tick included, as `chore: Add flow-progress ledger for feat_x`. That is `host/engine_run.py`'s stated rule for `G`. The same commit takes the tick after a refused commit of `G`.
- The plan's commit has two kill points, not three, since it ticks nothing; `G`'s has two, since the host ticks before it asks for the commit.
- PAUSE while the plan's writer is out stops the run at once, with nothing committed. It waits only for the commit of a fix.
- A user's uncommitted file beside a round is tested with the command typed again alone. A headless drive takes every file as the run's.
- **Assumption:** the round's process in the STOP, kill-switch and PAUSE cases is a real `sleep` that leads its own group, listed by a planted `ps`, because the planted rounds are files alone; the test removes the dead round's `.running` file itself. Reversible, in the new suite alone.
