# Architecture review — round 0

verdict: PASS
review_mode: full

## Should Fix

1. **`task_3_plan.md`, `task_4_plan.md`, `task_5_plan.md`, `task_16_plan.md` — a Verification bullet restates the tree-guard run.** Each carries *"The tree guards whose `covers` in `devscene.config.json` → `treeGuards` match … pass, each through `npm test --workspace cli -- <its test value>`"*. `plugin/instructions/unit_loop_core.md` → `## The test-run rule` point 4 keeps guards the task neither creates nor edits out of a plan, because point 7 already makes the unit run them. Not a Must Fix: no guard is named, and following the bullet runs only what point 7 requires, so no wrong result follows.
   **Fix:** delete the bullet from the four files.

2. **`task_7_plan.md` — the put-back of a digest `HEAD` holds does not say it also clears the index.** The task's goal is that *"no digest stays modified or staged"*, but for `not_written` the Work bullet only says *"a digest `HEAD` holds goes back to its bytes at `HEAD`"*. Task 13 plants a kill that leaves the digest staged; if the next drive's `write` then fails, restoring the bytes on disk leaves the older staged blocks in the index, and the file still differs from `HEAD` once `R5c` is ticked. Outside this review's lens, and confirmed only by reading `host/clarification_digest_step.py` → `_put_back_committed`, which writes the file and does not touch the index; not executed.
   **Fix:** have the `leave_clean` path unstage the digest in both cases (`host/docs_files.py` → `unstage`), and add a case with a staged tracked digest and a failed write.

3. **`task_14_plan.md` — the README's run-driver paragraph is not among the edits.** `devscene-flow-host/README.md` → **The run driver.** says of `row_ran` *"which it hands the UI-test plan and round Run gates rows"*. Task 11 hands it to the digest row too, and the sentence already omits the round statistics and observations rows. No derivation entry of the scope register reaches it. Descriptive text only.
   **Fix:** add the sentence to Task 14's lists and name every row that is handed `row_ran`.
