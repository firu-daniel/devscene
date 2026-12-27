### Task 15 — Send the round's command on after the update

**Goal:** The command and the session's part hand the session from the flow host to the rest of the round after `RU`, with the paths it needs and no question in between.

**Depends on:** Task 14: `user_review_fixes_instructions_autonomous.md` starts at the first open entry after `RU`, takes `<fix_plan_path>` and `<fix_finding_dir>` from its caller, and returns to the command when `RU` or an earlier entry is open.

**What the session sees.** `flow-walker.sh run --engine user_review` now also prints the writer of the UI-test plan update. `action: done` comes once `RU` is resolved, with `next:` naming the first open entry after it, or with no `next:` line when the round is finished. `plugin/instructions/terminal_walk.md` already covers every action and needs no change.

### Targets

- `plugin/commands/branch-start-user-review-fix-autonomous.md`
- `plugin/instructions/user_review_fix_plan_writing_instructions_autonomous.md`

**Work:**

- [ ] The command, `## Context`: everything up to the updated UI-test plan is the flow host's. The interactive tests and everything after them are the session's to orchestrate.
- [ ] The command, step 6: go back to step 5 where the fork returns because `RU` or an earlier entry is open.
- [ ] The session's part: its title, its opening sentence and the description of the flow host's extent say *up to the updated UI-test plan*. How `<fix_plan_path>` and `<fix_finding_dir>` are resolved, and the rule that there is no gate and no pause, stay.

**Verification:**

- Reading the command from step 1 to its end reaches a next step every time for a fresh round, one resumed inside the update, one resumed after it, one with the interactive-test phase off, and one whose tests a headless run marked skipped.
- The clause that resolves `<MAIN_REPO>` is byte-identical in both files.
- `git grep -nE "implemented fixes|\bR3\b" --` over both files has no hit that still names the old hand-over.
