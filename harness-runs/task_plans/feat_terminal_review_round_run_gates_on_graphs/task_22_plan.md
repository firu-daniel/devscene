### Task 22 — Record the decisions and update the watcher reference

**Goal:** `docs/flow-graph-walker.md` has a dated entry for a user-review round's gates typed in a terminal, and `docs/watcher.md` says which part of such a round the flow host drives.

**Depends on:** Tasks 1 to 12 for the behaviour, and Task 21, whose section of `docs/cli.md` the entry points to.

**The decisions to record**, each with its reason and its cost:

- The flow host hands over at `R4` and the session starts it again, as at `E` in a task run.
- A round's gates share the task run's modules through `GateScope`, instead of having copies of their own.
- The ledger's round stays at work until `RG` is committed, so a newer review file waits, also in a fresh `run` during the interactive tests. Before this branch such a `run` started the newer round once `RU` was resolved. Cost: a user who wants to drop a round has to let its gates pass first, or start a headless run, which goes by the newest review file.
- An interrupted test fix loses its source changes, with a copy, and keeps its review files, so that its failed reviews still count.
- A typed start takes back a test fix's tick that no commit holds. A headless one finds the unfinished fix by its record instead.
- What the session noted of the interactive tests stays in that session while the gates run. Cost: it is lost when the session ends before the round's observations step, as it was before.

### Targets

- `docs/flow-graph-walker.md`
- `docs/watcher.md`

**Work:**

- [ ] `docs/flow-graph-walker.md`: a new section `### A user-review round's gates typed in a terminal`, after the one on the UI-test plan update, opening **Decision 2026-12-27 (`feat_terminal_review_round_run_gates_on_graphs`).** Follow the form of the section before it: the decisions, what it supersedes above by heading and bullet, that no graph file changed, and **Not yet run.** with the suites that hold the behaviour. Older entries keep their text.
- [ ] In the same section say that the `description` of `cli/templates/scripts/flows/user_review_run_gates.graph.json` still ends *"No session walks this graph; its only reader is the run driver devscene-run-driver."*, that this is out of date, and why it stays.
- [ ] `docs/watcher.md`: the passages on who commits through the wrapper, on `flow-walker.sh`'s callers, and on which graphs a typed round walks.

**Verification:**

- Each heading and bullet the entry supersedes exists above it with the words quoted.
- Every suite named exists, and no figure of a real run is claimed.
- `git grep -nE "updated UI-test plan|after .?RU" -- docs/watcher.md`: every hit agrees with the hand-overs at `R4` and after `RG`.
