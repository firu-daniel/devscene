# Review plan meta-review — iteration 0

## Must Fix
1. **The fix for the job checkout lets an environment variable and a flag decide that the main checkout may be wiped** — refers to review finding #1. File: `harness-runs/skeptic_reviews/feat_user_review_fix_loop_driver_skeptic_review/finding_1.md`.
   Step 1 of the fix says: "Refuse `--job` through `refuse` unless `HARNESS_JOB_MODE` is `1`." After that, `HR_TARGET_KIND` `main` is restored like a clone: tracked edits are reverted and untracked files are removed. `restore-run-copy.sh` runs unsandboxed. `harness-runs/lessons.md` → `## Trust checks` says: "An unsandboxed script takes its mode and the path of every trust input from a record the session cannot write, such as the run registry, and never from the argument's shape or an environment variable." Step 1 takes the mode from exactly those two. Step 4 then pins it with a test ("`--job` with `HARNESS_JOB_MODE=1` restores the dirty main checkout"). The finding quotes another lesson from that ledger but does not mention this one.
   The repository already has the other pattern: `cli/templates/scripts/launch-sandboxed-gates.sh` check 6 tells job mode from local mode by the run registry, never by the variable. The job writes such a record before it launches: `cli/templates/scripts/autonomous-watcher.sh` → `run_job` sets the branch's `worktree` to the main checkout and its `status` to `running`.
   The defect itself is real. The review's probe was run again and gave the result the finding states. Only the fix needs to change. The effect on a local main checkout was confirmed by reading the script and the proposed steps, not by building the fix.
   **Class:** Wrong build
   **Failure:** If the implementer follows step 1 of finding 1, then `HARNESS_JOB_MODE=1 bash scripts/restore-run-copy.sh --job <main checkout>` on a person's machine reverts their uncommitted tracked edits and deletes their untracked files, with no run registry record of a job there.
   **Fix:** In `finding_1.md`, change step 1 so that the script accepts the main checkout only on evidence from the main checkout's run registry:
   - Read the branch with `hr_wrapper_branch_var`, and its record with `hr_registry_peek` over `hr_state_path "$main" autonomous_logs/registry.json`.
   - Go on only when that record is live and its `worktree` resolves to the main checkout. Refuse an absent or unreadable registry, an absent record, and a record naming another directory, with nothing written.
   - Do not rely on `hr_registry_foreign_copy_var` alone: it answers 0 for an absent registry and for one with no live run, which is a person's idle checkout.
   - `--job` may stay as the fix row's request, so that a task run behaves as today, but neither it nor `HARNESS_JOB_MODE` may be what permits the restore.

   Change the header text in step 1, the `cli/test/restore-run-copy.test.mjs` cases in step 4 and the `docs/watcher.md` text in step 5 to match. The test cases must include: a live record naming the main checkout restores it; `--job` with `HARNESS_JOB_MODE=1` and no such record is refused and changes nothing.

## Should Fix
1. **The index gives no explicit clean pass for the `plugin` layer** — refers to "Structure". File: `harness-runs/skeptic_reviews/feat_user_review_fix_loop_driver_skeptic_review.md`.
   The diff changes ten files under `plugin/`, and no finding concerns them. The Context says only that the review covered "the plugin text", without saying which rules of `.claude/context/plugin.md` were checked or that they passed.
   **Fix:** Add one sentence to the Context naming the `plugin` rules checked (for example minimal prose, wire literals carried byte for byte, and fork and core ownership) and their result.
