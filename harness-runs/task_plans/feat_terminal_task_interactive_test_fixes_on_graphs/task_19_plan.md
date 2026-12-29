### Task 19 — Record the decision and correct the operator documents

**Goal:** Record how and why a typed task run's fixes moved onto a graph, and correct the remaining operator documents that give them to the session.

**Depends on:** Tasks 3 to 7, which hold the design recorded here; Task 18, which deleted `plugin/instructions/plan_orchestration_instructions_autonomous.md`.

### Targets

- `docs/flow-graph-walker.md`
- `docs/watcher.md`
- `docs/remote-execution.md`

**Work:**

- [ ] `flow-graph-walker.md`: a new last section, `### A task run's interactive-test fixes typed in a terminal`, in the form of the section before it, dated with the day it is written and naming this branch. Each decision has its reason and its cost:
  - the fixes use the loop that implements tasks, over a row built per round, in a graph of their own beside the tests' graph;
  - the tests' row always comes first, so the question after the third failed round cannot be passed by, except when a fix's agent is out or a commit or push of a fix waits to be finished;
  - a finding's file comes from the list's pointer, read as the commit wrapper reads it;
  - they are not reviewed one by one;
  - the user's changes are left out of the commits;
  - the closing step derives the findings closed without a fix from the commits, under the heading sessions used;
  - the orchestration fork is deleted, with no fallback and no setting;
  - the new graph changes the digest of runs under way, which are asked once.
- [ ] The same section says what it supersedes in `### A task run's interactive tests typed in a terminal` and in the older sections that give these fixes to the session, what stays, and under **Not yet run.** what only a real session can show, with the suites that hold the rest. Do not edit an older section.
- [ ] `watcher.md`: the passage on the graph of the interactive tests names the new graph, and the passage on what a typed run hands over names a user-review round's `R4` alone.
- [ ] `remote-execution.md`: the sentence on a plan's workflow change cites `plugin/instructions/task_plan_writing_instructions_autonomous.md` → `## The session's part` in place of the deleted file.
  - The passage **Push frequency — a finding, not a change.** loses its fenced `grep` command, which reads the deleted file, and with it the words "Re-derive the answer from the repository root" and "The paragraph it reaches states that". It states the rule itself, with sources that exist: a session's commits carry `--push` in the same wrapper call (`plugin/instructions/user_review_fixes_instructions_autonomous.md` → `## Override E`), and the flow host pushes in a step apart from the commit, through `push-branch.sh` (`devscene-flow-host/src/devscene_flow_host/host/push_points.py`). Correct the clause that only the docs flows keep a separate `push-branch.sh` call. What the passage says about a killed job and the job's last push stays.

**Verification:**

- Every path and symbol the new section names exists.
- `git grep -nE "hand over at .E.|session has them fixed" -- docs/watcher.md` prints nothing.
- `git grep -n "plan_orchestration_instructions_autonomous" -- docs/remote-execution.md` prints nothing.

**Deviations from plan:**

- `docs/watcher.md` → **Where it runs, by execution mode.** also said that a task run's session does the interactive tests from its own instructions. The plan does not name that sentence; it is corrected too, and the list of decision sections after it names the two on the interactive tests.
- The plan says that the flow host pushes in a step apart from the commit. That holds for the commits of tasks, reviews and fixes; several artifact commits, a document's among them, carry `--push` through `host/commit_points.py` → `commit_artifact`. The passage in `docs/remote-execution.md` states both.
- The new section records one open point under the cost of the rows' order: a round's list that the user ticked whole and changed in another way too, with no commit, ends the call with exit 2. Tasks 7 and 9 recorded it and no task changed it.
