### 1. A later round started without the run driver reads the previous round's ledger, finds `R5o` `[x]`, and retains no observations for the whole round

**File:** `plugin/commands/branch-start-user-review-fix-autonomous.md` (`## Retaining improvement observations — read before step 1`, its new opening paragraph): "Where its `R5o` entry is resolved, read neither passage below, retain nothing, and go to step 1."
**Class:** Wrong behaviour
**Failure:** If the engine session of a round 2 or later started without the run driver (`execution.scriptDrivenPlanning` off, so the launch prompt does not carry `THE RUN DRIVER STARTED THIS ROUND`) follows `## Retaining improvement observations — read before step 1`, then it reads the previous round's ledger, finds `R5o` `[x]`, and retains nothing through the fix plan and the fixes. Override I at Phase D then runs with `R5o` open, because step 6 has re-seeded the ledger by then, and the observations file gets none of the problems the session ran into that round.

**Why it is reachable.** The new paragraph is read **before step 1**, at session start. The round's ledger is not the active round's at that point unless the run driver wrote it:

- `plugin/instructions/autonomous_pause_and_ledger.md` → §1.4, **User-review engine — the fix-plan fork's Setup creates or re-seeds the ledger per round.**: "Compare the existing ledger's header round with the **active round** … **older** header round → **re-seed**". The comparison and re-seed happen in the fix-plan fork's Setup (`plugin/instructions/user_review_fix_plan_writing_instructions_autonomous.md` → "**Create OR re-seed the R-ledger at Setup.**"), which the command reaches only at its step 6.
- So, without the driver, a session starting round `n ≥ 2` reads round `n − 1`'s ledger at `<state_dir>/flow_progress/<branch>_progress.md`. That round finished (its `R5` completion check covers `R5o`, §1.8), so its `R5o` line reads `- [x] R5o.` (`devscene-flow-host/src/devscene_flow_host/host/ledger_templates/user_review.md` → "R5o. Improvement observations resolved"). The new test matches, and the session skips both passages, including **Retained during the run, written at the end.**
- The same document already warns about this case for §1.7: "⚠️ Never skip the round comparison: without it a round-≥2 run reads the previous round's all-`[x]` ledger and §1.7 skips the entire fix cycle, **silently voiding the round**."
- At Phase D the ledger is the re-seeded round-`n` one, with `R5o` `[ ]`. `plugin/instructions/user_review_fixes_instructions_autonomous.md` → `## Override I` therefore runs, but **Retained during the run, written at the end.** says "Never rebuild evidence from memory at Phase D". The session has no notes, so every encountered problem of the round is lost, and only the trip-wires computed from disk are written.

**Why this breaks a stated requirement.** The task prompt's **Done when** reads: "With `execution.scriptDrivenPlanning` off, the engine session runs the round's observations step as it does today." Before this branch the section had no ledger test, so a driverless session always retained its notes.

**Why it is net-new, and where it came from.** The story plan's scope register row 55 says this opening was copied from `plugin/commands/branch-start-plan-autonomous.md`'s task-run form ("Task 4 copies its opening"). On a task run that form is safe, because the task ledger belongs to one run of the branch and is never left over from an earlier run. The user-review ledger lives on across rounds, so the copy loses the round comparison. Neither committed review raised this: the code review's two findings are prose fixes in `docs/watcher.md` and `devscene-flow-host/README.md`, and the architecture review has no findings.

**Proof, confirmed by reading only.** No session was run. I read the command's `## Steps` (steps 3, 6 and **A round the run driver started — after step 3.**), §1.3 and §1.4 of `plugin/instructions/autonomous_pause_and_ledger.md`, the fix-plan fork's Setup paragraph, `## Override I` in the fixes fork, and the user-review ledger template.

**Fix.** In `plugin/commands/branch-start-user-review-fix-autonomous.md` → `## Retaining improvement observations — read before step 1`, replace the opening paragraph

> First read this checkout's flow-progress ledger, `<state_dir>/flow_progress/<branch>_progress.md`, with `<branch>` from a bare `git branch --show-current`. Where its `R5o` entry is resolved, read neither passage below, retain nothing, and go to step 1. In every other case, a missing ledger included, the rest of this section applies.

with

> Where the launch prompt carries `THE RUN DRIVER STARTED THIS ROUND`, first read this checkout's flow-progress ledger, `<state_dir>/flow_progress/<branch>_progress.md`, with `<branch>` from a bare `git branch --show-current`; where its `R5o` entry is resolved, read neither passage below, retain nothing, and go to step 1. In every other case, a missing ledger included, the rest of this section applies.

This is correct because only a driver-started round has the active round's ledger at session start (§1.3, **A round the run driver started**: "the ledger is already the active round's"). A driverless session that resumes after its own round flipped `R5o` still retains notes, but Override I's own `R5o` skip then writes nothing, so its output is the same.

This is a prose edit to a plugin command, so the change selects the tree guards whose `covers` globs match `plugin/**/*.md` (`devscene.config.json` → `treeGuards`). Run each one the unit loop's test-run rule selects through the single-file command `npm test --workspace cli -- test/<name>.test.mjs`, and no other test.
