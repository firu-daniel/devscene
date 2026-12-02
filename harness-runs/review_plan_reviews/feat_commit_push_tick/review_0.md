# Review plan meta-review — iteration 0

## Must Fix
1. **The `plugin` layer was touched and the review shows no check drawn from `.claude/context/plugin.md`** — refers to "Structure" (a missed check). The file to change is the index `harness-runs/code_reviews/feat_commit_push_tick_code_review.md`, plus a new `harness-runs/code_reviews/feat_commit_push_tick_code_review/finding_6.md`.
   The diff touches eight files under `plugin/`: `plugin/docs/AUTONOMOUS_FLOW.md` and seven instruction documents, among them `autonomous_pause_and_ledger.md`, `task_plan_writing_instructions_autonomous.md`, `plan_orchestration_instructions_autonomous.md` and `unit_loop_core.md`. The index mentions this layer once, as the Context bullet "**Plugin prose:** the ledger module, the unit loop, the planning fork and the orchestration fork (Tasks 5–7)". No finding is tagged `plugin`, and the review gives no clean-pass rationale drawn from that layer's conventions document. The Pass 0 "new-exported-symbol caller check" is a sweep, not a `plugin.md` check.
   `plugin.md` → `## Verifying a change in this layer` requires a wire change to be verified by the grep that re-derives its readers. This branch changes a wire the plugin corpus quotes: the front-end return of `commit-on-branch.sh`. `fe_return` in `cli/templates/scripts/commit-on-branch.sh` now prints six lines: `commit_sha:`, `subject:`, `files_committed:`, `plan_flipped:`, the new `ledger_flipped:` and `pushed:`. Two cores the diff did not touch still say "The commit call prints 5 lines (incl. `pushed:`) … Read that, do not re-verify." Those cores are `plugin/instructions/plan_orchestration_instructions_core.md` and `plugin/instructions/user_review_fixes_instructions_core.md`, at the bullet opening "The commit call prints 5 lines". `origin/dev` carries the same sentence, which was true there with five lines. Running that reader sweep finds this, and the review did not run it.
   _Confirmed by reading `fe_return` and the THE RETURN header in `cli/templates/scripts/commit-on-branch.sh`, and by grepping `plugin/` for `ledger_flipped` and `5 lines`. No probe was run._
   **Class:** Wrong build
   **Failure:** If the fix loop (substitution row `C`) walks this readiness list, then no unit touches `plugin/`, and both `plan_orchestration_instructions_core.md` and `user_review_fixes_instructions_core.md` still say the commit call prints 5 lines, though `fe_return` prints 6.
   **Fix:** In the index, add a plugin-layer check drawn from `.claude/context/plugin.md`: the wire-reader sweep over every literal this branch adds or changes that `plugin/` quotes (`ledger_flipped:`, the five `pushed:` values, exit 4, `--flip`, `--require-work`, `--hold-workflows`). Record the result.
   - For the stale line count, add `finding_6.md` with its site anchors: the two cores above, at the bullet "The commit call prints 5 lines (incl. `pushed:`)". The fix is "6 lines (incl. `ledger_flipped:` and `pushed:`)", or a wording that names no count. Grade it by `finding_grades.md`. A stale count is most likely Should Fix or Nice to Have.
   - Add its index pointer under the matching section and its readiness entry tagged `_(layer: plugin)_`.
   - Add one Context sentence stating the plugin sweep's result, so the layer has an explicit clean-pass rationale for everything else in the sweep.

## Should Fix

## Nice to Have
