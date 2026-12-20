# Task plan review — round 2

verdict: PASS
review_mode: converging

## Should Fix
1. **`task_12_plan.md`, `task_17_plan.md` — the new retry limit is in neither documentation task.** Round 2 adds the counter `redo` (cap 2) and the plan-changed park. Task 12's list of facts and Task 17's list of decisions still describe the update without them: "An update that has not landed is done again from `HEAD`" has no limit beside it, and Task 17's `watcher.md` bullet says only "what it parks on". Name the limit, the park and what a person does about it in both lists.
