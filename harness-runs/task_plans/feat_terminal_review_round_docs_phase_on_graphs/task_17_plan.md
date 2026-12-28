### Task 17 — Hand the session the round after its docs phase

**Goal:** The round's command and the session's part of it say that the flow host drives the round through its documentation phase, and the session tells the user what went wrong there.

**Depends on:** Task 16: the round's instruction file runs Phase D from the first open entry after `R5d`, and returns to the command when `R5d`, `RG`, `RU` or an earlier entry is the first open one.

**What the session sees.** The phase stops for nothing that a headless round goes past. A failed survey, a skipped document, a refused commit and a failed push are `note:` lines of the call in which they happen. `terminal_walk.md` has the session show `note:` lines only when a run stops, so the user would not hear of them.

### Targets

- `plugin/commands/branch-start-user-review-fix-autonomous.md`
- `plugin/instructions/user_review_fix_plan_writing_instructions_autonomous.md`

**Work:**

- [ ] The command: in `## Context`, everything up to the end of the documentation phase but the interactive tests is the flow host's, and the closing steps after it are the session's. In step 6, what each `next:` value means and which open entries send the session back to step 5. In `## Retaining improvement observations`, the session notes nothing about the documentation phase.
- [ ] The session's part: its title and `## The session's part` say how far the flow host goes.
- [ ] The same section, step 3: on `action: done` with a `next:` line later than `R4`, show the user, word for word, each `note:` line of this session's calls that says a survey, a document, a commit or a push of the documentation phase failed, was refused or was skipped. Then go straight on, with no pause and no question.

**Verification:**

- `git grep -nE "passed gates|after the gates|RG" --` over both files: each hit agrees with the hand-over after `R5d`, or speaks of the gates themselves.
- The first command, the values the two files hand to each other, `<fix_plan_path>` and `<fix_finding_dir>`, and the no-approval rule are unchanged.
- A session that reads the two files from the start knows, for every ledger entry that can be the first open one, whether to run the flow host or its own part.
