# Task plan review — round 1

verdict: PASS
review_mode: full

## Should Fix
1. **`task_5_plan.md` — new case (b) still leaves its expected stdout unnamed.** *"Assert stdout is the single line of the stop it ends in, with no `consumed:` line"* does not say which stop that is. The same file's Verification requires every expected string to be a literal written from the plan's rule. In the tree, a return that fails its schema is `Failed("infra", "the return fails its schema: …")` (`devscene-flow-host/src/devscene_flow_host/host/session_stream.py` → `judge_session`). After its attempts run out, the walk takes `FAILURE_OUTCOME` and parks on an escalation, as `test_planning_driver_control.py` → `test_an_escalation_park_commits_its_partial_round_first_and_a_resume_revises_first` asserts with `(3, "stopped: park\n")`. Name that literal if it is the stop. `task_3_plan.md`'s matching `test_planning_run.py` case has the same gap: name the `RunExit` it ends in, or state that only `consumed == ()` and the prompt text are asserted.

## Nice to Have
1. **Story index → `## Scope register`.** Two sentences describe *when* the watcher archives answered pairs, and derivation entries 1 and 2 still do not reach either:
   - `docs/watcher.md` → **Parking is the same shape, on a different file.** (*"a pause exit archives nothing and leaves both fields set"*);
   - `plugin/instructions/task_plan_writing_instructions_autonomous.md` → Override 2's paragraph on a walk continued at a writer's dispatch (*"the watcher archives them after this session's next non-pause exit whether or not they reached the writer"*).

   I read both. Each describes an engine session's exit under `classify_run_exit`, and Task 1 leaves that unchanged, so neither is falsified and no site is missed. A `no-change` row for each, or one line in the predicate saying they were checked, would show a later reader that the driver's new stop-time archive was weighed against them.
