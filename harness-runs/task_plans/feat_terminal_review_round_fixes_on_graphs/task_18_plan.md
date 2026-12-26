### Task 18 — Send the round's command on after the fixes

**Goal:** The command and the session's part hand the session from the flow host to the rest of the round after `R3`, with the paths it needs and no question in between.

**Depends on:** Task 17: `user_review_fixes_instructions_autonomous.md` starts at the first open entry after `R3`, takes `<fix_plan_path>` and `<fix_finding_dir>` from its caller, and returns to the command when `R3` or an earlier entry is open.

**What the session sees.** `flow-walker.sh run --engine user_review` now also prints the implementers and reviewers of the fixes. `action: done` comes once `R3` is ticked, with `next:` naming the first open entry after it, or with no `next:` line when the round is finished. `plugin/instructions/terminal_walk.md` already covers every action and needs no change.

### Targets

- `plugin/commands/branch-start-user-review-fix-autonomous.md`
- `plugin/instructions/user_review_fix_plan_writing_instructions_autonomous.md`

**Work:**

- [ ] The command, `## Context` and step 6: everything up to the implemented fixes is the flow host's; the UI-test plan update and what follows are the session's to orchestrate. Step 6 is the rest of the round, from the entry `next:` named, and goes back to step 5 where the fork returns because `R3` or an earlier entry is open.
- [ ] The command, the section on retaining observations: it is read before the rest of the round starts, and binds from the `next:` line on. The two passages it names stay. Rename its heading to match, after a `git grep` for the old text over `plugin`, `docs` and `cli/test`; Task 21 updates `docs/instruction-files.md`.
- [ ] The session's part: its title, its opening sentence and step 3 say *up to the implemented fixes*. How `<fix_plan_path>` and `<fix_finding_dir>` are resolved from the ledger's first line, and the rule that there is no gate and no pause, stay.
- [ ] The two rules under it, that a return is the flow host's to read and that nothing is added to a prompt, stay: they now also bind the fixes.

**Verification:**

- Reading the command from step 1 to its end for four rounds reaches a next step every time: a fresh one, one resumed inside the fixes, one resumed after them, and one with nothing to fix.
- The clause that resolves `<MAIN_REPO>` is byte-identical in both files.
- The file name `user_review_fix_plan_writing_instructions_autonomous.md` stays, since other files cite it.
