# Review plan meta-review — iteration 0

## Should Fix
1. **The index gives no clean-pass rationale for the `plugin` and `cli` layers** — refers to "Structure" (missed checks). File: the index, `harness-runs/skeptic_reviews/feat_terminal_task_implementation_on_graphs_skeptic_review.md`, `## Context`.
   The diff touches both layers. No finding is tagged with either. The Context names the plugin changes only in its scope list, and for `cli` says only that the leave-out list reaches the wrapper. The committed code review does hold a clean pass for both, and reading the `plugin/` diff here turned up no defect the review missed, so no failure sentence can be completed.
   **Fix:** add one clause per layer to the Context saying what was checked against `.claude/context/plugin.md` and `.claude/context/cli.md`.
2. **Finding 2 does not name what its fix changes for a task whose only work is a submodule or a nested repository** — refers to review finding #2, `finding_2.md`.
   `uncommittable_paths` names every submodule and embedded repository, also one the implementer itself moved or created. With the fix, a typed run does such a task again and then asks about it as `no_work`, while a headless run still ticks it over an index-only commit. The typed outcome follows the lesson the finding cites, but it is a new difference between the two routes, and the finding says only that the fix "changes a typed run alone". Confirmed by reading only: `ucl_stage_set`, `commit-on-branch.sh` (the `160000` cases) and `test_an_answer_about_a_task_with_no_work_reaches_that_task`; not run.
   **Fix:** in `finding_2.md`, state this case after "**Fix:** name those paths in the leave-out list", so the difference is a recorded choice.
