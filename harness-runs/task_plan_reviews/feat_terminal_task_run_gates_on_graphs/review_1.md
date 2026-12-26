# Task plan review — round 1

verdict: PASS
review_mode: full

## Should Fix
- **`task_4_plan.md` — "unless `HEAD` holds that plan complete" has two readings.** `host/gate_rounds.py` calls an index complete when it is tracked, has no open entry and is not pending an answer. By that meaning a plan just committed with open findings is not complete, so a call killed between that commit and the walk's next step leaves the plan unit open. Say which test applies at `commit_plan`, for a fresh plan and for one in answer mode, whose earlier version `HEAD` already holds.
- **`task_9_plan.md`, `task_10_plan.md`, `task_14_plan.md` — the test-only variable that shortens a call has no name.** Task 9 creates it, Task 14 documents it, and Task 10's planted run needs it to make a round outlast a call without waiting 300 seconds, but Task 10 does not mention it. Name it in all three.
- **`task_17_plan.md` — two docstrings cite the row it empties.** `devscene-flow-host/src/devscene_flow_host/records/clarifications.py` and `records/review_park.py` describe their lookup as the one the autonomous fork's `<park_answer_lookup>` row states, and `clarifications.py` names `plan_orchestration_instructions_autonomous.md`. That row becomes `none`; `user_review_fixes_instructions_autonomous.md` keeps the command. No task re-points them. A `devscene-flow-host` task can, since Task 17 is a `plugin` task.
- **Story index, `## Context` — two sentences state contracts between tasks.** The new action's name and the session's second issue of the first command are the interface of Tasks 3, 9 and 16, which already restate them. The Context can say that a call may end while a round runs, and that the session hands back after the interactive tests.
- **Story index, `## Scope register`, rows 22, 26 and 27 — some sites are bare file names.** `docs_catalog/README.md`, `legs-detached.sh` and others do not resolve as written. Give each its full path.

## Nice to Have
- **Story index, `## Scope register`, row 3.** No derivation entry reaches `plugin/instructions/terminal_walk.md`. Adding `action: dispatch` to entry A's pattern would reach it.
