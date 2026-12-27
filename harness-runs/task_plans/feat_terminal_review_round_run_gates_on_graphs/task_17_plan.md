### Task 17 — Send the round's command back to the flow host after the tests

**Goal:** The session of `/devscene:branch-start-user-review-fix-autonomous` goes from the flow host to the interactive tests, back to the flow host for the gates, and on to the rest of the round, without the user typing anything.

**Depends on:**

- Task 6: `action: done` names `R4` when it is open, or the first open entry after `RG`. `action: wait` may come at any call while a gate round runs.
- Task 16: `user_review_fixes_instructions_autonomous.md` runs the interactive tests when `R4` is the entry handed over, and returns to the command once the flip of `R4` is committed. Handed any later entry, it runs Phase D to the end of the round. It returns at once when `RG`, `RU` or an earlier entry is the first open one.

**The model to follow** is `plugin/commands/branch-start-plan-autonomous.md` → `## Steps`, steps 5 and 6. `plugin/instructions/terminal_walk.md` already states the rule for `action: wait` and for a first command issued again; do not repeat either.

### Targets

- `plugin/commands/branch-start-user-review-fix-autonomous.md`
- `plugin/instructions/user_review_fix_plan_writing_instructions_autonomous.md`

**Work:**

- [ ] The command's `## Context`: the flow host does everything up to the passed gates but the interactive tests with their fixes. Those, the documentation phase and the closing steps are the session's to orchestrate.
- [ ] The command's `## Steps`: with `next: R4`, run the interactive tests by the round's instruction file, then go back to the flow host's step at once and issue the first command again: ask the user nothing and start no gate. Where the tests halt with `R4` open, end and do not go back. With any later `next:`, run the rest of the round by the same file to its end. Keep the sentence for the case where that file returns the session because an earlier entry is open, and let it name `RG`.
- [ ] The command's section on retaining observations: the two passages bind the session in the parts it runs itself, the interactive tests and what follows the gates. What it noted of the tests it keeps while the gates run. It notes nothing about the gates.
- [ ] The session's part: its title and lead say that the flow host takes the round up to its passed gates, less the interactive tests. On `action: done` with a `next:` line it resolves the round, `<fix_plan_path>` and `<fix_finding_dir>` as now, each time it ends there, and goes to the command's step for that entry. The rule for a workflow change in the task run's file, to show the change and have the user push it before answering, is owed here too for a test fix whose blocker opens `workflow park point: `.

**Verification:**

- Read as a session would, from each of these starts, the two files and Task 16's lead to one next step: `next: R4`; `next: R5d`; `next: R5s`; no `next:`; the command typed again with `RG` open and with `R5o` open.
- `git grep -nE "updated UI-test plan|after .?RU" -- plugin/commands plugin/instructions/user_review_fix_plan_writing_instructions_autonomous.md` finds no sentence that ends the flow host's part there.
- The heading `## The session's part` and every path placeholder keep their spelling.
