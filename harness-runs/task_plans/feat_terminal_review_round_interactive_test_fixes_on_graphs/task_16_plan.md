### Task 16 — Document the fixes in the flow host's README

**Goal:** Say in `devscene-flow-host/README.md` how a typed user-review round has the findings of a failed test round fixed, and remove every passage that gives them to the session.

**Depends on:** Tasks 2 to 9, whose behaviour it describes; Tasks 12 to 15, whose suites it may name.

### Targets

- `devscene-flow-host/README.md`

**Work:**

- [ ] **A user-review round typed in a terminal.**: the table has one row more; replace the passages on the hand-over at `R4` and on what the `run` command does while a finding is open. Add the row of the fixes beside the interactive tests, as the section on a task run has it, and cite that section for what is the same: the order of the two rows and a list that cannot be read. State what is this row's own: a review in each layer, where the reviews lie, five failed reviews of a layer before the question, the label that names finding, test round and user-review round, and `R4` ticked by the tests' row.
- [ ] The observations of a round: who derives the four conditions, which notes of an earlier version's session are taken over, left out or kept with their hypothesis, and that no session writes notes. `ROUNDS_PROBLEM` and the other three name these fixes in **A user-review round's improvement observations.** In its bullet **What it reuses.**, the sentence on the agreement checks changes: since Task 4 they hold both observations graphs, the task run's and the round's, to `plugin/instructions/autonomous_pause_and_ledger.md` (`CORE_FOR_FLOW`), no longer to `improvement_observations_instructions.md`, which Task 22 deletes.
- [ ] The headless takeover: an open `R4` is marked `[-]`, and a started fix is put back before the gates (`host/open_test_round_fix.py`).
- [ ] The user's changes: these fixes are treated as the round's other fixes. List what cannot be told apart, as `host/task_files.py` does, with this row's own cases: what a session that made fixes in the old way left uncommitted counts as the user's; so does what an agent left who was out when `R4` was marked by hand; and a headless run that takes over drops a person's uncommitted edit with a started fix.
- [ ] Every other place that lists rows, graphs, flows or modules: **The phase table.**, **The engine**'s hand-offs, the dispatch counter, the drive start, checks 7, 11, 15, 19 and 20, `## The command line`'s tables of verbs and of actions, where `next:` and `findings:` go, `## Differences from flow-walker.sh`, and the module lists of `## The layers` and `## What it reads, answers and keeps`.

**Verification:**

- `git grep -nE "hands? (the round |the drive )?(over|off) at .?R4|findings:|session has (its|them|the) findings|session's notes of its fixes" -- devscene-flow-host/README.md` prints no line that states it of the present flow.
- `git grep -n "improvement_observations_instructions" -- devscene-flow-host/README.md` prints nothing.
- Every path and symbol the changed passages name exists.
