# Task plan review — round 0

verdict: FAIL
review_mode: full

## Must Fix
1. **`task_5_plan.md` asks for a run of a test file the task does not touch**
   The task's `### Targets` name `tests/test_docs_survey_dispatch.py` only, and the bullet itself says the second suite stays unchanged. `plugin/instructions/unit_loop_core.md` → `## The test-run rule` points 1 and 4 forbid a plan to name a test file the unit neither creates nor edits; the full suite runs once, at Run gates.
   **Raised against:** "`tests/test_docs_survey_dispatch.py` and `tests/test_docs_survey_step.py` pass, the second one unchanged."
   **Must hold:** No `**Verification:**` or `**Work:**` bullet of `task_5_plan.md` asks for a run or a pass of a test file that is not in its `### Targets`.
   **Class:** Wrong build
   **Failure:** If the implementer of Task 5 follows the `**Verification:**` bullet, then it runs `tests/test_docs_survey_step.py`, a test file the unit neither creates nor edits, which the test-run rule forbids.
   **Fix:** In `task_5_plan.md`, reduce the bullet to `tests/test_docs_survey_dispatch.py` passing, and drop `tests/test_docs_survey_step.py` from it. If the plan wants to record that the step module's behaviour does not change, state that as a property of the source edit, with no test file named.

2. **`task_7_plan.md` asks for runs of three suites the task does not touch**
   The task edits the support module `docs_drive_run.py` and creates `test_docs_since_survey_drive.py`. The three other suites import that module but are not in `### Targets`, so the same rule forbids naming them.
   **Raised against:** "and so do the suites that already import `docs_drive_run.py`: `tests/test_docs_survey_drive.py`, `tests/test_docs_documents_drive.py` and `tests/test_docs_documents_failures_drive.py`."
   **Must hold:** No `**Verification:**` or `**Work:**` bullet of `task_7_plan.md` asks for a run or a pass of a test file the task neither creates nor edits.
   **Class:** Wrong build
   **Failure:** If the implementer of Task 7 follows the first `**Verification:**` bullet, then it runs three test files the unit neither creates nor edits, which the test-run rule forbids.
   **Fix:** In `task_7_plan.md`, keep only `tests/test_docs_since_survey_drive.py` passes. State the protection of the other suites as a property of the diff: every existing name of `docs_drive_run.py` keeps its signature and behaviour.

3. **`task_8_plan.md` asks for a run of a suite Task 7 owns**
   `tests/test_docs_since_survey_drive.py` is created by Task 7 and is not in Task 8's `### Targets`.
   **Raised against:** "`tests/test_docs_since_survey_resume_drive.py` passes, and so does `tests/test_docs_since_survey_drive.py`, which shares the support module."
   **Must hold:** No `**Verification:**` or `**Work:**` bullet of `task_8_plan.md` asks for a run or a pass of a test file the task neither creates nor edits.
   **Class:** Wrong build
   **Failure:** If the implementer of Task 8 follows the first `**Verification:**` bullet, then it runs `tests/test_docs_since_survey_drive.py`, which the unit neither creates nor edits, and the test-run rule forbids that.
   **Fix:** In `task_8_plan.md`, keep only `tests/test_docs_since_survey_resume_drive.py` passes. Where the shared modules matter, state it as a property of the diff: existing names of `docs_drive_run.py`, and entries of `fake_planning_agent.py` without the new keys, behave as before.

## Should Fix
- **`task_13_plan.md` — `docs/instruction-files.md` → `### The docs target list` is left incomplete.** Its bullet *"A change to `### Paths that need no survey` or to the whole-branch commands"* tells a maintainer which code follows the instructions. After Tasks 1 and 3, `records/survey_range.py` also follows the since-last-survey commands, and `host/docs_target_edits.py` follows the carry-over rule, the carried-target conditions and the cause `moved to <run>`. The planned tests catch a drift, so no step fails, but the map no longer names every follower. Add the file to the task's targets and extend that list.
- **`task_9_plan.md` — the README's layer table is not covered.** `devscene-flow-host/README.md` → `## The layers` lists the names of `host/docs_target_edits.py`, `records/docs_targets.py` and `records/survey_range.py`. The Work bullets extend the prose module list and leave it open whether the table rows gain `with_taken_over`, `section_text`, `taken_over_slugs`, `SurveySection` and `earlier_sections`. Name the two rows.

## Nice to Have
- **`task_6_plan.md` / `task_2_plan.md` — the fate of `has_survey_section` is not stated.** Task 2 says Task 6 removes what it no longer needs, while Task 6's target line names only `DocsSection.follows_another`. Say whether `has_survey_section` stays in use or goes with its cases in `tests/test_docs_targets.py`.
