### Task 16 — Take a round's fixes out of the shared autonomous modules

**Goal:** The ledger and pause module and two files that describe shared contracts no longer give the session of a typed round the fixes or the flip of `R3`.

**Depends on:** Task 6. In a user-review round typed in a terminal the flow host writes `R0`, flips `R1`, `R2` and `R3`, writes the question files of the planning and the fixes, and makes every commit up to the flip of `R3`. The session goes on from the first open entry after it.

**What binds the text.** The reader of an instruction file is the agent that runs it. State what that session does, and nothing about how the flow host works beyond the facts it needs.

### Targets

- `plugin/instructions/autonomous_pause_and_ledger.md`
- `plugin/instructions/plan_orchestration_instructions_autonomous.md`
- `plugin/instructions/task_plan_writing_instructions_autonomous.md`

**Work:**

- [ ] `autonomous_pause_and_ledger.md` §1.5: the fixes fork flips `RU`, `R4`, `RG`, `R5d`, `R5s`, `R5o`, `R5c` and `R5`. The flow host flips `R1` to `R3` in every autonomous round, headless or typed, so the headless sentence no longer lists `R3` as a special case.
- [ ] §1.7: a round's session resumes at the first open entry after `R3`. When the first `[ ]` entry is `R3` or an earlier one, it runs nothing and returns to its calling command. The ledger template, the three markers and the resume rules for `RU` and `RG` keep their text.
- [ ] `plan_orchestration_instructions_autonomous.md`, the commit points of the user-review-fix flow: the flow host's one point runs from the round's start to the flip of `R3`, every fix's commit and review file included. The session's flips start after it.
- [ ] `task_plan_writing_instructions_autonomous.md`, the clarification channel: the flow host writes a round's question files up to its implemented fixes, and it reads the pairs of the planning and the fixes. A session reads a pair only when it names a Phase `QA`, `G` or `D` origin.

**Verification:**

- `git grep -nE "R3|committed fix plan" --` over the three files: every hit agrees with the facts above.
- Headings, wire literals and the commit subjects quoted in these files are byte-identical. The supervised and semi-autonomous flows read none of the changed passages.
