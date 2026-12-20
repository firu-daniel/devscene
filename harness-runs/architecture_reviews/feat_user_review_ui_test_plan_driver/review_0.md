# Architecture review — round 0

verdict: FAIL
review_mode: full

## Must Fix
1. **`task_10_plan.md` asks for a run of a test file the task neither creates nor edits** — target file: `harness-runs/task_plans/feat_user_review_ui_test_plan_driver/task_10_plan.md`. Rule source: `plugin/instructions/unit_loop_core.md` → `## The test-run rule`, point 4.
   The first `**Verification:**` bullet requires `tests/test_user_review_fixes_drive.py` to pass. That file is not in the task's `### Targets`, and no Work bullet edits it. The bullet's reason is that the task edits the fixture `tests/fix_item_drive_run.py`, which that suite imports. The rule allows a plan to name only a test file the unit itself creates or edits; editing a support module a suite imports does not make that suite the unit's own. The Run gates phase runs the full suite and covers this regression.
   **Raised against:** "and so does `tests/test_user_review_fixes_drive.py`, whose fixture this task edits, run the same way"
   **Must hold:** No Verification bullet of Task 10 asks for a run of a test file that Task 10 neither creates nor edits.
   **Class:** Wrong build
   **Failure:** If the implementer follows Task 10's first Verification bullet, then it runs `tests/test_user_review_fixes_drive.py`, a test file the unit neither creates nor edits, which the test-run rule forbids.
   **Fix:** In Task 10's first Verification bullet, keep only the run of `tests/test_user_review_ui_test_plan_drive.py` and drop the clause about `tests/test_user_review_fixes_drive.py`. To keep the regression concern, state it as a property checked by reading: the parameter `FixItemRun` gains has a default that leaves every existing caller's planted round unchanged.
