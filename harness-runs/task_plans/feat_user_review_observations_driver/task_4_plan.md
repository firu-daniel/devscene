### Task 4 — Skip the round's observations step when `R5o` is resolved, and report the driver's observations in the Done summary

**Goal:** An engine session of a user-review round that finds `R5o` resolved writes no observations, goes on at the clarification digest, and still reports in its Done summary the observations the run driver logged for the round, leaving the bullet out when there were none. A park the driver's new graph raises is never appended to a dispatch.

**Depends on:** Task 1, whose graph's flow is `user_review_improvement_observations`. A park the driver raises at one of that graph's nodes carries `Raised by: user_review_improvement_observations <node>`.

**The rules this task writes, for the engine session.**

- With `R5o` resolved, the session runs none of Override I — no retaining, no write, no commit, no flip — except its D.2 bullet, by the rule below. With `R5o` open, or with `execution.scriptDrivenPlanning` off, Override I applies as it does today.
- The bullet's `<N>` for a session that skipped Override I is what the driver logged in this round's drives: the number of lines opening `## ` in `<state_dir>/improvement_observations/<branch>.md` as `HEAD` holds it, less that number in the same file as the round's ledger commit holds it. The round's ledger commit is the newest commit whose subject is `chore: Add flow-progress ledger for <branch>`, read from `git log --format='%h %s'` newest first, as **The D.2 statistics bullet.** reads it. A commit that does not hold the file counts 0. Read each version with `git show <commit>:<state_dir>/improvement_observations/<branch>.md`. Leave the bullet out when `<N>` is 0 or less. The rule holds because the driver leaves every earlier block as it was and only appends.

**Where this task stops.** The observations module's own text is Task 3's, the canonical ledger document's §1.3 and §1.5 are Task 5's. The supervised and semi-autonomous user-review flows are not edited. This file's reader is the engine session; the agent-file rule binds it: carry only what that session does differently, as direct instructions.

### Targets

- `plugin/instructions/user_review_fixes_instructions_autonomous.md`
- `plugin/instructions/user_review_fix_plan_writing_instructions_autonomous.md`
- `plugin/commands/branch-start-user-review-fix-autonomous.md`

**Work:**

- [ ] **Override I's opening.** Before *"At **Phase D**, after the statistics step"*, add, in the form `plugin/instructions/plan_orchestration_instructions_autonomous.md` → `## Override I — improvement observations intake (autonomous fork only)` opens with: *"**Skip this override whole when the ledger's `R5o` is already resolved**, except its **D.2 Done summary.** rule: go on to Override J. With `R5o` open, everything below applies."*
- [ ] **Override I's **D.2 Done summary.**.** Keep its first sentence. Add the second arm stated above, for a session that skipped this override, worded as direct instructions with the `git log` and `git show` reads spelled out and every placeholder resolved by this fork's `## Resolved values`.
- [ ] **The two origin lists.** In this fork's **On resume** paragraph, *"`Raised by: user_review_run_gates` or `Raised by: user_review_branch_statistics`"* becomes *"`Raised by: user_review_run_gates`, `Raised by: user_review_branch_statistics` or `Raised by: user_review_improvement_observations`"*. In `user_review_fix_plan_writing_instructions_autonomous.md`, *"`user_review_run_gates` or `user_review_branch_statistics` origin"* becomes *"`user_review_run_gates`, `user_review_branch_statistics` or `user_review_improvement_observations` origin"*.
- [ ] **The command's `## Retaining improvement observations — read before step 1`.** Open it as `plugin/commands/branch-start-plan-autonomous.md` → the section of the same name opens: first read the checkout's flow-progress ledger, `<state_dir>/flow_progress/<branch>_progress.md`, with `<branch>` from a bare `git branch --show-current`; where its `R5o` entry is resolved, read neither passage, retain nothing, and go to step 1; in every other case, a missing ledger included, the rest of the section applies.

**Verification:**

- `git grep -n "user_review_improvement_observations" -- plugin/instructions/user_review_fixes_instructions_autonomous.md plugin/instructions/user_review_fix_plan_writing_instructions_autonomous.md` prints one line per file.
- `git grep -n "Skip this override whole when the ledger's .R5o." -- plugin/instructions/user_review_fixes_instructions_autonomous.md` prints one line, in `## Override I`.
- The D.2 rule names `chore: Add flow-progress ledger for <branch>` byte for byte as **The D.2 statistics bullet.** names it.
- `git diff` of the three files changes no heading line.
