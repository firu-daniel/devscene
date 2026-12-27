### Task 10 — Prove interruptions, stops and changes of route in a round's gates

**Goal:** Prove that a round's gates cut at any step go on from there, on the same route or the other, repeat no committed plan, no committed fix and no gate round, do an interrupted step again as a whole, and commit nothing an interrupted agent left as another step's work.

**Depends on:** Task 7's planted round: the kills at a commit, the cut of a session at an agent and during a round, the count of each round's starts. Task 5, by which a typed start takes back a test fix's tick that no commit holds. Task 2, by which the failed reviews of an interrupted fix stay on disk and count.

**The model to follow** is `test_terminal_gates_interruptions.py`, the same suite for a task run.

### Targets

- `devscene-flow-host/tests/test_terminal_review_gates_interruptions.py` (new)

**Work:**

- [ ] The session cut at the plan's writer, its reviewer, the reviser, the writer in answer mode, a fix's implementer and its layer reviewer, before each wrote and after, then the command typed again. The agent that is cut leaves a file its second run does not write: it is in no commit, and its copy is under `state/scratch/`, except a review file, which stays.
- [ ] A fix with failed reviews behind it, cut at its implementer and at its reviewer: the fix starts again from its first layer, the earlier failed reviews still count towards the limit, and they are in its commit. The same when a headless run made them, and when a headless run takes over.
- [ ] The session cut while a round runs and after it finished, then typed again: the round is joined, or its verdict taken, and is started once. The same with an uncommitted file of the user's. A round a headless drive left running is collected by a session, and the other way round.
- [ ] A kill at the plan's commit, at a fix's and at the tick of `RG`, before the tick, between tick and commit, and after it landed, in four orders: session then session, session then headless, headless then session, headless then headless.
- [ ] STOP, the kill switch and PAUSE while a round runs, inside a call and between two, and while each agent is out; three overloaded returns. Each question of the gates left open at the session's end, then asked again by the next `run`, answered and gone on from, and one answered by the other route.

**Verification:**

- Every case ends with the plans, fixes, ticks, ledger marks and commit subjects of the uninterrupted round; an added commit is a literal where it occurs.
- No `Test fix <K>` subject of one gate round and no `chore: Flow progress RG for feat_x` appears twice.
- `action: stopped` names the file to delete and the command to type. A `returned` typed after the other route went on exits `1` with nothing changed.
- What a headless drive does with an interrupted step is asserted as it is today. A difference from a typed one is a literal in the module docstring.
