### 2. A commit-wrapper call killed between the tick and the commit leaves the tick on disk uncommitted

**File:** `cli/templates/scripts/commit-on-branch.sh` — "trap 'rm -rf \"$work\"' EXIT" (with `fe_untick` and the `# THE TICK (header)` block that sets `tick_backup=1` / `ledger_backup=1`)
**Class:** Wrong behaviour
**Failure:** If the wrapper running `commit_task_plan`'s `--artifact task-plan --flip P3` call receives `SIGTERM`, `SIGINT` or `SIGHUP` after `ucl ucl_ledger_tick` and before `hr_commit_paths_var` lands a commit, then the ledger keeps `- [x] P3.` on disk while no commit carries it, and the next drive's `decide_planning_entry` returns `PlanningDone` with the task plan never committed.

**Problem.** In a front-end form (`fe=1`), the wrapper ticks the readiness index (`ucl ucl_tick`) and the flow-progress ledger (`ucl ucl_ledger_tick`) before it calls `hr_commit_paths_var`. It keeps the originals at `$work/plan.orig` and `$work/ledger.orig`. `fail` → `fe_untick` restores both on every refusal and on a failed commit. But the only trap is `trap 'rm -rf "$work"' EXIT`, and nothing handles `INT`, `TERM` or `HUP`. A call killed in that window leaves both ticks on disk and the backups deleted.

`restore-run-copy.sh` deliberately leaves `<stateDir>/` alone, and the ledger and plan index both live there. So the `[x]` survives a resume. For `--flip P3`, the next drive reads `P1`–`P3` resolved and answers planning done with the task plan never committed. That is the "ledger ticked, work not committed" state the task prompt's one-commit rule forbids ("a phase's closing work and its flow-progress ledger tick land in one commit or not at all", the header of `cli/test/commit-on-branch-flip.test.mjs`).

**Fix** (the user's lead):

1. Right after the `work` directory is created, add a signal trap for `INT`, `TERM` and `HUP` beside the existing `EXIT` trap. When it fires, the handler runs `fe_untick` **only while no commit has landed**, then exits with the conventional `128 + <signal number>` status. On that exit the `EXIT` trap still removes `$work`, after the restore has read the backups. "A landed commit is never reverted" (`plugin/instructions/autonomous_pause_and_ledger.md` §1.6) must keep holding:
   - The handler leaves the ticks in place once `HR_COMMIT_NEW` is non-empty.
   - The handler also leaves them in place once the branch has moved from `$old_tip`. `hr_commit_paths_var` (`cli/templates/scripts/lib/harness-run-lib.sh`) swaps the ref through `hr_copy_ref_swap_var` *before* it assigns `HR_COMMIT_NEW=$commit`, so `HR_COMMIT_NEW` alone leaves a window. Read the ref the same way the wrapper read `old_tip` (`main_git rev-parse --verify --quiet "refs/heads/$branch^{commit}"`). If it no longer equals `$old_tip`, treat the commit as landed. If the ref cannot be read, also treat the commit as landed, so the handler never reverts what it cannot rule out.
   - `fe_untick` is already a no-op when neither backup is set, so installing the trap before the tick is harmless.
   - The trap's only new effect is restoring two files the wrapper itself ticked. Keep it bash 3.2-safe and add no `$work` removal of its own.

2. State the signal behaviour in the wrapper's header, in the paragraph `# THE TICK (header)` points at. Say which signals, the "no commit landed" condition, and the exit status. Note that `SIGKILL` cannot be trapped and stays a residual.

3. Add a case to `cli/test/commit-on-branch-flip.test.mjs`, which owns "every refusal … leaves the readiness index, the ledger and `refs/heads/<branch>` byte-identical". The case stops the wrapper between the tick and the commit, signals it, and asserts the following:
   - the exit status is `143` for `TERM`;
   - the ledger and the readiness index are byte-identical to before the call;
   - `refs/heads/<branch>` is unchanged.

   One way to hold the wrapper in that window is a `git` shim placed first on `PATH`. It blocks on the `check-attr` call, which the wrapper makes after the tick and before `hr_commit_paths_var`, and writes a ready marker first. Bash runs a trap only after its foreground child returns, so the test must signal the process group, or let the shim return once signalled. Extend the file's header if its stated coverage changes. Run only this edited test file, through the `cli` layer's single-file command.

4. Copy the edited wrapper byte-for-byte to the self-adopted copy at `scripts/commit-on-branch.sh` (finding layer `general`), as Task 14 did for this branch's other wrapper changes.
