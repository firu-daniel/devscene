# Architecture review — round 1

verdict: PASS
review_mode: full

## Should Fix

1. **`task_3_plan.md`, `task_4_plan.md`, `task_5_plan.md`, `task_16_plan.md` — a Verification bullet restates the tree-guard run.** Each still carries *"The tree guards whose `covers` in `devscene.config.json` → `treeGuards` match … pass, each through `npm test --workspace cli -- <its test value>`"*. `plugin/instructions/unit_loop_core.md` → `## The test-run rule` point 4 keeps guards the task neither creates nor edits out of a plan, because point 7 already makes the unit run them. Not a Must Fix: no guard is named, and following the bullet runs only what point 7 requires, so no wrong result follows.
   **Fix:** delete the bullet from the four files.

2. **`task_14_plan.md` — the README's run-driver paragraph is not among the edits.** `devscene-flow-host/README.md` → **The run driver.** says of `row_ran` *"which it hands the UI-test plan and round Run gates rows"*. Task 11 hands it to the digest row too, and the sentence already omits the round statistics and observations rows. No derivation entry of the scope register reaches it. Descriptive text only.
   **Fix:** add the sentence to Task 14's lists and name every row that is handed `row_ran`.

## Nice to Have

1. **`task_7_plan.md` — the goal says no digest stays *"modified or staged"*, but the Work unstages only a digest `HEAD` does not hold.** After `not_written`, a tracked digest that a killed commit left staged gets its bytes back on disk while the index keeps the older blocks. This does not park the round, so it replaces round 0's Should Fix 2: `records/git_tracked.py` → `modified_tracked_files` leaves out the paths `stored_as_committed` answers, those whose content on disk is `HEAD`'s. Confirmed only by reading those functions; not executed.
   **Fix:** unstage the digest in both cases, or narrow the goal sentence to a digest left modified, or staged as a new file.
