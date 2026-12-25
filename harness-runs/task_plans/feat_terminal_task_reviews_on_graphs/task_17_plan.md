### Task 17 — Say in the plugin's flow documents who reviews a typed run

**Goal:** `AUTONOMOUS_FLOW.md` and its whiteboard say that in a task run started from a terminal the flow host plans, implements and reviews, and that the session orchestrates from the interactive tests on.

**Depends on:** Tasks 15 and 16, whose files these documents point at. In a typed task run the flow host builds each reviewer's prompt, reads the return, has a review checked, asks its questions through a question file, runs its fixes, commits and ticks, up to the ledger's `C2f`. The session starts the agents, hands back what they return and puts the questions to the user.

### Targets

- `plugin/docs/AUTONOMOUS_FLOW.md`
- `plugin/docs/AUTONOMOUS_FLOW_WHITEBOARD.md`

**Work:**

- [ ] `## The wiring table`: the rows on the routing of the planning loop, whose graphs now include the four review graphs, on the session's part, on the implementation forks, where the autonomous one starts after the reviews, on `terminal_walk.md`, and on the run summary, which no longer names `run_reports.md`: Task 19 removes that file.
- [ ] The walk of the phases: **Who takes the steps depends on how the run started.**, and each review phase where it says who runs it.
- [ ] The passages on questions, on PAUSE, on the pause a run takes itself, on the heartbeat and the progress line, on dispatch additions and on the kill switch: each names the implemented plan as the place where the session takes over. It is now the end of the reviews' fixes. A review question in a terminal therefore has a question file.
- [ ] The whiteboard: the same facts, in its own words, wherever it names the hand-over, among them *"while a task run is being planned and implemented"* and *"From a task run's reviews on"*.

**Verification:**

- `git grep -nE "from the reviews on|reviews on,|planned and implemented|run_reports\.md" -- plugin/docs` finds no sentence that hands a typed task run to its session before the interactive tests, and no citation of the removed file.
- What both documents say of a headless run, a docs catalog run and a user-review round is unchanged.
