### Task 13 — Take the update out of the shared autonomous modules

**Goal:** The ledger and pause module and three files that describe shared contracts no longer give the session of a typed round the UI-test plan update or the flip of `RU`.

**Depends on:** Task 4. In a user-review round typed in a terminal the flow host writes `R0`, flips `R1`, `R2`, `R3` and `RU`, writes the question files of the planning, the fixes and the update, and makes every commit up to the flip of `RU`. The session goes on from the first open entry after it.

**What binds the text.** The reader of an instruction file is the agent that runs it. State what that session does, and nothing about how the flow host works beyond the facts it needs.

### Targets

- `plugin/instructions/autonomous_pause_and_ledger.md`
- `plugin/instructions/plan_orchestration_instructions_autonomous.md`
- `plugin/instructions/task_plan_writing_instructions_autonomous.md`
- `plugin/instructions/improvement_observations_instructions.md`

**Work:**

- [ ] `autonomous_pause_and_ledger.md` §1.5: the fixes fork flips `R4`, `RG`, `R5d`, `R5s`, `R5o`, `R5c` and `R5`. The flow host flips `R1` to `RU` in every autonomous round, so the headless sentence no longer lists `RU` as a special case.
- [ ] §1.7: a round's session resumes at the first open entry after `RU`. When the first `[ ]` entry is `RU` or an earlier one, it runs nothing and returns to its calling command. The sentence that has a resume at `RU` dispatch the writer goes. The ledger template and the markers keep their text.
- [ ] `plan_orchestration_instructions_autonomous.md`, the commit points of the user-review-fix flow: the flow host's one point runs to the flip of `RU`, the committed UI-test plan included. The separate point for the QA.0 augment goes, with its citation of `## Override L`. The session's flips start after `RU`.
- [ ] `task_plan_writing_instructions_autonomous.md`, the clarification channel: the flow host writes and reads a round's question files up to its updated UI-test plan.
- [ ] `improvement_observations_instructions.md`: the two passages on a round whose planning and fixes the flow host drove in a terminal now name its UI-test plan update too.

**Verification:**

- `git grep -nE "R3|\bRU\b|QA\.0|implemented fixes|planning and fixes" --` over the four files: every hit agrees with the facts above.
- Headings, wire literals and the commit subjects quoted in these files are byte-identical. The supervised and semi-autonomous flows read none of the changed passages.
