### Task 16 — Take the fixes out of the plugin's shared modules and flow documents

**Goal:** Remove what the shared modules and the plugin's flow documents say of a session that has a failed round's findings fixed, and every citation of the orchestration fork of a typed task run, so that the fork can be deleted.

**Depends on:** Task 15, after which neither the command nor the session's part sends a session to `plugin/instructions/plan_orchestration_instructions_autonomous.md`.

**Where this task stops.** It leaves that file as it is. Task 18 deletes it together with its entries in the lists of `docs/instruction-files.md`, because registered checks compare those lists with the files under `plugin/`.

### Targets

- `plugin/instructions/dispatch_discipline_instructions.md`
- `plugin/instructions/improvement_observations_instructions.md`
- `plugin/docs/AUTONOMOUS_FLOW.md`
- `plugin/docs/AUTONOMOUS_FLOW_WHITEBOARD.md`

**Work:**

- [ ] `dispatch_discipline_instructions.md`: remove the bullet on the fixes of a task run typed in a terminal. That session adds nothing to a prompt and owes no record. The `<MAIN_REPO>` row, which cites `main_repo_resolution.md`, stays.
- [ ] `improvement_observations_instructions.md`: its title, its opening list and each sentence that names a task run's session speak of a user-review round alone. Every rule the user-review fork cites stays under its heading, and so does the citation of `review_files.md`.
- [ ] `AUTONOMOUS_FLOW.md`: a typed task run is the flow host's to the end, its session has the same part as in a docs catalog run, and only the user-review fixes have an unattended fork. Every passage with the exception for the fixes of a failed round loses it; the exception for a round's interactive tests stays. Re-point the three citations of the orchestration fork: the workflow park point to `task_plan_writing_instructions_autonomous.md` → `## The session's part`, the kill switch to `user_review_fixes_instructions_autonomous.md` → `## Override B — global kill switch`, and `Override I` to the user-review fork alone. The citations of the shared modules stay.
- [ ] `AUTONOMOUS_FLOW_WHITEBOARD.md`: the same exception goes from its two passages.

**Verification:**

- `git grep -n "plan_orchestration_instructions_autonomous" -- plugin ":(exclude)plugin/instructions/plan_orchestration_instructions_autonomous.md"` prints nothing.
- `git grep -nE "fixes of (a|each) failed round|failed rounds of interactive tests" -- plugin ":(exclude)plugin/instructions/plan_orchestration_instructions_autonomous.md"` prints no line that gives them to the session of a task run.
- `git grep -lE "main_repo_resolution\.md|review_files\.md" -- plugin` lists the same files as before the task.
