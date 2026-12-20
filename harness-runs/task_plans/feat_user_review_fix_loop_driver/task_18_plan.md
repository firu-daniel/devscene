### Task 18 — Carry an unfinished fix's review files between GitHub jobs

**Goal:** Put the round's fix review files in the state bundle, so the next job still counts the reviews made before a stop.

Each GitHub job starts from a fresh checkout. What is not committed survives only in the `harness-state` bundle. An unfinished fix's reviews are not committed, because they are committed with the fix, and the driver counts failed reviews from those files. The bundle carries the branch's planning drafts, listed by `hr_remote_planning_paths` in `cli/templates/scripts/lib/harness-run-lib.sh`, but not these files.

The folder is `<state_dir>/user_review_fix_plan_point_reviews/<branch>_fix_plan/`. It also holds the committed files of fixes that landed. A job restore already places a carried file only where the checkout has none, so those stay as the checkout has them.

**Where this task stops.** This repository's own copy of the library, `scripts/lib/harness-run-lib.sh`, is Task 22's.

### Targets

- `cli/templates/scripts/lib/harness-run-lib.sh`
- `cli/test/outer-loop-scripts.test.mjs`

**Work:**

- [ ] `hr_remote_planning_paths`: add `user_review_fix_plan_point_reviews/${branch}_fix_plan` as the tenth path.
- [ ] `hr_remote_bundle_restore`: the new path is not one of the task-plan paths it withholds once the checkout tracks the story index. It is placed under the rule the UI-test-plan paths have. Leave the code's withheld list as it is, and make its comment cover the new path.
- [ ] Correct the header text that counts or lists the planning paths, in `THE REMOTE STATE BUNDLE` and above the function. State the list without a number.
- [ ] `outer-loop-scripts.test.mjs`, beside the existing bundle cases: an uncommitted review file is saved and restored in job mode; a restore keeps a file the checkout already has; it still places the review file when the checkout tracks the story index; a mirror restore places none.

**Verification:**

- `npm test --workspace cli -- test/outer-loop-scripts.test.mjs` passes.
- `grep -n "nine" cli/templates/scripts/lib/harness-run-lib.sh` shows no line about the planning paths.
- The link and `..` checks on a carried path apply to the new one, since it goes through the same loops.
