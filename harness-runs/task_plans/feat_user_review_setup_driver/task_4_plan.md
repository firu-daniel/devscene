### Task 4 — Let the engine session continue a round the run driver started

**Goal:** Make the user-review engine command begin at fix planning, repeating none of the start, when its launch prompt says the run driver started the round.

**Depends on:** Task 2, which edits `plugin/instructions/autonomous_pause_and_ledger.md` first, and Task 3, which edits `plugin/commands/branch-start-user-review-fix-autonomous.md` first.

**The contract with the watcher.** When the driver hands a round off, the launch prompt carries a clause that opens with the exact literal `THE RUN DRIVER STARTED THIS ROUND`. Task 12 writes that clause and tests that the command file holds the same literal. By then the driver has confirmed the review file, written and committed the round's ledger, screened every input file, marked `R0` `[x]` and found no modified tracked file. A prompt without the literal means the session starts the round itself, as today: from a terminal, with the setting off, or when the driver could not run.

### Targets

- `plugin/commands/branch-start-user-review-fix-autonomous.md`
- `plugin/instructions/autonomous_pause_and_ledger.md`
- `plugin/instructions/user_review_fix_plan_writing_instructions_autonomous.md`
- `plugin/instructions/improvement_observations_instructions.md`

**Work:**

- [ ] The command: where the launch prompt carries `THE RUN DRIVER STARTED THIS ROUND`, skip step 4, the prompt-injection screen and step 5, and go from step 3 to step 6. Steps 1 to 3 run either way. Without the literal, every step runs as today.
- [ ] `autonomous_pause_and_ledger.md` §1.4: on a round the driver started, the ledger is already this round's, so the fix-plan fork reads it and creates, re-seeds and screens nothing. Let the rule that flips an open `P0` after a passed screen cover `R0` too, because a driver stopped between the ledger and the screen leaves `R0` `[ ]` for a later launch without the driver. In §1.5, the driver writes `R0` when it started the round.
- [ ] `user_review_fix_plan_writing_instructions_autonomous.md` → `## Override 4`: cite §1.4 for that case instead of restating it, and let the `R0` bullet flip an `R0` found `[ ]` to `[x]`.
- [ ] `improvement_observations_instructions.md` → `## The script-driven path — what the run driver writes`: on a user-review round the driver started, its sections have the same heading and no closing label follows them. The session leaves them as they are, writes under its own round label, and adds no entry for an occurrence a driver section already reports.

**Verification:**

- `git grep -n "THE RUN DRIVER STARTED THIS ROUND" -- plugin` finds the literal in the command file.
- Walk the command with and without the literal: with it, nothing checks the review file, screens, creates a ledger or checks the tree; without it, every start step still runs.
- The tree guards these files select pass.
