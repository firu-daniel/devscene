# Architecture review — round 1

verdict: PASS
review_mode: full

## Should Fix
- **`task_8_plan.md` — the engine row lands without its runner and its resolved check.** Rule: `.claude/context/devscene-flow-host.md` → `## What accompanies a new unit here`, row *A new engine row*, which has the row land with its `_ROW_RUNNERS` entry, "without which the row is a `ValueError`", and its resolved check. The plan calls both out, in Task 9, so nothing is missing from the branch. Between the two commits, though, a `user_review` drive that reaches the row raises, as the task says itself, and `test_run_driver_command.py`, one of Task 8's own targets, cannot pass in the unit that edits it. Moving that suite's edits to Task 9, or the `PHASE_TABLES` row with its `test_phases.py` case, would let each unit pass its own files.
- **`task_2_plan.md` — a second definition of where a user-review round starts.** Rule: `.claude/context/conventions.md` → `### Where a new responsibility goes` ("A responsibility that already has a home does not get a second one."). `devscene-run-report/src/devscene_run_report/records/review_round_scope.py` → `RoundScope` already finds the round's first ledger commit, by the subject `chore: Add flow-progress ledger for <branch>` and the ledger's header. `round_start_commit` finds it by the commits that change the ledger and the header. The new reader is in the right layer, since the flow host cannot import `devscene_run_report`, and no case was found in which the two answers differ. The task does not mention the other reader. Have the docstring of `round_start_commit` name it and say why the two agree, so that a change to one is carried to the other.

## Nice to Have
- **`task_25_plan.md` — `schemas/README.md` also lists graphs the schema check validates**, every `user_review_*` graph shipped today among them, and is neither a target nor a row of the scope register. `cli/README.md` has a like list of the shipped graphs, which would be Task 20's. Both lists already leave out the two graphs of a task run's interactive tests, so nothing fails.
