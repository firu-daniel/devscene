### Task 15 — Start the orchestration instructions at the reviews

**Goal:** `plan_orchestration_instructions_autonomous.md` and the ledger's module no longer give the session of a typed task run any step of the implementation, and still give it all it needs for the reviews, their fixes and the end of the run, on a fresh run and on a resumed one.

**Depends on:** Task 14. When the session opens this file it finds: `P0` to `P3` and `A` resolved, every task committed with its tick, no question of the implementation open, and the pairs of later phases still at the top level of `<state_dir>/clarifications/<branch>/`.

**Where this task stops.** `plan_orchestration_instructions_core.md` and `unit_loop_core.md` do not change: the semi-autonomous flow runs their Phase A and row `A`, and the reviews' fixes run the same loop.

### Targets

- `plugin/instructions/plan_orchestration_instructions_autonomous.md`
- `plugin/instructions/autonomous_pause_and_ledger.md`

**Work:**

- [ ] The opening runs the core's phases **A1.5 → A2 → B → C → C2 → E → G → D**. `## Override F` names the rows this session runs, without `A`. `## Override G` loses the flip point of `A`, and says that `P0` to `P3` and `A` are resolved on entry.
- [ ] ``### `<escalate>` — the clarification reroute``: the pair bullet that names `task_implementation` keeps the engine's later rows and drops that one, since the flow host reads its own. **A workflow park point.** stays, for a review finding whose fix changes a workflow file; where it says *per-task file*, say the detail file the blocker names. Both review-question origins, the `Phase G` text and `### Workflow change (applied by hand)` stay word for word.
- [ ] `## Autonomous-fork commit points`: the one point the flow host makes before this fork starts now runs from the re-screened input to the flip of `A`, every task's commit included. The user-review list does not change.
- [ ] `## Override I`: the bullet on `note:` lines covers the calls that planned and implemented. The inputs for dispositioned units stay as they are: `<task_files_dir>` and `<story_path>` with `Task K` are read from committed files.
- [ ] `autonomous_pause_and_ledger.md`, §1.5: the orchestrator's row starts at `A1.5g`, and `P0` to `P3` and `A` are resolved before a task run's session reads the ledger. §1.1 to §1.4, §1.6 to §1.8 and §2 stay, but for a sentence that gives a task run's session a task to commit.

**Verification:**

- No line of either file has the session of a typed task run dispatch, commit or tick a task.
- `git grep -n "Phase A\b" -- plugin/instructions/plan_orchestration_instructions_autonomous.md` finds no phase to run.
- Every heading of both files that another plugin file or `docs/instruction-files.md` cites is unchanged.
