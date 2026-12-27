### Task 16 — Say in the plugin's flow documents who updates the UI-test plan

**Goal:** The two flow documents say that the flow host takes a user-review round typed in a terminal up to its updated UI-test plan, and that the session is the orchestrator after that.

**Depends on:** Tasks 13 to 15, which moved the hand-over to the first open entry after `RU`.

### Targets

- `plugin/docs/AUTONOMOUS_FLOW.md`
- `plugin/docs/AUTONOMOUS_FLOW_WHITEBOARD.md`

**Work:**

- [ ] `AUTONOMOUS_FLOW.md`, the wiring table: the rows on the round's entry point, the session's part, the terminal walk, and the improvement observations, which `flow-walker.sh observations` now fills with what the flow host noticed up to the updated plan.
- [ ] `AUTONOMOUS_FLOW.md`, the prose: how far the flow host drives a round, in the passages on fix-plan writing, the order of phases, questions, the pause and the self-pause, the heartbeat and progress lines, and when the retention rules of the observations are read.
- [ ] `AUTONOMOUS_FLOW_WHITEBOARD.md`: the same in the paragraph on who orchestrates a typed flow and in the answer on how the flow asks a question.

**Verification:**

- `git grep -nE "implemented fixes|R3|UI-test plan" -- plugin/docs`: every hit agrees with the new hand-over.
- No sentence says that a session of an autonomous round updates or commits the UI-test plan. The interactive tests, and the semi-autonomous and supervised flows, are described as before.
