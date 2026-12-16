# Task plan review — round 1

verdict: PASS
review_mode: full

## Should Fix
- `task_5_plan.md`, the **both reviewer rows in one drive** case (raised in round 0 as a Should Fix and still open). It asks for "the skeptic review row's first commit", identified by a subject taken from `task_skeptic_review.graph.json` and `ucl_artifact`. That subject, `chore: add code review for feat_x`, occurs several times in the history: `observed_run.py` → `land_clean_reviews` commits it before the drive starts, and the branch review row commits it again. State which occurrence is meant: the newest in `run.subjects()`'s newest-first list, and so the first match in that list. Otherwise the "older than" assertion can be written against the planting commit or the branch review's commit.

## Nice to Have
- `task_2_plan.md` → `### Targets` still lists the module docstring's *"Deliberately not covered"*, but the `**Work:**` bullet leaves that list unchanged. Drop it from the target line. (Carried over from round 0.)
- `task_4_plan.md` → case (a) says "then the observations row's line". With the table restarting after each `handed_off` row, `[run-drive] phase task_plan_writing: resolved`, the gates line and the statistics line sit between the planted line and `[obs-drive] fake Do row ran`. Say "followed later by" or give the full literal log, so the order assertion is not read as requiring adjacency.
- `task_5_plan.md` says to import from `observed_run`, `drive_scripts` and `round_fixtures` "as `test_run_reports_drive.py` does". That file imports from `drive_scripts` and `observed_run` only, so drop the comparison for `round_fixtures`.
