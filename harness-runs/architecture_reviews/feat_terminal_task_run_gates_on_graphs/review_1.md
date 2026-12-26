# Architecture review — round 1

verdict: PASS
review_mode: full

## Should Fix
1. **`task_7_plan.md` and `task_17_plan.md` — a `**Verification:**` bullet names test files the task does not edit** — source: `plugin/instructions/unit_loop_core.md` → `## The test-run rule` point 4.
   Task 7 names `test_run_gates_run.py` and `test_run_gates_drive.py` (*"hold that row and need no edit; the run's own gates run them"*). Task 17 names `cli/test/run-gates-park-answer.test.mjs` (*"asks for both"*). Neither bullet asks the unit for a run, so no forbidden run follows and this is not a Must Fix. Keep each requirement (the headless row is unchanged; the binding row reads `none` and the sentence stays byte for byte) and drop the file names.
