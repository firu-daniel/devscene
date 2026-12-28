### Task 20 — Take the two steps out of the shared autonomous modules

**Goal:** The modules the autonomous flows share no longer give a round's session its statistics or observations step.

**Depends on:** Task 5: in a typed round the flow host flips `R0` to `R3`, `RU`, `RG`, `R5d`, `R5s` and `R5o`, commits the statistics and the observations, and hands over at the first open entry after `R5o`. Task 17: the session flips `R4`, `R5c` and `R5`, and owes a dispatch-additions record for the interactive tests alone.

**What the session of a typed round does from now on:** it resumes at `R4` or at the first open entry after `R5o`. When the first open entry is any other, it runs nothing and returns to its calling command.

### Targets

- `plugin/instructions/autonomous_pause_and_ledger.md`
- `plugin/instructions/plan_orchestration_instructions_autonomous.md`
- `plugin/instructions/task_plan_writing_instructions_autonomous.md`

**Work:**

- [ ] `autonomous_pause_and_ledger.md`: `### 1.5`, where `R5s` and `R5o` leave the fork's row and join what the flow host flips in every autonomous round; the paragraph on a headless round keeps `R5c`. `### 1.6`, the passage on a round's closing steps. `### 1.7`, the resume point of a round's session. `### 1.8`, **When.**, whose list of steps before the check is now the flow host's two and the session's digest. The predicate, the remedy and the templates of `### 1.3` stay word for word.
- [ ] `plan_orchestration_instructions_autonomous.md`, `## Autonomous-fork commit points`, the user-review list: the flow host's point runs from the first gate round to the flip of `R5o`. The points on the statistics, on Phase D's dispatch-additions record and on the observations go. The flips after it are the session's.
- [ ] `task_plan_writing_instructions_autonomous.md`, `## Clarification channel`: how much of a round the flow host drives.

**Verification:**

- `git grep -nE "R5d|R5s|R5o|Override [DI]" --` over the three files: each hit names the flow host as the one who flips it, the resume point after `R5o`, the template, the completion check, or the task fork's own Override I.
- In `### 1.6` the sentence *"Call each wrapper once, alone."* and the definition of **Once, alone** after it stay word for word, because a test holds them.
- Every sentence left in the changed passages tells its reader what to do or gives a fact it needs for that.
