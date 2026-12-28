# Task plan review — round 0

verdict: FAIL
review_mode: full

## Must Fix

1. **Rewording the round's commit step breaks a test no task edits** — `task_3_plan.md`
   Task 3 rewrites `run_complete_templates/round_commit_step.md`. `devscene-flow-host/tests/test_call_failures.py` → `test_a_rounds_failed_completion_check_names_r5_and_the_commit_step` asserts that paragraph in full, as a literal. The file is in no task's `### Targets`. Task 3 has the literal updated only "wherever a test in the targets holds it", and neither listed test file holds this text. The safety net in its Verification does not catch it either: the literal is split over two source lines (`…the next launch parks on the"` / `" modified file and does not run…`), so `git grep -nF "next launch parks on the modified file" -- devscene-flow-host` hits only the template.
   **Raised against:** "Update the docstrings, and the literal of the park's text wherever a test in the targets holds it."
   **Must hold:** every test file that asserts the reworded paragraph is a target of the task that rewords it, and the task's search finds a literal that is broken over source lines.
   **Class:** Wrong build
   **Failure:** If the implementer follows Task 3 and rewords `round_commit_step.md`, then `test_a_rounds_failed_completion_check_names_r5_and_the_commit_step` in `tests/test_call_failures.py` fails, and neither the task's own test files nor its grep shows it.
   **Fix:** In `task_3_plan.md`, add `devscene-flow-host/tests/test_call_failures.py` to `### Targets`, and have the Work bullet update its literal of the commit step. Replace the Verification grep with one that matches text that is not split in that file, such as `git grep -nE "commit each correction to the branch|next launch parks on the" -- devscene-flow-host`.

2. **A Verification bullet names a tree guard the task does not touch, and that guard cannot show what the bullet asks** — `task_6_plan.md`
   `tests/test_boundary.py` is a `treeGuards` entry for `devscene-flow-host/src/devscene_flow_host/**`. Task 6 neither creates nor edits it, so `unit_loop_core.md` → `## The test-run rule` point 4 forbids naming it. The bullet also gives it a rule it does not hold: its docstring says "`tests/` is not scanned", and `.claude/context/devscene-flow-host.md` → `## What it may depend on` leaves imports under `tests/` to a reviewer's reading.
   **Raised against:** "`test_boundary.py`'s rule is kept: no test module imports `devscene_run_report`."
   **Must hold:** the check that no test-support or test module imports `devscene_run_report` is stated without naming a guard test, and by a means that looks at `tests/`.
   **Class:** Wrong build
   **Failure:** If the implementer verifies Task 6 by the bullet "`test_boundary.py`'s rule is kept", then it runs a guard file the test-run rule forbids for this unit, and that file passes even when `tests/round_planning_run.py` imports `devscene_run_report`, because it does not scan `tests/`.
   **Fix:** In `task_6_plan.md`, replace the bullet with a direct check, such as: `git grep -nE "^\s*(import|from) devscene_run_report" -- devscene-flow-host/tests` finds nothing.

## Should Fix

- **A test-support docstring will cite a removed heading** — `task_19_plan.md` or a flow-host task. `devscene-flow-host/tests/ui_test_plan_drive_run.py` says that `done_summary` follows the rule that `user_review_fixes_instructions_autonomous.md` → `## Override L` states. Task 19 deletes that override, and no task edits the docstring. Task 13, which clears the flow host's other citations of plugin text, is a natural home: have the docstring state the rule as its own, and correct its "Deliberately not covered" line, which says that the session of a typed flow writes the Done summary.
- **A module docstring will still give the session the round's section** — `task_4_plan.md`. `devscene-flow-host/src/devscene_flow_host/host/open_round_summary.py` says that "the session of a flow typed in a terminal" may leave the summary modified, and that writing and committing it may be "that session's". Neither is true after Task 4, and no task has the file as a target.
- **The register's derivations do not reach `examples/`** — story index, `## Scope register`. The terms of entries A and B also match `examples/notes-app/.claude/settings.autonomous.json` and `examples/notes-app/README.md`. The first is the live rendering of the template in row 17, so both look like `no-change`, but neither is a row. Corrected entries: add `examples` to the pathspecs of A and of B, before the exclusion, and add one row for the two files.

## Nice to Have

- `task_15_plan.md`: the comment above the `run-summary.sh` row of `cli/src/generators/outerLoopScripts.ts` also says "after a recorded return". That part is about the `report` verb and is out of date too, so the rewritten comment can drop it.
