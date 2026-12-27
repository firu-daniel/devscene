### Task 15 — Take the docs phase out of the shared autonomous modules

**Goal:** The modules the autonomous flows share no longer give a round's session its documentation phase, and none of them points to `commit_calls.md`, which has no caller left once that phase is the flow host's.

**Depends on:** Task 5: the flow host drives a typed round up to `R5d`, flips it, and hands over at the first open entry after it.

**What the session of a typed round does from now on:** it flips `R4`, `R5s`, `R5o`, `R5c` and `R5`. It resumes at `R4` or at the first open entry after `R5d`. When the first open entry is `R5d`, `RG`, `RU` or an earlier one, it runs nothing and returns to its calling command.

**Where this task stops.** The round's own instruction files are Tasks 16 and 17. `commit_calls.md` is deleted by Task 19, once nothing cites it.

### Targets

- `plugin/instructions/autonomous_pause_and_ledger.md`
- `plugin/instructions/plan_orchestration_instructions_autonomous.md`
- `plugin/instructions/task_plan_writing_instructions_autonomous.md`
- `plugin/instructions/improvement_observations_instructions.md`
- `plugin/instructions/dispatch_discipline_instructions.md`

**Work:**

- [ ] `autonomous_pause_and_ledger.md`: `### 1.5`, where `R5d` leaves the fork's row and joins what the flow host flips; `### 1.6`, the sentence that flips `R5d` alone; `### 1.7`, the resume point of a round's session. The templates of `### 1.3` and the completion check, which still reads `R5d`, stay word for word.
- [ ] `plan_orchestration_instructions_autonomous.md`, `## Autonomous-fork commit points`: the user-review list has one point of the flow host's from the first gate round to the flip of `R5d`, and the point on the docs target list goes. The flips after it are the session's. The closing paragraph loses the exception for free-form commits, because no session makes one.
- [ ] `task_plan_writing_instructions_autonomous.md`, `## Clarification channel`: how much of a round the flow host drives.
- [ ] `improvement_observations_instructions.md`: the documentation phase joins the parts the flow host drove, wherever they are listed. Rule 6 no longer names the two docs agents' fields, since no session receives those returns. The pointer to `commit_calls.md` goes; the one to §1.6 beside it says the same.
- [ ] `dispatch_discipline_instructions.md`, `## Commit mechanics`: state the spelling there, every token literal, no `$`, the call alone in its Bash call, in place of the pointer. The semi-autonomous flow reads this section, so name no autonomous module.

**Verification:**

- `git grep -nE "commit_calls|docs_phase_instructions" --` over the five files: no hit.
- `git grep -nE "R5d|after .?RG" --` over the five files: each hit names the flow host as the one who flips it, the resume point after it, the template or the completion check.
- Every sentence left in the changed passages tells its reader what to do or gives a fact it needs for that.
