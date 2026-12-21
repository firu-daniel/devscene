# Review plan meta-review — iteration 0

## Must Fix
1. **The fix carries nothing for a branch whose name holds a `/`, including the fix's own test branch** — refers to review finding #1. File: `harness-runs/skeptic_reviews/feat_user_review_test_fix_loop_driver_skeptic_review/finding_1.md`.
   The defect the finding reports is real. Its claims hold:
   - `hr_remote_planning_paths` ends at `user_review_fix_plan_point_reviews/${branch}_fix_plan` and names no `test_fix_point_reviews/` path.
   - `hr_remote_bundle_write` and `hr_remote_bundle_restore` carry only that set.
   - `cmp` of the two library copies shows no difference.

   The fix as written does not work for a branch name that holds a `/`. `records/test_fix_plans.py` → `test_fix_findings_root` builds the folder as `PurePosixPath(state_dir, TEST_FIX_POINT_REVIEWS_DIRECTORY, f"{branch}_{gate_key}_round_{j}")`. For branch `feat/x` that is the nested folder `test_fix_point_reviews/feat/x_review_1_round_2/`. The fix's steps then go wrong:
   - The write step takes `name=${dir##*/}`, which is only the last segment, `x_review_1_round_2`.
   - `hr_remote_round_review_dir "$branch" "$name"` strips `${branch}_review_`, finds no match, and returns 1.
   - The restore step takes `name=${name%%/*}`, which is the first segment, `feat`, and rejects it too.
   - `rel="test_fix_point_reviews/$name"` would also drop the branch's leading segments.

   `cli/test/outer-loop-scripts.test.mjs` sets `const REMOTE_BRANCH = 'feat/x';`. So the case the fix asks for plants `${REMOTE_BRANCH}_review_1_round_2/item_1/review_0.md` and asserts that it is carried, and the fix's own implementation fails that assertion. The harness supports slash branches: the sanitized log name replaces `/` with `-`, and the sample fixtures use `feat/recent_searches_panel`.

   **Probe:** `bash scripts/scratch-run.sh harness-runs/scratch/round_dir_probe.py` ran the fix's predicate and both loop bodies, verbatim, over a planted `test_fix_point_reviews/<branch>_review_1_round_2/item_1/`. It printed:
   - `feat/x -> rejected name=x_review_1_round_2 | restore-rejected name=feat`
   - `feat_x -> carried test_fix_point_reviews/feat_x_review_1_round_2 | restore-inset`
   **Class:** Wrong build
   **Failure:** If the implementer follows `finding_1.md`'s sub-steps, then for branch `feat/x` `hr_remote_bundle_write` puts no `planning/test_fix_point_reviews/` file in the bundle. The new case's assertion that the bundle's `planning/` files are exactly `planning/test_fix_point_reviews/feat/x_review_1_round_2/item_1/review_0.md` then fails, and a slash-named branch still restarts its review count in the next job.
   **Fix:** In `finding_1.md`, rewrite the predicate and both loop sub-steps to work on the path relative to `test_fix_point_reviews/`, never on a single path segment:
   - Have `hr_remote_round_review_dir <branch> <rel_under_dir>` take the whole remainder after `test_fix_point_reviews/`. For the write step, that is the glob match with `$base/test_fix_point_reviews/` stripped. For the restore step, it is `rel` with `test_fix_point_reviews/` and everything from the first `/item_` (or the first `/` after the `${branch}_review_<n>_round_<j>` prefix) stripped. Have it test that remainder against `${branch}_review_<n>_round_<j>`.
   - Set `rel="test_fix_point_reviews/${branch}_review_<n>_round_<j>"` from the matched remainder.
   - Keep the case on `REMOTE_BRANCH = 'feat/x'`, so the slash is what it exercises. Add one more not-carried plant, `${STATE_DIR}/test_fix_point_reviews/feat/y_review_1_round_1/item_1/review_0.md`, for another branch that shares the leading segment.

2. **The index shows no check or clean-pass rationale for the plugin layer the diff touches** — refers to "Structure". File: `harness-runs/skeptic_reviews/feat_user_review_test_fix_loop_driver_skeptic_review.md`.
   The diff edits two files under the `plugin` layer's path:
   - `plugin/docs/AUTONOMOUS_FLOW.md`, the unattended hands-on-review entry point row;
   - `plugin/instructions/user_review_fixes_instructions_autonomous.md` → `## Per-run statistics / Done summary`, which adds *"and from the lines opening `**Assumption:** ` in the files under `<test_fix_findings_dir>` of every gate round of this round's `<gate_key>`"*.

   The Context lists *"The plugin, CLI, schema and `docs/` text"* only under what the diff covers. **Checked and found sound** names host items only, and no finding carries a `plugin` tag. So no check drawn from `.claude/context/plugin.md` appears, for example:
   - that every `<…>` the fork adds resolves from its core's `## Setup`;
   - that the flow document's row stays true.

   I read the two hunks. `<test_fix_findings_dir>` and `<gate_key>` both resolve from `plugin/instructions/user_review_fixes_instructions_core.md` → `## Setup` step 2's table. So a clean-pass line is all the review owes.
   **Class:** Wrong build
   **Failure:** If the orchestrator closes Phase C2 on this skeptic review, then the branch's `plugin`-layer edits to `plugin/instructions/user_review_fixes_instructions_autonomous.md` and `plugin/docs/AUTONOMOUS_FLOW.md` leave the review with no finding and no clean-pass rationale drawn from `.claude/context/plugin.md`.
   **Fix:** In the index's `## Context` → **Checked and found sound**, add a **Plugin text.** bullet. It should state the `.claude/context/plugin.md` checks applied to the two plugin files and their result: for example, the new `<test_fix_findings_dir>` / `<gate_key>` placeholders resolve from `user_review_fixes_instructions_core.md` → `## Setup`, and the `AUTONOMOUS_FLOW.md` row matches what `user_review_run_gates.graph.json` now drives. If a check fails, raise it as a new `finding_<N>.md` with its own readiness entry and index pointer instead.
