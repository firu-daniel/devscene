# Task plan review — round 2

verdict: PASS
review_mode: converging

## Should Fix
1. **`task_19_plan.md` states the uncommitted-edit rule more broadly than `task_18_plan.md` now does.** Its facts say *"After an interrupted end-of-run step the next launch parks on no modified file, so an uncommitted edit of your own at that point is committed with the fixes"*. Task 18 now limits this to an unfinished fix and excepts two kinds of file: one under the root's `.github/workflows/`, which is put back, and one under a git filter driver, which is not committed. `host/end_of_run_step.py` (`_put_workflows_back`, `_settle_committed`) agrees with Task 18. State the same limits in Task 19's facts, so that `docs/watcher.md` and `docs/config.md` agree. The sentence describes a cost and gives no remedy to follow, so it is not a Must Fix.
