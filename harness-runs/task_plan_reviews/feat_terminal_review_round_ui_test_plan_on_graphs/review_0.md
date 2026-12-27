# Task plan review — round 0

verdict: FAIL
review_mode: full

## Must Fix
1. **`task_2_plan.md` — a Verification bullet asks for a run of a test file the task does not touch**
   The last `**Verification:**` bullet names `test_ui_test_plan_run.py`. That file is not in the task's `### Targets`, which list only `ui_test_plan_run.py`, `ui_test_plan_templates/users_files.md` and `test_terminal_ui_test_plan.py`. `plugin/instructions/unit_loop_core.md` → `## The test-run rule` point 4 forbids a bullet that names a test file the unit neither creates nor edits. The suite runs once, in the Run gates.
   **Raised against:** "`test_ui_test_plan_run.py` passes unchanged."
   **Must hold:** No `**Work:**` or `**Verification:**` bullet of `task_2_plan.md` names a test file that the task neither creates nor edits.
   **Class:** Wrong build
   **Failure:** If the implementer carries out the Verification bullet "`test_ui_test_plan_run.py` passes unchanged", then it runs a test file its task neither creates nor edits, a run the test-run rule forbids.
   **Fix:** In `task_2_plan.md`, drop that bullet. Where the headless behaviour has to be stated, state it as a property of the code with no test file named: with no `terminal` and no `round_number`, `run_ui_test_plan_row` takes the active round and builds the same executor, sessions, signals and counter as before.

## Should Fix
1. **`task_14_plan.md` / `task_5_plan.md` — a test-support docstring keeps citing what Override L loses.** `devscene-flow-host/tests/ui_test_plan_drive_run.py` says its rule is what `plugin/instructions/user_review_fixes_instructions_autonomous.md` → `## Override L` states. Task 14 removes that section's trigger, commit call and exit codes, and no task targets the docstring. Assign the citation to a flow-host task.
2. **`task_18_plan.md` — one note is not named in the Work.** In `docs/instruction-files.md`, the first bullet of `### The fixes loop` says that after `R3` is ticked "the session takes over in a typed one". The Work names the QA.0 note, the ledger section and the observations notes, not this bullet. Only the Verification grep on `R3` reaches it.
