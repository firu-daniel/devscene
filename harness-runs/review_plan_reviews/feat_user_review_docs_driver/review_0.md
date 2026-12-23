# Review plan meta-review — iteration 0

## Should Fix

1. **The index says no implementer recorded an assumption, but three task files carry four** — refers to the Context of `harness-runs/code_reviews/feat_user_review_docs_driver_code_review.md`, "No implementer recorded an assumption".
   The implementation commits of Tasks 14, 17 and 21 added `- **Assumption:**` lines under `**Deviations from plan:**` in `harness-runs/task_plans/feat_user_review_docs_driver/task_14_plan.md` (one), `task_17_plan.md` (two) and `task_21_plan.md` (one). `plugin/agents/branch-reviewer.md` has the reviewer judge each against the diff, and the index says there were none to judge.
   This is not a Must Fix, because no finding was missed. Read against the diff, with no test run, each one holds and is low-stakes:
   - Task 14: `RG` is `[x]` unless `gates_open=True`. `devscene-flow-host/tests/review_docs_drive_run.py` has `gates_open: bool = False`.
   - Task 17: the undelivered-answer cases resume in the same run copy only. Both cases call `_restart(run, "same-copy")`.
   - Task 17: a register left modified lands in the first document's commit. `test_a_file_of_the_docs_step_left_modified_does_not_park_while_r5d_is_open` sets `carried` to the register for that case.
   - Task 21: `docs/instruction-files.md` names a `scripts/flows/` copy of the new graph that the tree does not have yet. The story index leaves the self-adopted copies to the re-render after the merge.
   **Fix:** in the index's Context, replace "No implementer recorded an assumption" with a statement that Tasks 14, 17 and 21 recorded four assumptions and that each holds against the diff. No finding file and no readiness entry changes.
