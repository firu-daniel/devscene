### Task 25 — Record the decision and correct the operator documents

**Goal:** Record how and why a typed round's test fixes moved onto a graph, and correct the remaining operator documents that give them to the session.

**Depends on:** Tasks 2 to 9, which hold the design recorded here; Tasks 12 to 15, whose suites the section names; Task 22, which deleted `plugin/instructions/user_review_fixes_instructions_autonomous.md` and `plugin/instructions/improvement_observations_instructions.md`.

### Targets

- `docs/flow-graph-walker.md`
- `docs/watcher.md`
- `docs/remote-execution.md`

**Work:**

- [ ] `flow-graph-walker.md`: a new last section, `### A user-review round's interactive-test fixes typed in a terminal`, in the form of the section before it, dated with the day it is written and naming this branch. Each decision has its reason and its cost:
  - the fixes use the loop of the round's other fixes, over a row built per test round, in a graph of their own that shares the task run's turn-taking with the tests;
  - they are reviewed layer by layer, and the review folders are those sessions used, one per test round;
  - a question names finding, test round and user-review round;
  - the user's changes are left out of the commits;
  - a headless run that takes over puts a started fix back before its gates;
  - the closing step derives four conditions from the committed files, a session's note of the same is left out, and two observations that need a judgement are dropped;
  - both instruction files are deleted, with no fallback and no setting;
  - the new graph changes the digest of rounds under way, which are asked once.
- [ ] The same section says what it supersedes, in `### A user-review round's interactive tests typed in a terminal` and in the older sections that give these fixes, their notes, their report or the hand-over at `R4` to the session, what stays, and under **Not yet run.** what only a real session can show, with the suites that hold the rest. Do not edit an older section.
- [ ] `watcher.md`: the passages on who commits, on the graph of a round's interactive tests, on the graphs that end a round and on what `run` and `returned` drive name the new graph and no hand-over.
- [ ] `remote-execution.md` → **Push frequency — a finding, not a change.**: the clause on a session's commits cites the deleted fork. No session of an autonomous flow commits any more, so the passage rests on the flow host's pushes, whose sources it already names. What it says about a killed job and the job's last push stays.

**Verification:**

- Every path and symbol the new section names exists.
- `git grep -nE "hands? over at .R4|session has (its|those|the) findings fixed|user_review_fixes_instructions_autonomous|improvement_observations_instructions" -- docs/watcher.md docs/remote-execution.md` prints nothing.
- `git diff` of `flow-graph-walker.md` shows added lines alone.

**Deviations from plan:**

- `watcher.md`, beyond the hand-over: the row numbers of the user-review graphs after the interactive tests move up by one, since the new row stands before them. The sequence of a headless round says that a started fix of the interactive tests is put back before the gates. The row on `commit-on-branch.sh` also names what the flow host commits for the interactive tests of a task run and for a round's last two steps, which it left out, and names semi-autonomous flows as the only sessions that commit.
- The new section names the two deleted instruction files by path, as deleted, and the older name `_hand_to_the_session` as replaced. These are the only names in it that no longer exist.
