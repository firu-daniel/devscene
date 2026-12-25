### Task 16 — Say in the plugin's flow documents who implements a typed run

**Goal:** `AUTONOMOUS_FLOW.md` and its whiteboard say that in a task run started from a terminal the flow host plans and implements, and that the session orchestrates from the reviews on.

**Depends on:** Tasks 14 and 15, whose files these documents point at. In a typed task run the flow host picks each task, builds the implementer's prompt, reads the return, commits and ticks, up to the ledger's `A`. The session starts the agents, hands back what they return and puts the questions to the user.

### Targets

- `plugin/docs/AUTONOMOUS_FLOW.md`
- `plugin/docs/AUTONOMOUS_FLOW_WHITEBOARD.md`

**Work:**

- [ ] `## The wiring table`: the rows on the routing of the planning loop, on the session's part, on the implementation forks and on `terminal_walk.md`.
- [ ] The walk of the phases: **Who takes the steps depends on how the run started.**, and the implementation phase where it says who runs it.
- [ ] The passages on questions, on PAUSE, on the pause a run takes itself, on the heartbeat and the progress line, on dispatch additions and on the kill switch: each names a typed task run's committed plan as the place where the session takes over. It is now the implemented plan. A question of the implementation therefore has a question file.
- [ ] The whiteboard: the same facts, in its own words, wherever it names the hand-over.

**Verification:**

- `git grep -nE "committed plan|from implementation on" -- plugin/docs` finds no sentence that hands a typed task run to its session there.
- What both documents say of a headless run, a docs catalog run and a user-review round is unchanged.
