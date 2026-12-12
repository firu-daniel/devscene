# Task plan review — round 2

verdict: PASS
review_mode: converging

## Should Fix
1. **`task_9_plan.md` — check (8) holds only the two route bullets equal, but Task 5's template also copies Task 1's two trailing sentences byte for byte.** After this round, `task_1_plan.md` and `task_5_plan.md` both say that the `not_fixable_park.md` body carries the two route bullets and also the two one-line sentences: *stopping the run is not an answer … `<state_dir>/STOP` or the kill switch*, and *going on to Phase D … is not a route*. Both copies are byte for byte. Check (8) compares only the bullets, so a later edit to either sentence in the core would drift from the template without any check failing. That copy is exactly where the round-1 fix put the "stopping is not an answer" rule. Consider widening check (8) to cover the two sentence lines, with one planted mismatch case for them.

## Incidental findings (not gating)
- Round 1's Should Fix items 1–3 (existing `test_run_gates*.py` cases that this change falsifies, the stale `devscene-flow-host/README.md` `host` row and bullet, and the Scope register's citers derivation) were not acted on. That is correct under `plan_review_rounds.md` → `## The writer's revision` item 3. They are noted here as leads for the end-of-branch reviewers.
