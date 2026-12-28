### Task 18 — Hand the session the round after its observations

**Goal:** The round's command and the session's part of it say that the flow host drives the round through its improvement observations, and the session tells the user what went wrong in the two steps.

**Depends on:** Task 17: the round's instruction file runs Phase D from the first open entry after `R5o`, returns to the command when `R5o` or an earlier entry but `R4` is the first open one, and has the session write its notes of the interactive tests to a file when it meets a problem.

**What the session sees.** Neither step stops for a failure a headless round goes past. A writer that wrote nothing, a refused commit, notes that could not be taken over and a failed push are `note:` lines of the call in which they happen. The session shows such lines only where its instructions say so.

### Targets

- `plugin/commands/branch-start-user-review-fix-autonomous.md`
- `plugin/instructions/user_review_fix_plan_writing_instructions_autonomous.md`

**Work:**

- [ ] The command: in `## Context`, everything up to the end of the improvement observations but the interactive tests is the flow host's, and the clarification digest, the completion check and the round's summary are the session's. In step 6, what each `next:` value means, `R4` or `R5c` and later, and which open entries send the session back to step 5.
- [ ] The command's section `## Retaining improvement observations — read before the rest of the round starts` goes, with step 6's pointer to it: the notes are written when a problem is met, as the instruction file states where they are needed.
- [ ] The session's part: its title and `## The session's part` say how far the flow host goes.
- [ ] The same section, step 3: the `note:` lines to show the user word for word also cover the two steps: no statistics were written, or their file or the observations were not written, not taken over, not committed or not pushed. The condition that `next:` names a later entry than `R4` stays, and so do the lines on the documentation phase.

**Verification:**

- `git grep -nE "R5d|R5s|Retaining|Retained|after the documentation phase|end of the documentation phase" --` over both files: each hit agrees with the hand-over after `R5o`, or speaks of the documentation phase itself.
- The first command, the values the two files hand to each other, `<fix_plan_path>` and `<fix_finding_dir>`, and the no-approval rule are unchanged.
- A session that reads the two files from the start knows, for every ledger entry that can be the first open one, whether to run the flow host or its own part.
