# Review plan meta-review — iteration 0

## Should Fix
1. **The fix adds a registry field that a fresh launch never clears** — refers to review finding #1, `harness-runs/skeptic_reviews/fix_driver_unpushed_commits_skeptic_review/finding_1.md`.
   The fix writes `driver_stop_kind` only in `planning_driver_run`. A run can end `completed` after a driver stop: `stopped: stop` over a finished ledger with nothing owed. Its record then keeps the value, and a later fresh launch on the same branch name inherits it. If that launch finds a finished ledger, `planning_driver_ready` answers ready on a stop from the earlier run. `launch_run` and `run_job` in `cli/templates/scripts/autonomous-watcher.sh` clear the comparable per-run fields (`registry_set "$branch" resume_kind ""`), and the finding does not mention either place. This was confirmed by reading; no wrong end state was found, so it is not a Must Fix.
   **Fix:** in `finding_1.md`, add to step 1 that `driver_stop_kind` is cleared beside `resume_kind` in both `launch_run` and `run_job`, and add "Cleared on a fresh launch" to the field's comment in step 3.

2. **The Context gives no clean-pass rationale for the `plugin` layer** — refers to "Structure", `harness-runs/skeptic_reviews/fix_driver_unpushed_commits_skeptic_review.md`.
   The diff changes `plugin/agents/conventions-writer.md` and `plugin/commands/branch-status.md`. The Context names the layer as reviewed, but its "Checked and clean" paragraph states no check drawn from `.claude/context/plugin.md`. Reading the diff showed no defect there: the literal `commits that change a workflow file are not pushed` in `branch-status.md` matches the text `classify_run_exit` writes. No failure sentence can therefore be completed.
   **Fix:** in the index, add one sentence to "Checked and clean" saying that this literal matches its writer in the watcher, and that the reworded rule in `conventions-writer.md` agrees with what a local run and a job now do.
