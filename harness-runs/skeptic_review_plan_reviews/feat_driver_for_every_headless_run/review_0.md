# Review plan meta-review — iteration 0

## Should Fix

1. **One result in the failure sentence is not caused by the deletion** — refers to review finding #1. File: `harness-runs/skeptic_reviews/feat_driver_for_every_headless_run_skeptic_review/finding_1.md`.
   The `**Failure:**` line names scripts written by 0.7.2 and ends "and the configured `endOfRunChecks` are not applied"; the third bullet of the body repeats it. Release 0.7.2 has no `endOfRunChecks`: at its version-bump commit `a98e78dcd` the key is in neither the schema nor `cli/templates/scripts/`, and the schema gained it later, in `b207eb2a` (2026-12-20). Scripts of that release never apply those checks, with or without the removed setting.
   The rest of the sentence holds, so the Must Fix grade stands. At `a98e78dcd`, `hr_script_driven_planning` returns `1` for an absent key, and the watcher logs a reason only for statuses `2` and `0`. The proposed edits do not mention `endOfRunChecks`, so they are unaffected. Confirmed by reading that commit, not by a run.
   **Fix:** in `finding_1.md`, end the `**Failure:**` sentence after "with no `planning driver off` line", and delete the bullet that starts "Only the run driver applies `endOfRunChecks`".

2. **The proposed order leaves out the watcher restart** — refers to review finding #1. File: `harness-runs/skeptic_reviews/feat_driver_for_every_headless_run_skeptic_review/finding_1.md`.
   The new text says to upgrade and then delete the key. `docs/cli.md` → `### Updating an adopted repository` says that after an upgrade "a running daemon keeps the code it already loaded". An adopter who deletes the key before restarting the daemon still has the old reader running, which is the failure the finding describes. It is not a Must Fix, because `init --upgrade` itself prints the restart command. Confirmed by reading, not by a run.
   **Fix:** in `finding_1.md`, add the restart to the `docs/config.md` replacement text (edit 2): run `npx devscene init --upgrade`, restart a running watcher with the command that run prints, then delete the key.

3. **Two touched layers have no clean-pass line** — Structure. File: `harness-runs/skeptic_reviews/feat_driver_for_every_headless_run_skeptic_review.md`.
   The diff touches `plugin/docs/AUTONOMOUS_FLOW.md`, `devscene-flow-host/README.md` and `devscene-flow-host/src/devscene_flow_host/host/claude_executor.py`. The index's "What was checked and held" list names neither layer nor any check from its conventions document. Reading those hunks for this meta-review showed no defect, so no finding is missing.
   **Fix:** in the index's Context, add one line for each of the `plugin` and `devscene-flow-host` layers saying what was checked and that it held.
