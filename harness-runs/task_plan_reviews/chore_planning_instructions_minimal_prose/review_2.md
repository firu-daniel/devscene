# Task plan review — round 2

verdict: PASS
review_mode: converging

## Should Fix
- **Scope register, pins procedure** — `chore_planning_instructions_minimal_prose_story_plan.md`. The register changed this round, so its derivation entries were run again. Every path they reach has a row. One site is still reached by no entry: `devscene-flow-host/tests/test_run_gates_drive.py`, whose comments quote the "driver paragraph" of Phase G that Task 15 cuts. Only comments go stale, and no test breaks. A wider entry: run `git grep -n -E -e "three cap|two descriptions|cap phrases|step-4|_STEP4_PHRASE|caps at|driver paragraph" -- devscene-flow-host docs/development.md docs/flow-graph-walker.md`, and make a file a site when a printed line names a phrase of step 4 or cites a driver paragraph of the orchestration core. Give the comment update to a task in the `devscene-flow-host` layer.
