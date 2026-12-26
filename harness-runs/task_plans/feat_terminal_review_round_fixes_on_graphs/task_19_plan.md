### Task 19 — Say in the plugin's flow documents who makes a round's fixes

**Goal:** The two flow documents say that the flow host takes a user-review round typed in a terminal up to its implemented fixes, and that the session is the orchestrator after that.

**Depends on:** Tasks 16 to 18, which moved the hand-over to the first open entry after `R3`.

### Targets

- `plugin/docs/AUTONOMOUS_FLOW.md`
- `plugin/docs/AUTONOMOUS_FLOW_WHITEBOARD.md`

**Work:**

- [ ] `AUTONOMOUS_FLOW.md`, the opening on instruction cores: the start, the fix planning and the fixes of a user-review round have no unattended fork. The fixes' prompts are the ones the unit loop's row for a round's fixes states.
- [ ] The wiring table: the rows on the terminal walk, on the fix-implementation core and its forks, and on the improvement observations, which `flow-walker.sh observations` now fills with what the flow host noticed up to the implemented fixes.
- [ ] `## Instruction-file shape` and `## The inner loop of a task-prompt run`: the sentences on how far the flow host drives a round, on what the session's part covers, and on the entry from which the session orchestrates. Phase A's sentence on who runs the unit loop names the round's fixes too.
- [ ] `AUTONOMOUS_FLOW_WHITEBOARD.md`: the same in the paragraph on who orchestrates a typed flow and in the answer on how the flow asks a question.

**Verification:**

- `git grep -nE "committed fix plan|R3" -- plugin/docs`: every hit agrees with the new hand-over.
- No sentence says that a session implements, reviews or commits a fix of an autonomous round. The semi-autonomous and supervised flows are described as before.
