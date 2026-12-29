### Task 16 — Remove the orchestration fork of a typed task run

**Goal:** Delete the instruction file whose whole content was how a session has a failed round's findings fixed, and remove what the shared modules and the plugin's flow documents say of that session work.

**Depends on:** Task 14, after which no suite under `cli/test/` reads the file; Task 15, after which neither the command nor the session's part sends a session to it.

### Targets

- `plugin/instructions/plan_orchestration_instructions_autonomous.md` (deleted)
- `plugin/instructions/dispatch_discipline_instructions.md`
- `plugin/instructions/improvement_observations_instructions.md`
- `plugin/docs/AUTONOMOUS_FLOW.md`
- `plugin/docs/AUTONOMOUS_FLOW_WHITEBOARD.md`

**Work:**

- [ ] Delete the fork. `plan_orchestration_instructions_core.md` with its `### E.3 Fix loop`, `unit_loop_core.md` with its row `E.3`, the semi-autonomous fork and the user-review fixes fork stay as they are: the semi-autonomous flow and the user-review flow run them.
- [ ] `dispatch_discipline_instructions.md`: remove the bullet on the fixes of a task run typed in a terminal. That session adds nothing to a prompt and owes no record.
- [ ] `improvement_observations_instructions.md`: its title, its opening list and each sentence that names a task run's session speak of a user-review round alone. Every rule the user-review fork cites stays under its heading.
- [ ] `AUTONOMOUS_FLOW.md`: a typed task run is the flow host's to the end, its session has the same part as in a docs catalog run, and only the user-review fixes have an unattended fork. Every passage with the exception for the fixes of a failed round loses it; the exception for a round's interactive tests stays. Re-point the three citations of the deleted file: the workflow park point to `task_plan_writing_instructions_autonomous.md` → `## The session's part`, the kill switch to `user_review_fixes_instructions_autonomous.md` → `## Override B — global kill switch`, and `Override I` to the user-review fork alone.
- [ ] `AUTONOMOUS_FLOW_WHITEBOARD.md`: the same exception goes from its two passages.

**Verification:**

- `git grep -n "plan_orchestration_instructions_autonomous" -- plugin` prints nothing.
- `git grep -nE "fixes of (a|each) failed round|failed rounds of interactive tests" -- plugin` prints no line that gives them to the session of a task run.
