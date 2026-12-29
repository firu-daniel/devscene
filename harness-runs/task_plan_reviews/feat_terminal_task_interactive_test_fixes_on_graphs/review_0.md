# Task plan review — round 0

verdict: FAIL
review_mode: full

## Must Fix
1. **The new engine row breaks suites that state the task engine's rows as literals, and no task changes them** — `task_7_plan.md`.
   Task 7 adds `TEST_ROUND_FIXES_PHASE` to `PHASE_TABLES["task"]`. That changes three things: the run digest, which is taken over every row's graph; the `phase <flow>: resolved` lines a headless drive narrates; and the indices of the rows after it. These literals under `devscene-flow-host/tests/` hold the old table:
   - `test_run_driver_command.py`: `_RUN_FLOWS`, which `run_digest` reads, and the two whole lists of `[run-drive] phase …: resolved` lines.
   - `test_run_driver_control.py`: `_RUN_FLOWS`, whose digest is planted in `_LEDGER_TEXT`.
   - `test_run_driver_walk.py`: `_RUN_FLOWS` and its whole list of `resolved` lines.
   - `test_terminal_round_starts.py`: `_TASK_WALKS`, compared with the walks `round_planning_run.py` → `_plant_finished` plants from `PHASE_TABLES`.
   - `test_core_agreement.py`: `test_a_row_with_no_graph_is_found`, which lists `tables.task[7]` to `tables.task[12]` by index. Task 6 edits this file, but before the row exists.
   - `task_planning_run.py`: `_RUN_FLOWS`, whose digest every planted typed run records. Task 8 has the file as a target and does not mention the tuple.
   - `test_terminal_task_run.py`: `_HASHED_FLOWS`. Task 9 has the file as a target and does not mention the tuple.

   The first four files are in no task's `### Targets`. The branch before this one had the same gap: `harness-runs/task_plan_reviews/feat_terminal_task_interactive_tests_on_graphs/review_1.md` raised it, and that branch's `task_14_plan.md` then listed such suites.
   **Raised against:** "`TEST_ROUND_FIXES_PHASE = Phase(TEST_ROUND_FIXES_FLOW, (), "[testfixes-drive] ")`, right after `INTERACTIVE_TESTS_PHASE` in the task engine's table."
   **Must hold:** The task that adds the row names, in its `### Targets` and its `**Work:**`, every test and test-support file whose literals state the task engine's rows, their digest, their `resolved` lines or their indices.
   **Class:** Wrong build
   **Failure:** If the implementer adds the row to `PHASE_TABLES` as Task 7 states and edits only its two listed test files, then `test_run_driver_command.py`, `test_run_driver_control.py`, `test_run_driver_walk.py`, `test_terminal_round_starts.py` and `test_core_agreement.py` fail, because their literals lack `task_interactive_test_fixes`.
   **Fix:** In `task_7_plan.md`, add the seven files to `### Targets`. Extend the existing **Tests** bullet, so that the task stays at five bullets: put `task_interactive_test_fixes` right after `task_interactive_tests` in `_RUN_FLOWS`, `_HASHED_FLOWS` and `_TASK_WALKS`; add its `resolved` line to the three whole lists; and add its `tables.task[7]` violation in `test_a_row_with_no_graph_is_found`, moving the later indices up by one. Add a **Verification** bullet with a search that shows `"task_interactive_test_fixes",` after each `"task_interactive_tests",` in those flow lists.

## Should Fix
1. **The `grep` in `docs/remote-execution.md` is not a dated record** — `task_19_plan.md`. The task keeps `grep -n "Post-commit push" plugin/instructions/plan_orchestration_instructions_autonomous.md` "as part of a dated record". The passage, **Push frequency — a finding, not a change.**, has no date and tells the reader to "Re-derive the answer from the repository root". The command already matches nothing today, and after Task 16 its file is gone. Replace the command and the sentence after it with the place that now states the rule, or say in the passage that it describes an earlier version.
2. **A comment that becomes false is not scheduled** — `task_5_plan.md`. In `records/unit_commits.py`, the comment above `_ROUND_TOKEN_WORDS` says that "only the session of a flow typed in a terminal commits the QA fixes", and the docstring says that only `round_unit_commits` keeps a `QA finding`. Both are wrong once the flow host commits these fixes and `qa_fix_commits` exists. Have the first Work bullet correct them.

## Nice to Have
1. **Gate 3's list of graphs** — `task_18_plan.md`. `docs/development.md` → **Gate 3** names each graph `validate:graphscene-schema` validates. It already lacks `task_interactive_tests` and will lack the new graph too. Register row 26 marks the file `no-change`. Adding both names there would make the list complete.
