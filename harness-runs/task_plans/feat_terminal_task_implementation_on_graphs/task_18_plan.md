### Task 18 — Update the maintainer notes on the instruction files

**Goal:** `docs/instruction-files.md` says which part of a typed task run the instruction files serve after Tasks 14 to 16, and what a change to the unit loop reaches.

**Depends on:** Tasks 14 to 16. The orchestration fork starts at the implemented plan. `plugin/instructions/task_plan_writing_instructions_autonomous.md` holds what the session does while the flow host plans and implements. The two cores did not change.

### Targets

- `docs/instruction-files.md`

**Work:**

- [ ] `## 1. Who cites each shared module`: re-derive by `git grep` over `plugin/` each list that `plugin/commands/branch-start-plan-autonomous.md`, `plugin/instructions/task_plan_writing_instructions_autonomous.md`, `plugin/instructions/plan_orchestration_instructions_autonomous.md` or `plugin/instructions/autonomous_pause_and_ledger.md` entered or left, and correct it.
- [ ] `## 2. The mode contract`: the paragraph on what the three autonomous forks serve, and the one on family 2, which says what the planning file holds.
- [ ] The notes on the ledger and the pause protocol, and on the `graph-hash` line: until when the flow host keeps them in a typed task run.
- [ ] The notes on the unit loop: row `A` is run by a session in the semi-autonomous flow alone. The flow host runs it on every autonomous route, so a change to that row or to how a task is committed also changes `host/loop_run.py`, `host/terminal_loop.py` and both copies of `task_implementation.graph.json`.

**Verification:**

- For each module whose list changed, the plugin files `git grep -l` finds for it are the plugin files listed.
- `git grep -nE "once the plan is committed|until the plan is committed" -- docs/instruction-files.md` finds no sentence about a typed task run's hand-over.
