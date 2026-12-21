# Review plan meta-review — iteration 1

## Should Fix
1. **The fix leaves three statements about the bundle false once a round's test-fix folders are carried** — refers to review finding #1. File: `harness-runs/skeptic_reviews/feat_user_review_test_fix_loop_driver_skeptic_review/finding_1.md`.
   The fix rewords only the restore header's *"The UI-test-plan paths and the user-review fix folder keep the never-overwrites rule in both cases"* and the two `docs/remote-execution.md` sites it names. Three more statements describe the same set and become false:
   - `cli/templates/scripts/lib/harness-run-lib.sh`, the bundle-format header's planning list, which ends at `user_review_fix_plan_point_reviews/<branch>_fix_plan`.
   - The same header's **THE PLANNING PATHS ARE A MIRROR** paragraph: *"The user-review fix folder is the one per-unit review folder carried: the fix driver counts an unfinished fix's failed reviews from its files."*
   - `docs/remote-execution.md` → **Central state.**: *"The UI-test-plan paths and the fix-review folder keep the never-overwrites rule in both cases."*

   They are a code comment and a descriptive sentence, and no step fails because of them. That keeps this out of Must Fix.
   **Fix:** In `finding_1.md`'s **Fix.**, add sub-steps for all three:
   - add `test_fix_point_reviews/<branch>_review_<n>_round_<j>` to the header's planning list;
   - reword the mirror paragraph so it names both folders;
   - in **Central state.**, name *"the fix-review folder and a round's test-fix review folders"*.

   Keep the byte-for-byte copy to `scripts/lib/harness-run-lib.sh` as the last library step.

## Nice to Have
1. **"so it runs only that file" reads as a limit on the unit's test runs** — refers to review finding #1. File: `harness-runs/skeptic_reviews/feat_user_review_test_fix_loop_driver_skeptic_review/finding_1.md`.
   The test sub-step ends: *"This fix edits that test file, so it runs only that file, `npm test --workspace cli -- test/outer-loop-scripts.test.mjs`."* The fix's changed paths select several tree guards. `cli/templates/scripts/**` selects `test/watcher-main-anchor.test.mjs` and `test/agent-return-schemas.test.mjs`, `cli/templates/scripts/**/*.sh` selects `test/shipped-scripts-mktemp.test.mjs`, `cli/test/**/*.mjs` selects `test/main-anchor-isolation.test.mjs`, and `**/*.md` selects `test/no-container-home-paths.test.mjs`. `unit_loop_core.md` → `## The test-run rule` point 4 already says that a sentence like this does not cancel point 7, so the guards still run and nothing fails. The fixture `sample_code_review/finding_1.md` uses the same wording.
   **Fix:** In `finding_1.md`, write *"so it runs that file, `npm test --workspace cli -- test/outer-loop-scripts.test.mjs`, and the tree guards its change selects"*.
