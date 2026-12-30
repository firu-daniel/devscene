### Task 19 — Cut the session's instructions down to its own part

**Goal:** Leave the session of a typed user-review round only what it has to do itself: start the flow host, start the agents it names, pass on what they return, put its questions to the user, and show the user the end.

**Depends on:** Task 9, after which the calls drive the round to its end and print neither `next:` nor `findings:`.

**Where this task stops.** The fixes fork, `plugin/instructions/user_review_fixes_instructions_autonomous.md`, stays on disk without a reader until Task 22 deletes it with its entries in registered lists.

### Targets

- `plugin/commands/branch-start-user-review-fix-autonomous.md`
- `plugin/instructions/user_review_fix_plan_writing_instructions_autonomous.md`
- `plugin/instructions/terminal_walk.md`

**Work:**

- [ ] The command: remove step 6 and everything only it used: `$APP_ROOT` and the bindings in step 1, the `<app_dir>` row, the sentence on `<fix_plan_path>` and `<fix_finding_dir>`, and the second bullet of `## Context`. The run ends in step 5. `## Context` says that the whole round is the flow host's and that the session does none of its work. Keep the `<n>` sentence only if a remaining step uses it, and drop from `## Resolved values` every token no remaining line uses. The hard boundary stays.
- [ ] `## The session's part` of the instruction file: remove step 3 and what sends the session there. The flow host takes every step of the round. In the step on `action: done`, take the round `<n>` from the first line of `<state_dir>/flow_progress/<branch>_progress.md`, which step 3 said until now.
- [ ] In the same step, the user is told what they are told today, but for the session's report file: item 4 goes, because the session assumes nothing in these fixes any more and every question reaches the user. Among the `note:` lines to show, the bullet on the improvement observations keeps notes that were not taken over, which can be an earlier session's.
- [ ] `terminal_walk.md`: `action: done` means that the run is over. Remove `next:`, `findings:` and the bounds that hold only after a `next:` line. After it, the session edits, commits and pushes nothing. The task run and the docs catalog run, which cite this file, print neither line today.
- [ ] State each rule once, as a direct instruction, and give no reason a session does not act on.

**Verification:**

- `git grep -nE "next: R4|findings:|session_report|user_review_fixes_instructions_autonomous" -- plugin/commands plugin/instructions/user_review_fix_plan_writing_instructions_autonomous.md plugin/instructions/terminal_walk.md` prints nothing.
- Every `<…>` token declared in the two files' `## Resolved values` is used in their bodies, and every token used is declared or resolved where it appears.
- `plugin/commands/branch-start-plan-autonomous.md`, `plugin/instructions/task_plan_writing_instructions_autonomous.md` and `plugin/instructions/docs_orchestration_instructions_autonomous.md` rely on no sentence this task removes from `terminal_walk.md`.
