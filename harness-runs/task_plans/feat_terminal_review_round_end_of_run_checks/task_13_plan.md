### Task 13 — Correct the plugin's flow documents

**Goal:** `plugin/docs/` says that a user-review round started from a terminal ends with the configured end-of-run checks, run by the flow host, as a task run does.

**Depends on:** Task 4 for the behaviour: the flow host runs the checks after the tick of `R5`, in the same call, and asks the user through the session what a headless round parks on.

### Targets

- `plugin/docs/AUTONOMOUS_FLOW.md`
- `plugin/docs/AUTONOMOUS_FLOW_WHITEBOARD.md`

**Work:**

- [ ] `AUTONOMOUS_FLOW.md`, the wiring table: the row **Routing of the planning loop**, where the round's list ends *"which ends the round with no end-of-run checks"*, and the row **Unattended hands-on-review entry point**, which ends *"The round gets no end-of-run checks"*.
- [ ] `AUTONOMOUS_FLOW.md`, the ordered walk: the paragraph on who takes the steps, where the round's list stops at the tick of `R5`; **6. The closing phase (Phase D).**, which says where the checks run and that a round *"gets none"*, and what the session shows at the round's end; and the paragraph on live questions, which names a task run's end-of-run checks alone.
- [ ] `AUTONOMOUS_FLOW_WHITEBOARD.md`, the paragraph on who orchestrates: the flow host ends all three flows with the checks.

**Verification:**

- `git grep -nE "no end-of-run|gets none" -- plugin` finds no sentence about a user-review round.
- Every remaining sentence in the two files that names the end-of-run checks is true for a typed round, or says which flow it means.
- The supervised and semi-autonomous flows are described as before.
